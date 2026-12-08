# Customer Insights Dashboard

## Cấu trúc thư mục bắt buộc

```text
customer_insights_dashboard/
├── app.py
├── requirements.txt
└── data/
    ├── customer_insights.csv
    ├── marketing_directions.csv
    ├── topic_sentiment.csv
    ├── bertopic_top10_keywords.csv
    ├── brand_topic_sentiment.csv
    ├── representative_reviews.csv
    └── bert_evaluation.xlsx
```

## Chạy trên máy cá nhân

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy trên Streamlit Community Cloud

1. Giải nén gói ZIP.
2. Đưa **app.py, requirements.txt và toàn bộ thư mục data/** lên cùng một GitHub repository.
3. Trong Streamlit Cloud, chọn repository đó và đặt Main file path là `app.py` (hoặc `customer_insights_dashboard/app.py` nếu giữ nguyên thư mục cha).
4. Deploy lại ứng dụng.

**Quan trọng:** Không chỉ tải riêng `app.py`. Nếu thiếu thư mục `data/`, ứng dụng sẽ không có dữ liệu để vẽ các biểu đồ BERTopic, Customer Insights và BERT.

Dashboard gồm: KPI, cơ cấu cảm xúc, Top chủ đề, điểm đau, điểm mạnh, Topic × Sentiment, thương hiệu × cảm xúc, đánh giá BERT, bảng Customer Insights, định hướng marketing và đánh giá đại diện.
