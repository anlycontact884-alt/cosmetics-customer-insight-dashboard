# Customer Insights Dashboard

Dashboard Streamlit phục vụ giai đoạn **Hỗ trợ quyết định Marketing** bằng cách trình bày kết quả của các giai đoạn nghiên cứu trước đó. Không có module riêng tên "Marketing Decisions".

## Chạy local

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Deploy lên GitHub + Streamlit Community Cloud

1. Tạo một repository GitHub mới.
2. Upload toàn bộ thư mục dự án, giữ nguyên cấu trúc `app.py`, `requirements.txt`, `data/`.
3. Mở https://share.streamlit.io/ và đăng nhập bằng GitHub.
4. Chọn **New app**, chọn repository, branch và file `app.py`.
5. Chọn **Deploy**.

## Các trang

- Tổng quan
- Dữ liệu nghiên cứu
- Đánh giá BERT
- Chủ đề BERTopic
- Phân tích tích hợp
- Customer Insights

## Lưu ý dữ liệu

Bộ kết quả có nhiều file thuộc các lần chạy khác nhau. Dashboard đang ưu tiên cấu hình BERTopic **40 topics, random seed 2026**, với các bảng tổng hợp có tổng 12.637 đánh giá và file kiểm định seed 2026. File `bert_test_evaluation_metrics.csv` không được dùng vì chỉ số không khớp workbook `BERT_Detailed_Evaluation.xlsx`; chỉ số BERT được đọc từ workbook chi tiết.

File kiểm định seed 2026 ghi nhận:
- 18.534 đánh giá trong `model_df`
- 5.897 outlier (Topic -1), tương đương 31,82%
- 12.637 đánh giá thuộc 39 chủ đề có ý nghĩa
- Liên kết sản phẩm: 0/39 chủ đề; thương hiệu: 8/39; danh mục: 16/39

Các bảng khác có thể chứa kết quả từ lần chạy khác. Không thay thế các file trong thư mục `data/` bằng file khác nếu chưa đối chiếu cấu hình và kiểm định.
