
import os
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory

from brain.start import create_brain
from search.tavily import tavily_search
from image.generate import generate_image

BASE = Path(__file__).resolve().parent
PUBLIC = BASE / "public"

app = Flask(__name__, static_folder=None)


def transformer_generate(prompt):
    from model.generate import generate
    return generate(prompt)


brain = create_brain(
    generator=transformer_generate,
    search_function=tavily_search
)


@app.get("/")
def home():
    return send_from_directory(PUBLIC, "index.html")


@app.get("/style.css")
def css():
    return send_from_directory(PUBLIC, "style.css")


@app.get("/app.js")
def javascript():
    return send_from_directory(PUBLIC, "app.js")


@app.get("/api/health")
def health():
    return jsonify({
        "ok": True,
        "brain": True,
        "tavily": bool(os.getenv("TAVILY_API_KEY")),
        "huggingface": bool(os.getenv("HF_TOKEN")),
        "model_exists": (BASE / "model" / "model.pt").exists()
    })


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()[:4000]
    user_id = str(data.get("user_id", "default"))[:100]

    if not message:
        return jsonify({"error": "Mesaj boş olamaz."}), 400

    try:
        answer = brain.process(
            user_id,
            message,
            force_search=bool(data.get("search"))
        )
        return jsonify({"answer": answer})

    except Exception:
        app.logger.exception("Chat error")
        return jsonify({"error": "Cevap oluşturulamadı."}), 500


@app.post("/api/search")
def search():
    data = request.get_json(silent=True) or {}
    query = str(data.get("query", "")).strip()[:500]

    if not query:
        return jsonify({"error": "Arama sorgusu gerekli."}), 400

    try:
        return jsonify(tavily_search(query))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502


@app.post("/api/image")
def image():
    data = request.get_json(silent=True) or {}
    prompt = str(data.get("prompt", "")).strip()[:1000]

    if not prompt:
        return jsonify({"error": "Görsel açıklaması gerekli."}), 400

    try:
        return jsonify(generate_image(prompt))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )
