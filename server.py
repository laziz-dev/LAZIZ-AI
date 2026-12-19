import os
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "ai-assistant.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    question = data.get("message", "")

    if not isinstance(question, str) or not question.strip():
        return jsonify({"error": "Напиши сообщение."}), 400

    if len(question) > 4000:
        return jsonify({"error": "Сообщение слишком длинное."}), 400

    if not os.getenv("OPENAI_API_KEY"):
        return jsonify({
            "error": "API-ключ ещё не настроен."
        }), 503

    try:
        client = OpenAI()

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-6.3-astra"),
            input=question
        )

        return jsonify({"reply": response.output_text})

    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({
            "error": "Не удалось получить ответ от AI."
        }), 502


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)