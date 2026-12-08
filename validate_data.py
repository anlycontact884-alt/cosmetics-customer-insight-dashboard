from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parent / "data"
required = [
    "topic_sentiment.csv", "bertopic_top10_topics.csv",
    "marketing_decision_support.csv", "brand_topic_sentiment.csv",
    "representative_reviews.csv", "topic_product.csv",
    "topic_category.csv", "bert_evaluation.xlsx"
]
missing = [f for f in required if not (D / f).exists()]
if missing:
    raise SystemExit("Missing files: " + ", ".join(missing))

topic = pd.read_csv(D / "topic_sentiment.csv")
insight = pd.read_csv(D / "marketing_decision_support.csv")
brand = pd.read_csv(D / "brand_topic_sentiment.csv")
assert topic["topic_id"].nunique() == 39
assert len(insight) == 39
merged = topic[["topic_id", "Total"]].merge(
    insight[["topic_id", "Total"]], on="topic_id", suffixes=("_topic", "_insight")
)
assert len(merged) == 39 and (merged.Total_topic == merged.Total_insight).all()
brand_sum = brand.groupby("topic_id", as_index=False)["Total"].sum()
merged_brand = topic[["topic_id", "Total"]].merge(
    brand_sum, on="topic_id", suffixes=("_topic", "_brand")
)
assert len(merged_brand) == 39 and (merged_brand.Total_topic == merged_brand.Total_brand).all()
print("OK: required files exist; topic, insight and brand totals reconcile.")
