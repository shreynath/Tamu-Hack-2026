import pandas as pd
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer

print("🚀 Building Toyota semantic index...")

# Load data
df = pd.read_excel("toyota_consumer_profiles.xlsx")

# Aggregate data per model
model_data = (
    df.groupby("model")
    .agg(
        avg_sentiment=("avg_sentiment", "mean"),
        themes=("consumer_type", lambda x: list(set(x))),
        mentions=("mentions", "sum")
    )
    .reset_index()
)

# Generate textual description per model
model_data["description"] = model_data.apply(
    lambda r: f"{r.model}. Themes: {', '.join(r.themes)}. Sentiment score: {round(r.avg_sentiment,2)}.",
    axis=1
)

# Load small, fast embedding model
print("🧠 Loading sentence transformer...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Compute embeddings ONCE
print("🔢 Computing embeddings...")
embeddings = embedder.encode(model_data["description"].tolist(), convert_to_tensor=True)

# Save embeddings and data
np.save("model_embeddings.npy", embeddings.cpu().numpy())
model_data.to_pickle("model_data.pkl")

print(f"✅ Embeddings computed for {len(model_data)} models")
print("Run server.py next")