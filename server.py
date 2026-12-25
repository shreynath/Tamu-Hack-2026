from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import os
import traceback
import re
import requests

# -----------------------------
# Single Flask app
# -----------------------------
app = Flask(__name__, static_folder="static")
CORS(app)

print("⚡ Starting Toyota Recommendation Engine Backend...")

# -----------------------------
# Gemini API
# -----------------------------
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

@app.route("/gemini", methods=["POST"])
def gemini():
    try:
        if not GEMINI_API_KEY:
            return jsonify({"error": "GEMINI_API_KEY is not configured"}), 503

        data = request.get_json(force=True)
        prompt = data.get("prompt", "").strip()
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400

        model_id = "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent"

        headers = {"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY}
        body = {"contents": [{"parts": [{"text": prompt}]}]}

        response = requests.post(url, headers=headers, json=body, timeout=15)
        response.raise_for_status()
        resp_json = response.json()

        candidates = resp_json.get("candidates", [])
        text_output = ""
        if candidates:
            text_output = "".join([p.get("text", "") for p in candidates[0].get("content", {}).get("parts", [])])

        if not text_output:
            text_output = "Failed to generate description via Gemini."

        return jsonify({"text": text_output})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Gemini API call failed", "details": str(e)}), 500

# -----------------------------
# Text normalization
# -----------------------------
def normalize(text):
    if not text:
        return []
    text = str(text).lower()
    text = re.sub(r"[-_/]", " ", text)
    text = re.sub(r"[^\w\s]", "", text)
    return text.split()

# -----------------------------
# Synonyms
# -----------------------------
SYNONYMS = {
    "fast": {"performance", "sport", "sports", "speed", "racing"},
    "speed": {"fast", "performance"},
    "sport": {"fast", "performance"},
    "offroad": {"off", "road", "trail", "4x4"},
    "family": {"kids", "space", "row", "seating"},
    "eco": {"hybrid", "electric", "efficient"},
    "luxury": {"premium", "comfort", "refined"},
}

def expand_tokens(tokens):
    expanded = set(tokens)
    for t in list(tokens):
        expanded |= SYNONYMS.get(t, set())
    return expanded

# -----------------------------
# Model priority
# -----------------------------
MODEL_PRIORITY = {
    "GR Supra": 8,
    "GR Corolla": 7,
    "GR86": 6
}

print("⚡ Starting Toyota Recommendation Engine Backend...")

# -----------------------------
# Load optional model_data.pkl
# -----------------------------
model_lookup = {}
if os.path.exists("model_data.pkl"):
    try:
        df = pd.read_pickle("model_data.pkl")
        for _, row in df.iterrows():
            model = row.get("model")
            if model:
                model_lookup[model] = {
                    "themes": row.get("themes") if isinstance(row.get("themes"), list) else [],
                    "description": row.get("description") if isinstance(row.get("description"), str) else ""
                }
    except Exception:
        traceback.print_exc()

# -----------------------------
# Fallback cars (SAFE)
# -----------------------------
fallback_cars = [
    {"model": "4Runner", "image": "/images/4runner.avif", "description": "Rugged off-road SUV for adventure.", "themes": ["off-road adventure", "family focused"]},
    {"model": "Avalon", "image": "/images/avalon.avif", "description": "Large comfortable sedan.", "themes": ["luxury comfort"]},
    {"model": "bz4X", "image": "/images/bz4x.avif", "description": "Electric crossover.", "themes": ["eco conscious"]},
    {"model": "C-HR", "image": "/images/c-hr.avif", "description": "Compact urban crossover.", "themes": ["budget conscious"]},
    {"model": "Camry", "image": "/images/camry.avif", "description": "Balanced sedan with performance.", "themes": ["performance enthusiast"]},
    {"model": "Corolla", "image": "/images/corolla.avif", "description": "Affordable daily driver.", "themes": ["eco conscious"]},
    {"model": "Crown", "image": "/images/crown.avif", "description": "Premium sedan.", "themes": ["luxury comfort"]},
    {"model": "GR Corolla", "image": "/images/gr-corolla.avif", "description": "High-performance hatchback.", "themes": ["performance enthusiast"]},
    {"model": "GR Supra", "image": "/images/supra.avif", "description": "Iconic sports car.", "themes": ["performance enthusiast"]},
    {"model": "GR86", "image": "/images/gr86.avif", "description": "Lightweight sports coupe.", "themes": ["performance enthusiast"]},
    {"model": "Grand Highlander", "image": "/images/grand-highlander.avif", "description": "Three-row family SUV.", "themes": ["family focused"]},
    {"model": "Highlander", "image": "/images/highlander.avif", "description": "Versatile family SUV.", "themes": ["family focused"]},
    {"model": "Land Cruiser", "image": "/images/land-cruiser.avif", "description": "Legendary off-road SUV.", "themes": ["off-road adventure"]},
    {"model": "Prius", "image": "/images/prius.avif", "description": "Hybrid efficiency leader.", "themes": ["eco conscious"]},
    {"model": "RAV4", "image": "/images/rav4.avif", "description": "Compact adventure SUV.", "themes": ["off-road adventure"]},
    {"model": "Sequoia", "image": "/images/sequoia.avif", "description": "Large family SUV.", "themes": ["family focused"]},
    {"model": "Sienna", "image": "/images/sienna.avif", "description": "Family minivan.", "themes": ["family focused"]},
    {"model": "Tacoma", "image": "/images/tacoma.avif", "description": "Off-road pickup.", "themes": ["off-road adventure"]},
    {"model": "Tundra", "image": "/images/tundra.avif", "description": "Full-size truck.", "themes": ["work utility"]},
    {"model": "Venza", "image": "/images/venza.avif", "description": "Hybrid luxury crossover.", "themes": ["eco conscious"]},
]

# -----------------------------
# Build safe model map
# -----------------------------
cars_by_model = {}
for c in fallback_cars:
    model = c["model"]
    lookup = model_lookup.get(model, {})
    cars_by_model[model] = {
        "model": model,
        "image": c["image"],
        "description": lookup.get("description") or c["description"],
        "themes": lookup.get("themes") or c["themes"]
    }

# -----------------------------
# Substitute logic
# -----------------------------
def find_substitutes(model, top_n=2):
    tokens = set(normalize(model))
    subs = []
    for m in cars_by_model:
        if m != model and tokens & set(normalize(m)):
            subs.append(m)
    for m in cars_by_model:
        if m != model and m not in subs:
            subs.append(m)
        if len(subs) >= top_n:
            break
    return subs[:top_n]

# -----------------------------
# SEARCH ROUTE (CRASH-PROOF)
# -----------------------------
@app.route("/search", methods=["POST"])
def search():
    try:
        query = (request.get_json(force=True) or {}).get("query", "").strip()
        if not query:
            return jsonify([])

        q_tokens = expand_tokens(set(normalize(query)))
        scored = []

        for model, info in cars_by_model.items():
            score = 0

            name_tokens = set(normalize(model))
            theme_tokens = set(normalize(" ".join(info["themes"] or [])))
            desc_tokens = set(normalize(info["description"]))

            if query.lower() in model.lower():
                score += 25

            score += len(q_tokens & name_tokens) * 8
            score += len(q_tokens & theme_tokens) * 6
            score += len(q_tokens & desc_tokens) * 2

            if q_tokens & (name_tokens | theme_tokens | desc_tokens):
                score += MODEL_PRIORITY.get(model, 0)

            if score > 0:
                scored.append((score, {
                    "model": model,
                    "image": info["image"],
                    "description": info["description"],
                    "themes": info["themes"],
                    "substitutes": find_substitutes(model)
                }))

        scored.sort(key=lambda x: x[0], reverse=True)

        results, used_themes = [], set()
        for _, item in scored:
            t = set(normalize(" ".join(item["themes"])))
            if not (t & used_themes) or len(results) < 5:
                results.append(item)
                used_themes |= t
            if len(results) == 5:
                break

        return jsonify(results)

    except Exception:
        traceback.print_exc()
        return jsonify({"error": "backend crash"}), 500

# -----------------------------
# Static
# -----------------------------
@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

if __name__ == "__main__":
    print("Backend ready on http://127.0.0.1:5000")
    app.run(debug=True)
