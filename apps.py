# save as app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import numpy as np
from sentence_transformers import SentenceTransformer

app = Flask(__name__)
CORS(app)

# Load precomputed embeddings
with open("toyota_embeddings_dominant.json", "r") as f:
    cars = json.load(f)

# Load transformer for queries
model = SentenceTransformer("all-MiniLM-L6-v2")

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

@app.route("/search", methods=["POST"])
def search():
    data = request.json
    query = data.get("query", "")
    if not query:
        return jsonify({"error": "No query provided"}), 400

    query_embedding = model.encode(query).tolist()

    results = []
    for car in cars:
        score = cosine_similarity(query_embedding, car["embedding"])
        results.append({
            "model": car["model"],
            "score": float(score),
            "summary": car["summary"]
        })

    # Sort descending
    results.sort(key=lambda x: x["score"], reverse=True)

    # Return top 3
    return jsonify(results[:3])

if __name__ == "__main__":
    app.run(debug=True)