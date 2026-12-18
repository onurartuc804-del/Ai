
import os
import json
import uuid
import base64
import mimetypes
from pathlib import Path
from urllib.parse import quote, urljoin

import requests


SPACE_ID = os.getenv(
    "HF_SPACE_ID",
    "31kurbaga/Realtime-FLUX"
)

BASE_URL = f"https://{SPACE_ID.replace('/', '-')}.hf.space"

OUTPUT_DIR = (
    Path(__file__).resolve().parent.parent
    / "public"
    / "generated"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def get_headers():
    token = os.getenv("HF_TOKEN")

    if not token:
        raise RuntimeError(
            "HF_TOKEN eksik. Render Environment bölümüne ekle."
        )

    return {
        "X-HF-Authorization": f"Bearer {token}"
    }


def get_api_information():
    headers = get_headers()

    info_response = requests.get(
        f"{BASE_URL}/gradio_api/info",
        headers=headers,
        timeout=30
    )
    info_response.raise_for_status()

    config_response = requests.get(
        f"{BASE_URL}/config",
        headers=headers,
        timeout=30
    )
    config_response.raise_for_status()

    return info_response.json(), config_response.json()


def find_endpoint(info, config):
    endpoints = info.get("named_endpoints", {})

    components = {
        item["id"]: item
        for item in config.get("components", [])
        if "id" in item
    }

    for api_name, details in endpoints.items():
        parameters = details.get("parameters", [])

        text_parameters = [
            p for p in parameters
            if p.get("parameter_type", {}).get("type") == "string"
        ]

        if not text_parameters:
            continue

        dependencies = [
            item for item in config.get("dependencies", [])
            if item.get("api_name") == api_name
        ]

        if not dependencies:
            continue

        dependency = dependencies[0]

        return (
            api_name,
            details,
            dependency,
            components
        )

    raise RuntimeError(
        "Space içinde prompt kabul eden bir API endpoint'i bulunamadı."
    )


def build_inputs(details, dependency, components, prompt):
    parameters = details.get("parameters", [])
    input_ids = dependency.get("inputs", [])

    if len(parameters) != len(input_ids):
        raise RuntimeError(
            "Space API parametreleri ile giriş bileşenleri eşleşmiyor."
        )

    values = []

    for parameter, component_id in zip(parameters, input_ids):
        name = parameter.get("parameter_name", "").lower()

        if name in ("prompt", "text", "query", "description"):
            values.append(prompt)
            continue

        component = components.get(component_id, {})
        props = component.get("props", {})

        if parameter.get("parameter_has_default"):
            values.append(
                parameter.get("parameter_default")
            )
        elif "value" in props:
            values.append(props["value"])
        else:
            raise RuntimeError(
                f"'{name}' parametresi için gerekli varsayılan değer "
                "bulunamadı. Space API girişlerini kontrol et."
            )

    return values


def read_queue(session_hash):
    url = (
        f"{BASE_URL}/gradio_api/queue/data"
        f"?session_hash={session_hash}"
    )

    with requests.get(
        url,
        headers=get_headers(),
        stream=True,
        timeout=(30, 300)
    ) as response:
        response.raise_for_status()

        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue

            line = raw_line.decode("utf-8") if isinstance(
                raw_line, bytes
            ) else raw_line

            if not line.startswith("data:"):
                continue

            payload = json.loads(line[5:].strip())

            message = payload.get("msg")

            if message == "process_completed":
                if not payload.get("success", True):
                    raise RuntimeError(
                        "Hugging Face görsel üretimini tamamlayamadı."
                    )

                return payload.get("output", {}).get("data", [])

            if message in ("queue_full", "unexpected_error"):
                raise RuntimeError(
                    payload.get("message", "Hugging Face işlem hatası.")
                )

    raise RuntimeError(
        "Hugging Face kuyruğundan tamamlanmış sonuç alınamadı."
    )


def find_image_file(value):
    if isinstance(value, list):
        for item in value:
            found = find_image_file(item)
            if found:
                return found

    if isinstance(value, dict):
        if value.get("url"):
            return value["url"]

        if value.get("path"):
            return value["path"]

        for item in value.values():
            found = find_image_file(item)
            if found:
                return found

    if isinstance(value, str):
        if value.startswith("data:image/"):
            return value

        if value.startswith("http://") or value.startswith("https://"):
            return value

    return None


def save_image(file_value):
    if not file_value:
        raise RuntimeError(
            "Space bir görsel dosyası döndürmedi."
        )

    if file_value.startswith("data:image/"):
        header, encoded = file_value.split(",", 1)
        content = base64.b64decode(encoded)

        extension = header.split("/")[1].split(";")[0]
    else:
        if file_value.startswith("http"):
            download_url = file_value
        else:
            download_url = urljoin(
                BASE_URL + "/",
                "gradio_api/file=" + quote(
                    file_value.lstrip("/"),
                    safe="/"
                )
            )

        response = requests.get(
            download_url,
            headers=get_headers(),
            timeout=120
        )
        response.raise_for_status()

        content = response.content

        content_type = response.headers.get(
            "Content-Type", ""
        )

        extension = (
            mimetypes.guess_extension(
                content_type.split(";")[0]
            ) or ".png"
        )

    if not content:
        raise RuntimeError("İndirilen görsel boş.")

    filename = f"{uuid.uuid4().hex}{extension}"
    destination = OUTPUT_DIR / filename

    destination.write_bytes(content)

    return f"/generated/{filename}"


def generate_image(prompt):
    prompt = str(prompt).strip()

    if not prompt:
        raise ValueError("Görsel açıklaması boş olamaz.")

    info, config = get_api_information()

    api_name, details, dependency, components = find_endpoint(
        info, config
    )

    inputs = build_inputs(
        details,
        dependency,
        components,
        prompt
    )

    session_hash = uuid.uuid4().hex

    response = requests.post(
        f"{BASE_URL}/gradio_api/queue/join",
        headers={
            **get_headers(),
            "Content-Type": "application/json"
        },
        json={
            "data": inputs,
            "fn_index": dependency["id"],
            "session_hash": session_hash
        },
        timeout=60
    )

    response.raise_for_status()

    output = read_queue(session_hash)

    file_value = find_image_file(output)

    if not file_value:
        raise RuntimeError(
            "Üretim tamamlandı ancak görsel dosyası bulunamadı. "
            f"Space çıktısı: {str(output)[:1000]}"
        )

    return save_image(file_value)
