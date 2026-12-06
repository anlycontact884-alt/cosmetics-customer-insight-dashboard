# Cosmetics Customer Insight Dashboard

Dashboard Streamlit trực quan hóa quy trình nghiên cứu theo 8 trang:
1. Tổng quan quy trình
2. Chọn và chuẩn bị dữ liệu
3. Phân loại cảm xúc – BERT
4. Mô hình hóa chủ đề – BERTopic
5. Phân tích tích hợp
6. Thấu hiểu khách hàng
7. Hỗ trợ quyết định Marketing
8. Kiểm tra nhất quán dữ liệu

## Chạy trên máy
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Cập nhật GitHub
- Giữ nguyên file Power BI hiện có trong repository.
- Thay `app.py`, `README.md`, `requirements.txt` bằng các file trong gói này.
- Tải nguyên thư mục `data/` lên repository (giữ đúng tên thư mục và tên file).
- Commit và push các thay đổi.

## Lưu ý số liệu
Dashboard dùng BERT_Detailed_Evaluation.xlsx làm nguồn đánh giá BERT: Accuracy 89,46%, Macro-F1 74,29%.
File `bert_test_evaluation_metrics.csv` không khớp workbook nên không được sử dụng.
Một số file BERTopic có chênh lệch về Outlier (5.089 so với 5.240) và số đánh giá Customer Insights/non-outlier (13.294 so với 13.445). Dashboard trình bày riêng và ghi chú trong trang 08, không tự ý hợp nhất.

File `DATA_AUDIT.txt` ghi lại các điểm cần xác minh trước khi dùng số liệu trong báo cáo chính thức.
