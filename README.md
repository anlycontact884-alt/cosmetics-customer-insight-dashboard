# Cosmetics Customer Insight Dashboard (39 Topics)

## Files
- `app.py`: Streamlit dashboard.
- `requirements.txt`: Python dependencies.
- `PowerBI_Cosmetics_Customer_Insight_39Topics.xlsx`: workbook containing the latest 39-topic analysis tables.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy / update on GitHub and Streamlit Community Cloud
1. Open the GitHub repository connected to your Streamlit app.
2. Replace the existing `app.py` and `requirements.txt` with the files in this package.
3. Upload `PowerBI_Cosmetics_Customer_Insight_39Topics.xlsx` to the repository root (same folder as `app.py`).
4. Add or replace `README.md` if desired.
5. Commit the changes to the branch configured in Streamlit Community Cloud (usually `main`).
6. In Streamlit Community Cloud, confirm the app points to the correct repository, branch, and `app.py`. Reboot the app if it does not redeploy automatically.

## Data scope and interpretation
- 18,534 unique normalized review texts in the modeling dataset.
- 39 meaningful BERTopic topics.
- 13,168 texts assigned to topics (71.05%); 5,366 outliers (28.95%).
- Topic sentiment and Customer Insights are calculated over the 13,168 assigned texts.
- Customer Pain Point: negative count >= 10 and negative rate >= 50%.
- Customer Strength: positive count >= 10 and positive rate >= 70%.
- Remaining topics: Mixed / Monitor.
- Product and category tables represent review-product/category association counts. These counts should not be interpreted as unique review counts unless the source aggregation guarantees uniqueness.
