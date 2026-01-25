import pandas as pd
import numpy as np
import json
from sentence_transformers import SentenceTransformer

# Load model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Load your data
df = pd.read_excel("toyota_consumer_profiles.xlsx")

# Build descriptive text per model
model_texts = {}

for _, row in df.iterrows():
    model_name = row["model"]
    consumer = row["consumer_type"]
    sentiment = row["avg_sentiment"]
    mentions = row["mentions"]

    sentence = (
        f"{model_name} is associated with {consumer} "
        f"with sentiment {sentiment} based on {mentions} mentions."
    )

    model_texts.setdefault(model_name, []).append(sentence)

# Create embeddings per model
output = []

for model_name, sentences in model_texts.items():
    combined_text = " ".join(sentences)
    embedding = model.encode(combined_text)

    output.append({
        "model": model_name,
        "embedding": embedding.tolist(),
        "summary": combined_text[:300]
    })

# Save compact JSON
with open("toyota_embeddings.json", "w") as f:
    json.dump(output, f)

print("✅ Embeddings saved")