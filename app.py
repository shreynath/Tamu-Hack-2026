# =========================
# TOYOTA REDDIT ANALYSIS
# WITH PROGRESS BARS
# =========================

import praw
import pandas as pd
import datetime as dt
import os
import re
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
from sentence_transformers import SentenceTransformer, util
from tqdm import tqdm

# -------------------------
# REDDIT API (YOUR CREDENTIALS)
# -------------------------
reddit = praw.Reddit(
    client_id=os.environ["REDDIT_CLIENT_ID"],
    client_secret=os.environ["REDDIT_CLIENT_SECRET"],
    user_agent=os.environ.get("REDDIT_USER_AGENT", "toyota-research/1.0"),
    username=os.environ["REDDIT_USERNAME"],
    password=os.environ["REDDIT_PASSWORD"],
)

# -------------------------
# TOYOTA MODEL ALIASES (CRITICAL FIX)
# -------------------------
TOYOTA_MODEL_ALIASES = {
    "Corolla": [r"\bcorolla\b"],
    "GR Corolla": [r"\bgr\s?corolla\b"],
    "Camry": [r"\bcamry\b"],
    "Prius": [r"\bprius\b"],
    "Avalon": [r"\bavalon\b"],
    "GR Supra": [r"\bgr\s?supra\b", r"\bsupra\b"],
    "GR86": [r"\bgr\s?86\b", r"\bgt\s?86\b", r"\b86\b"],
    "RAV4": [r"\brav[\s\-]?4\b"],
    "Highlander": [r"\bhighlander\b"],
    "Grand Highlander": [r"\bgrand\s?highlander\b"],
    "4Runner": [r"\b4runner\b"],
    "Sequoia": [r"\bsequoia\b"],
    "Land Cruiser": [r"\bland\s?cruiser\b"],
    "Venza": [r"\bvenza\b"],
    "Crown": [r"\bcrown\b"],
    "C-HR": [r"\bc[\-\s]?hr\b"],
    "Tacoma": [r"\btacoma\b"],
    "Tundra": [r"\btundra\b"],
    "Sienna": [r"\bsienna\b"],
    "bZ4X": [r"\bbz4x\b"]
}

SUBREDDIT = "toyota"
POST_LIMIT = 3000
CUTOFF_DATE = dt.datetime(2020, 1, 1).timestamp()

# -------------------------
# STEP 1: COLLECT REDDIT DATA
# RATE-LIMIT SAFE + CLEAN PROGRESS
# -------------------------

rows = []
subreddit = reddit.subreddit(SUBREDDIT)

print("\n🚗 Collecting Toyota subreddit data...\n")

# ---- Collect submissions ----
submissions = [
    s for s in tqdm(
        subreddit.new(limit=POST_LIMIT),
        desc="Fetching posts",
        unit="post"
    )
    if s.created_utc >= CUTOFF_DATE
]

print(f"\n✅ Collected {len(submissions)} posts\n")

# ---- Fetch ALL comments ONCE ----
print("📥 Fetching comments (this takes a bit)...")

all_comments = []
for submission in tqdm(submissions, desc="Fetching comments", unit="post"):
    try:
        submission.comments.replace_more(limit=None)
        all_comments.extend(submission.comments.list())
    except Exception as e:
        print(f"⚠️ Skipped a post due to error: {e}")
        continue

print(f"\n✅ Total comments fetched: {len(all_comments):,}\n")

# ---- Process comments with ONE clean progress bar ----
with tqdm(
    total=len(all_comments),
    desc="Processing comments",
    unit="comment",
    ncols=100
) as pbar:

    for comment in all_comments:
        pbar.update(1)

        if comment.body in ["[deleted]", "[removed]"] or len(comment.body) < 30:
            continue

        submission = comment.submission
        text = f"{submission.title} {submission.selftext} {comment.body}".lower()

        for model, patterns in TOYOTA_MODEL_ALIASES.items():
            if any(re.search(p, text) for p in patterns):
                rows.append({
                    "model": model,
                    "post_title": submission.title,
                    "post_body": submission.selftext,
                    "comment_body": comment.body,
                    "post_score": submission.score,
                    "comment_score": comment.score,
                    "created": dt.datetime.fromtimestamp(comment.created_utc)
                })

df = pd.DataFrame(rows)
df.to_csv("toyota_reddit_raw.csv", index=False)

print(f"\n✅ Saved {len(df)} rows to toyota_reddit_raw.csv")

# -------------------------
# STEP 2: SENTIMENT ANALYSIS
# -------------------------
nltk.download("vader_lexicon")
sia = SentimentIntensityAnalyzer()

def sentiment_analysis(text):
    vader = sia.polarity_scores(text)["compound"]
    blob = TextBlob(text).sentiment.polarity
    combined = (vader + blob) / 2

    if combined > 0.05:
        label = "Positive"
    elif combined < -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return vader, blob, combined, label

print("\n🧠 Running sentiment analysis...\n")

tqdm.pandas(desc="Sentiment Progress")

df[["vader", "textblob", "sentiment_score", "sentiment_label"]] = (
    df["comment_body"]
    .astype(str)
    .progress_apply(lambda x: pd.Series(sentiment_analysis(x)))
)

df.to_csv("toyota_sentiment_scored.csv", index=False)

# -------------------------
# STEP 3: CONSUMER THEME DETECTION (BATCH OPTIMIZED)
# -------------------------
model_embed = SentenceTransformer("all-MiniLM-L6-v2")

CONSUMER_THEMES = {
    "budget conscious": "Affordable cheap value reliable commuter",
    "performance enthusiast": "Speed horsepower turbo GR racing",
    "family focused": "Kids safety space third row family",
    "off-road adventure": "Off-road trail camping 4x4 overland",
    "eco conscious": "Hybrid MPG fuel economy electric",
    "luxury comfort": "Interior comfort quiet smooth premium",
    "work utility": "Towing payload hauling truck work",
    "tech focused": "Infotainment technology sensors screen"
}

theme_names = list(CONSUMER_THEMES.keys())
theme_embeddings = model_embed.encode(
    list(CONSUMER_THEMES.values()),
    convert_to_tensor=True
)

print("\n🎯 Detecting consumer themes...\n")

comment_embeddings = model_embed.encode(
    df["comment_body"].astype(str).tolist(),
    convert_to_tensor=True,
    show_progress_bar=True
)

similarities = util.cos_sim(comment_embeddings, theme_embeddings)

df["consumer_type"] = [
    [theme_names[i] for i, s in enumerate(row) if s > 0.45]
    for row in similarities
]

# -------------------------
# STEP 4: MODEL → CONSUMER PROFILE
# -------------------------
exploded = df.explode("consumer_type").dropna(subset=["consumer_type"])

profiles = (
    exploded
    .groupby(["model", "consumer_type"])
    .agg(
        mentions=("consumer_type", "count"),
        avg_sentiment=("sentiment_score", "mean")
    )
    .reset_index()
    .sort_values(["model", "mentions"], ascending=False)
)

profiles.to_excel("toyota_consumer_profiles.xlsx", index=False)

print("\n🏁 DONE!")
print("📄 Files created:")
print(" - toyota_reddit_raw.csv")
print(" - toyota_sentiment_scored.csv")
print(" - toyota_consumer_profiles.xlsx")
