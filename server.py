
import os
import uuid
import logging
from pathlib import Path

import requests
from flask import Flask, request, jsonify, send_from_directory

# --------------------------------------------------
# AYARLAR
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
GENERATED_DIR = PUBLIC_DIR / "generated"

PUBLIC_DIR.mkdir(exist_ok=True)
GENERATED_DIR.mkdir(exist_ok=True)

app = Flask(__name__, static_folder=None)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AI")

MAX_MESSAGE_LENGTH = 4000

HF_TOKEN = os.getenv("HF_TOKEN", "")
HF_SPACE_ID = os.getenv(
    "HF_SPACE_ID",
    "31kurbaga/Realtime-FLUX"
)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")


# --------------------------------------------------
# YARDIMCI FONKSİYONLAR
# --------------------------------------------------

def error(message, status=400):
    return jsonify({
        "success": False,
        "error": message
    }), status


def clean_text(value, limit=MAX_MESSAGE_LENGTH):
    if not isinstance(value, str):
        return ""
    return value.strip()[:limit]


# --------------------------------------------------
# TRANSFORMER MODEL
# --------------------------------------------------

def generate_ai_response(message):
    try:
        from model.generate import generate

        result = generate(message)

        if isinstance(result, str) and result.strip():
            return result.strip()

        return "Model henüz anlamlı bir cevap üretemedi."

    except Exception as exc:
        logger.exception("Transformer hatası: %s", exc)

        return (
            "Transformer modeli henüz hazır değil. "
            "Modeli eğitip tekrar deneyebilirsin."
        )


# --------------------------------------------------
# TAVILY ARAMA MOTORU
# --------------------------------------------------

def search_web(query):
    if not TAVILY_API_KEY:
        return {
            "success": False,
            "error": "TAVILY_API_KEY Render ortamında ayarlanmamış."
        }

    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": TAVILY_API_KEY,
                "query": query,
                "search_depth": "basic",
                "max_results": 5,
                "include_answer": True
            },
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        results = []

        for item in data.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", "")
            })

        return {
            "success": True,
            "answer": data.get("answer", ""),
            "results": results
        }

    except requests.RequestException as exc:
        logger.exception("Tavily hatası")
        return {
            "success": False,
            "error": "İnternet araması şu anda başarısız."
        }


# --------------------------------------------------
# HUGGING FACE GÖRSEL ÜRETİMİ
# --------------------------------------------------

def generate_image(prompt):
    if not HF_SPACE_ID:
        return {
            "success": False,
            "error": "HF_SPACE_ID ayarlanmamış."
        }

    try:
        from image.generate import generate_image as hf_generate

        result = hf_generate(prompt)

        if not result:
            return {
                "success": False,
                "error": "Görsel üretiminden sonuç alınamadı."
            }

        # generate.py yerel dosya yolu döndürebilir.
        result_path = Path(str(result))

        if result_path.exists():
            filename = result_path.name

            return {
                "success": True,
                "image_url": f"/generated/{filename}"
            }

        # Modül doğrudan bir URL döndürdüyse.
        if str(result).startswith(("http://", "https://")):
            return {
                "success": True,
                "image_url": str(result)
            }

        return {
            "success": False,
            "error": "Görsel dosyası bulunamadı."
        }

    except Exception:
        logger.exception("Görsel üretme hatası")

        return {
            "success": False,
            "error": (
                "Görsel oluşturulamadı. "
                "Hugging Face Space API ayarlarını kontrol et."
            )
        }


# --------------------------------------------------
# ANA SAYFA
# --------------------------------------------------

@app.get("/")
def home():
    return send_from_directory(PUBLIC_DIR, "index.html")


# --------------------------------------------------
# CSS VE JAVASCRIPT
# --------------------------------------------------

@app.get("/style.css")
def style():
    return send_from_directory(PUBLIC_DIR, "style.css")


@app.get("/app.js")
def javascript():
    return send_from_directory(PUBLIC_DIR, "app.js")


# --------------------------------------------------
# ÜRETİLEN GÖRSELLER
# --------------------------------------------------

@app.get("/generated/<path:filename>")
def generated_file(filename):
    return send_from_directory(GENERATED_DIR, filename)


# --------------------------------------------------
# SAĞLIK KONTROLÜ
# --------------------------------------------------

@app.get("/api/health")
def health():
    return jsonify({
        "success": True,
        "name": "AI",
        "transformer": True,
        "search_configured": bool(TAVILY_API_KEY),
        "image_configured": bool(HF_SPACE_ID)
    })


# --------------------------------------------------
# SOHBET API
# --------------------------------------------------

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}

    message = clean_text(data.get("message"))

    if not message:
        return error("Bir mesaj yazmalısın.")

    use_search = bool(data.get("search", False))

    search_context = ""

    sources = []

    if use_search:
        search_result = search_web(message)

        if search_result.get("success"):
            search_context = search_result.get("answer", "")

            for item in search_result.get("results", []):
                search_context += (
                    "\n\n"
                    + item.get("title", "")
                    + "\n"
                    + item.get("content", "")
                )

                sources.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", "")
                })

    prompt = message

    if search_context:
        prompt = (
            "Aşağıdaki internet arama sonuçlarını kullanarak "
            "kullanıcının sorusunu cevapla.\n\n"
            "Arama sonuçları:\n"
            + search_context[:12000]
            + "\n\nKullanıcının sorusu:\n"
            + message
        )

    answer = generate_ai_response(prompt)

    return jsonify({
        "success": True,
        "answer": answer,
        "sources": sources
    })


# --------------------------------------------------
# AYRI ARAMA API
# --------------------------------------------------

@app.post("/api/search")
def search():
    data = request.get_json(silent=True) or {}

    query = clean_text(data.get("query"))

    if not query:
        return error("Arama kelimesi gerekli.")

    result = search_web(query)

    if not result.get("success"):
        return error(result.get("error", "Arama başarısız."), 503)

    return jsonify(result)


# --------------------------------------------------
# GÖRSEL OLUŞTURMA API
# --------------------------------------------------

@app.post("/api/image")
def image():
    data = request.get_json(silent=True) or {}

    prompt = clean_text(data.get("prompt"), 1500)

    if not prompt:
        return error("Görsel açıklaması gerekli.")

    result = generate_image(prompt)

    if not result.get("success"):
        return error(result.get("error", "Görsel oluşturulamadı."), 503)

    return jsonify(result)


# --------------------------------------------------
# HATA YÖNETİMİ
# --------------------------------------------------

@app.errorhandler(404)
def not_found(exc):
    return jsonify({
        "success": False,
        "error": "İstenen sayfa bulunamadı."
    }), 404


@app.errorhandler(500)
def server_error(exc):
    logger.exception("Sunucu hatası")

    return jsonify({
        "success": False,
        "error": "Sunucuda beklenmeyen bir hata oluştu."
    }), 500


# --------------------------------------------------
# BAŞLAT
# --------------------------------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
