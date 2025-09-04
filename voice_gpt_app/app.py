from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

# === Gemini API Settings ===
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyA7bJfsMu1Wbt4vqt3I-omhTBPMlMXNCt8")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"


def ask_gemini(prompt: str) -> str:
    """Send a text prompt to Gemini API and return response text."""
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": GEMINI_API_KEY
    }
    payload = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }

    try:
        response = requests.post(GEMINI_URL, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()

        # Extract response safely
        return (
            result.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "⚠️ Gemini returned no text.")
            .strip()
        )

    except Exception as e:
        return f"⚠️ Error: {str(e)}"


# === Flask Routes ===
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(force=True)
    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({"error": "❌ No prompt provided"}), 400

    response_text = ask_gemini(prompt)
    return jsonify({"response": response_text})


if __name__ == "__main__":
    app.run(debug=True)
