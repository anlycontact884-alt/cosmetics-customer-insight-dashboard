# Customer Insights Dashboard — GitHub Release

Dashboard Streamlit trình bày kết quả nghiên cứu phân tích cảm xúc khách hàng ngành mỹ phẩm.

## Cấu trúc
```text
customer_insights_dashboard/
├── app.py
├── requirements.txt
├── README.md
├── validate_data.py
└── data/
    ├── topic_sentiment.csv
    ├── bertopic_top10_topics.csv
    ├── marketing_decision_support.csv
    ├── brand_topic_sentiment.csv
    ├── representative_reviews.csv
    ├── topic_product.csv
    ├── topic_category.csv
    └── bert_evaluation.xlsx
```

**Bắt buộc:** Giữ thư mục `data/` cùng cấp với `app.py` và không đổi tên các file trong đó.

## Deploy GitHub + Streamlit Cloud
1. Giải nén ZIP.
2. Upload toàn bộ nội dung bên trong thư mục `customer_insights_dashboard_github` lên repository GitHub (không upload riêng `app.py`).
3. Commit/push.
4. Trong Streamlit Cloud chọn repository, branch và Main file path `app.py`.
5. Deploy hoặc Reboot app.

## Chạy local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Các phân hệ trực quan hóa
- Tổng quan: 6 KPI; donut cảm xúc; Top chủ đề; chủ đề có tỷ lệ tiêu cực cao; điểm mạnh; cơ cấu cảm xúc theo chủ đề; thương hiệu có tỷ lệ tiêu cực cao.
- Phân tích tích hợp: Topic × Sentiment; quy mô và tỷ lệ tiêu cực; danh mục sản phẩm; sản phẩm; Brand × Topic × Sentiment.
- BERT: Accuracy, Macro F1, Weighted F1, Confusion Matrix, Normalized Confusion Matrix, Precision/Recall/F1 theo lớp và các trường hợp phân loại nhầm.
- Customer Insights: bộ lọc nhóm insight, Topic ID, từ khóa; bảng 39 chủ đề.
- Hỗ trợ quyết định: biểu đồ định hướng marketing và bảng trạng thái theo chủ đề.
- Tiếng nói khách hàng: đánh giá đại diện theo chủ đề và cảm xúc.

## Kiểm tra tính nhất quán
Bộ file được chọn và đóng gói có các đối chiếu:
- `topic_sentiment.csv`: 39 chủ đề, tổng 12.637 đánh giá.
- `marketing_decision_support.csv`: 39 chủ đề; tổng đánh giá từng topic khớp Topic × Sentiment.
- `brand_topic_sentiment.csv`: tổng theo topic khớp Topic × Sentiment.
- `bertopic_top10_topics.csv`: số lượng 10 topic khớp Topic × Sentiment.
- `bert_evaluation.xlsx`: 5 sheet Classification_Report, Confusion_Matrix, Normalized_CM, Per_Class_Metrics, Misclassified.

Phân bố cảm xúc ban đầu được đưa vào dashboard theo số liệu đã xác nhận: 40.324 đánh giá gồm 9.034 tiêu cực, 3.305 trung lập và 27.985 tích cực. Số liệu này được khai báo trong `app.py` vì không có CSV phân bố ban đầu riêng trong nhóm file đóng gói.

**Lưu ý:** Tổng 12.637 trong bảng Topic × Sentiment là tổng đánh giá thuộc 39 chủ đề. Dashboard không tự gán phần chênh lệch với 18.534 đánh giá sau tiền xử lý thành số outlier, vì các file xuất từ những lần chạy khác nhau có số outlier không đồng nhất.
