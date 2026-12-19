import os

from gradio_client import Client


def generate_image(prompt):

    token = os.getenv("HF_TOKEN")

    space = os.getenv(
        "HF_SPACE_ID",
        "31kurbaga/Realtime-FLUX"
    )

    api_name = os.getenv(
        "HF_IMAGE_API_NAME",
        "/infer"
    )

    if not token:

        raise RuntimeError(
            "HF_TOKEN ayarlanmamış."
        )

    client = Client(
        space,
        hf_token=token
    )

    result = client.predict(
        prompt,
        api_name=api_name
    )

    if isinstance(result, dict):

        result = (
            result.get("url")
            or result.get("path")
        )

    elif isinstance(result, list) and result:

        first = result[0]

        if isinstance(first, dict):

            result = (
                first.get("url")
                or first.get("path")
            )

        else:
            result = str(first)

    if not result:

        raise RuntimeError(
            "Space görsel sonucu döndürmedi."
        )

    return {
        "result": str(result)
    }
