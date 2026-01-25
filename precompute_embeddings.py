from flask import Flask, request, jsonify
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import torch

print("🚀 Starting Toyota Recommendation Backend")

# -------------------------
# LOAD DATA (ONCE)
# -------------------------
print("📄 Loading data...")
profiles = pd.read_excel("toyota_consumer_profiles.xlsx")

model_data = (
    profiles
    .groupby("model")
    .agg(
        avg_sentiment=("avg_sentiment", "mean"),
        themes=("consumer_type", lambda x: list(set(x))),
        mentions=("mentions", "sum")
    )
    .reset_index()
)

model_data["description"] = model_data.apply(
    lambda r: f"{r.model}. Themes: {', '.join(r.themes)}. Sentiment {round(r.avg_sentiment,2)}",
    axis=1
)

print(f"✅ Loaded {len(model_data)} models")

# -------------------------
# LOAD MODEL + PRECOMPUTE EMBEDDINGS
# -------------------------
print("🧠 Loading sentence transformer...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

print("🔢 Precomputing embeddings...")
model_embeddings = embedder.encode(
    model_data["description"].tolist(),
    convert_to_tensor=True
)

print("✅ Backend ready")

# -------------------------
# FLASK APP
# -------------------------
app = Flask(__name__)

@app.route("/search", methods=["POST"])
def search():
    data = request.json
    query = data.get("query", "").strip()

    if not query:
        return jsonify([])

    # Embed query (FAST: ~20ms)
    q_emb = embedder.encode(query, convert_to_tensor=True)

    # Similarity (VERY FAST)
    scores = util.cos_sim(q_emb, model_embeddings)[0]

    # Rank
    top_idx = torch.topk(scores, k=min(5, len(scores))).indices.tolist()

    results = []
    for i in top_idx:
        r = model_data.iloc[i]
        results.append({
            "model": r.model,
            "themes": r.themes,
            "sentiment": round(r.avg_sentiment, 2),
            "confidence": round(float(scores[i]), 3),
            "description": r.description
        })

    print(f"🔍 Query handled: '{query}'")
    return jsonify(results)

if __name__ == "__main__":
    # NO DEBUG, NO RELOADER — FAST & CLEAN
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)