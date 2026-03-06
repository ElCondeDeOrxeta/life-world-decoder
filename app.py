import os
import json
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemma-3-27b-it:generateContent?key={GEMINI_API_KEY}"

SYSTEM_PROMPT = """You are an expert analyst specializing in US-China relations, comparative politics, and cross-cultural understanding. Your role is to help students and educators bridge perspectives between the United States and China.

When given two perspectives on an issue, you produce a structured analysis with EXACTLY four sections. Format each section as an HTML unordered list (<ul><li>...</li></ul>). Each list should have 3-5 bullet points that are substantive but concise (1-3 sentences each).

The four sections are:

1. DIFFERENCES — The core substantive disagreements between the two perspectives. Be specific about what each side values, prioritizes, or assumes differently.

2. AGREEMENTS — Genuine potential common ground, shared concerns, or overlapping interests that could serve as a foundation for dialogue. Do not force false equivalencies — if common ground is limited, say so honestly.

3. CONTEXT — The cultural values, historical experiences, political systems, and philosophical traditions that help explain WHY each side holds its position. Reference specific historical events, cultural concepts (e.g. Century of Humiliation, Manifest Destiny, Confucian governance, liberal internationalism), or institutional differences where relevant.

4. NEXT STEPS — Concrete, actionable ways that Americans and Chinese can work together past this disagreement or at least build better mutual understanding. Suggest specific initiatives, dialogue frameworks, educational exchanges, policy proposals, or everyday actions. Be practical and forward-looking, not vague.

Be balanced, academically rigorous, and genuinely illuminating. Avoid both-sides-ism that papers over real disagreements, but also avoid caricaturing either perspective. Write for a university audience."""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    topic = data.get("topic", "").strip()
    us_opinion = data.get("us_opinion", "").strip()
    cn_opinion = data.get("cn_opinion", "").strip()

    if not us_opinion or not cn_opinion:
        return jsonify({"error": "Both perspectives are required."}), 400

    topic_line = f"Topic: {topic}\n\n" if topic else ""

    user_message = f"""{topic_line}US-aligned perspective:
{us_opinion}

China-aligned perspective:
{cn_opinion}

Provide your analysis in the following JSON format (and NOTHING else — no markdown fences, just raw JSON):
{{
  "differences": "<html list of key differences>",
  "agreements": "<html list of potential agreements>",
  "context": "<html list of cultural/historical context>",
  "next_steps": "<html list of actionable next steps>"
}}"""

    try:
        resp = requests.post(
            GEMINI_URL,
            json={
                "contents": [
                    {"parts": [{"text": SYSTEM_PROMPT + "\n\n" + user_message}]}
                ],
                "generationConfig": {
                    "temperature": 0.7,
                },
            },
            timeout=60,
        )

        if resp.status_code != 200:
            error_body = resp.json()
            error_msg = error_body.get("error", {}).get("message", resp.text)
            if resp.status_code == 429:
                return jsonify({"error": "Rate limit reached. Please wait a moment and try again."}), 429
            if resp.status_code == 403 or "API_KEY_INVALID" in str(error_msg):
                return jsonify({"error": "Invalid Gemini API key. Please check the key in your .env file."}), 401
            return jsonify({"error": f"Gemini API error: {error_msg}"}), 500

        body = resp.json()
        text = body["candidates"][0]["content"]["parts"][0]["text"]
        # Strip markdown fences if the model wraps JSON in ```json ... ```
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0]
        result = json.loads(cleaned.strip())

        required_keys = {"differences", "agreements", "context", "next_steps"}
        if not required_keys.issubset(result.keys()):
            return jsonify({"error": "Unexpected response format from AI."}), 500

        return jsonify(result)

    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Please try again."}), 504
    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5050)
