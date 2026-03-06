# Life World Decoder — US–China Perspective Analyzer

A simple AI-powered tool that takes two perspectives on a US–China issue and produces a structured analysis of their **differences**, **potential common ground**, and **cultural/historical roots** of the disagreement.

Built as a demonstration of AI use cases for a global politics course.

## Setup

1. **Create a virtual environment and install dependencies:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Add your OpenAI API key:**

```bash
cp .env.example .env
# Edit .env and paste your key
```

3. **Run the app:**

```bash
python app.py
```

4. **Open** [http://localhost:5050](http://localhost:5050) in your browser.

## How It Works

1. Enter an optional **topic** (e.g., "South China Sea disputes").
2. Type or paste a **US-aligned perspective** and a **China-aligned perspective**.
3. Click **Analyze Perspectives** — the app sends both viewpoints to GPT-4o-mini, which returns:
   - **Key Differences** — the core disagreements
   - **Common Ground** — genuine potential areas of agreement
   - **Cultural & Historical Context** — the deeper reasons each side holds its position

Preset examples are included for quick demos (South China Sea, Semiconductors, Taiwan, Climate).

## Tech Stack

- **Backend:** Python / Flask
- **AI:** OpenAI GPT-4o-mini (via structured JSON output)
- **Frontend:** Vanilla HTML/CSS/JS (no build step)
