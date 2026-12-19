import os
import logging
from pathlib import Path

import requests
from flask import Flask, request, jsonify, send_from_directory

# --------------------------------------------------
# PATHS AND SETTINGS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
GENERATED_DIR = PUBLIC_DIR / "generated"

PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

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
# HELPERS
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

        return "Model anlamlı bir cevap üretemedi."

    except Exception:
        logger.exception("Transformer hatası")

        return (
            "Transformer modeli hazır değil. "
            "Model dosyasını ve eğitim durumunu kontrol et."
        )


# --------------------------------------------------
# TAVILY SEARCH
# --------------------------------------------------

def search_web(query):

    if not TAVILY_API_KEY:
        return {
            "success": False,
            "error": "TAVILY_API_KEY ayarlanmamış."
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

    except requests.RequestException:
        logger.exception("Tavily hatası")

        return {
            "success": False,
            "error": "İnternet araştırması başarısız."
        }


# --------------------------------------------------
# BRAIN SEARCH ADAPTER
# --------------------------------------------------

def brain_web_search(query):

    result = search_web(query)

    if not result.get("success"):
        raise RuntimeError(
            result.get("error", "Arama başarısız.")
        )

    results = list(result.get("results", []))

    summary = result.get("answer", "")

    if summary:
        results.insert(0, {
            "title": "Tavily araştırma özeti",
            "content": summary,
            "url": ""
        })

    return results


# --------------------------------------------------
# MEMORY AND BRAIN
# --------------------------------------------------

from brain.core import AIBrain
from brain.memory_manager import MemoryManager
from brain.research import ResearchEngine

memory_manager = MemoryManager()

research_engine = ResearchEngine(
    search_function=brain_web_search
)

brain = AIBrain(
    generator=generate_ai_response,
    research_engine=research_engine,
    memory_manager=memory_manager
)

logger.info("AI Brain initialized.")


# --------------------------------------------------
# HUGGING FACE IMAGE GENERATION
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
                "error": "Görsel üretilemedi."
            }

        result_path = Path(str(result))

        if result_path.is_file():
            filename = result_path.name

            return {
                "success": True,
                "image_url": f"/generated/{filename}"
            }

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
        logger.exception("Image generation error")

        return {
            "success": False,
            "error": "Hugging Face görsel üretimi başarısız."
        }


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return send_from_directory(PUBLIC_DIR, "index.html")


# --------------------------------------------------
# STATIC FILES
# --------------------------------------------------

@app.get("/style.css")
def style():
    return send_from_directory(PUBLIC_DIR, "style.css")


@app.get("/app.js")
def javascript():
    return send_from_directory(PUBLIC_DIR, "app.js")


# --------------------------------------------------
# GENERATED IMAGES
# --------------------------------------------------

@app.get("/generated/<path:filename>")
def generated_file(filename):
    return send_from_directory(GENERATED_DIR, filename)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
def health():

    return jsonify({
        "success": True,
        "name": "AI",
        "brain": True,
        "transformer": True,
        "memory": True,
        "research_configured": bool(TAVILY_API_KEY),
        "image_configured": bool(HF_SPACE_ID)
    })


# --------------------------------------------------
# CHAT API - BRAIN
# --------------------------------------------------

@app.post("/api/chat")
def chat():

    data = request.get_json(silent=True) or {}

    message = clean_text(data.get("message"))

    if not message:
        return error("Bir mesaj yazmalısın.")

    user_id = clean_text(
        data.get("user_id", "default"),
        100
    )

    if not user_id:
        user_id = "default"

    try:

        answer = brain.process(
            user_id=user_id,
            message=message
        )

        return jsonify({
            "success": True,
            "answer": answer,
            "brain": True
        })

    except Exception:
        logger.exception("Brain processing error")

        return error(
            "AI beyin sistemi cevap oluşturamadı.",
            500
        )


# --------------------------------------------------
# SEARCH API
# --------------------------------------------------

@app.post("/api/search")
def search():

    data = request.get_json(silent=True) or {}

    query = clean_text(data.get("query"))

    if not query:
        return error("Arama kelimesi gerekli.")

    result = search_web(query)

    if not result.get("success"):
        return error(
            result.get("error", "Arama başarısız."),
            503
        )

    return jsonify(result)


# --------------------------------------------------
# IMAGE API
# --------------------------------------------------

@app.post("/api/image")
def image():

    data = request.get_json(silent=True) or {}

    prompt = clean_text(
        data.get("prompt"),
        1500
    )

    if not prompt:
        return error("Görsel açıklaması gerekli.")

    result = generate_image(prompt)

    if not result.get("success"):
        return error(
            result.get("error", "Görsel oluşturulamadı."),
            503
        )

    return jsonify(result)


# --------------------------------------------------
# ERROR HANDLERS
# --------------------------------------------------

@app.errorhandler(404)
def not_found(exc):

    return jsonify({
        "success": False,
        "error": "İstenen sayfa bulunamadı."
    }), 404


@app.errorhandler(500)
def server_error(exc):

    logger.exception("Server error")

    return jsonify({
        "success": False,
        "error": "Sunucuda beklenmeyen hata oluştu."
    }), 500


# --------------------------------------------------
# START SERVER
# --------------------------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 3000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
