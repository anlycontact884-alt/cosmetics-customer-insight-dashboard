# Dashboard thấu hiểu khách hàng (Streamlit)

## 1. Cấu trúc thư mục

```text
dashboard_thau_hieu_khach_hang/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
└── data/
    ├── model_metrics.csv
    ├── customer_insights_summary.csv
    ├── top_topics.csv
    └── sentiment_distribution.csv
```

## 2. Chạy thử trên máy

Cài Python 3.10+ rồi chạy:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 3. Đưa lên GitHub và Streamlit Community Cloud

1. Tạo repository GitHub mới.
2. Upload toàn bộ thư mục và giữ nguyên cấu trúc ở trên.
3. Vào Streamlit Community Cloud, chọn **New app**.
4. Chọn repository, branch và file chính `app.py`.
5. Deploy.

## 4. Font và cỡ chữ

- Giao diện và biểu đồ được thiết lập dùng Times New Roman.
- Cỡ chữ nhãn, trục, chú giải và số liệu trên biểu đồ được đặt tối thiểu 12 pt.
- Nếu môi trường Linux không có Times New Roman, ứng dụng dùng font serif thay thế. Để bảo đảm Times New Roman thực sự hiển thị trên máy chủ, cần cung cấp/cài font có giấy phép phù hợp; không nên đưa font thương mại lên repository công khai nếu chưa có quyền phân phối.

## 5. Định dạng các tệp dữ liệu

### `data/model_metrics.csv`

Các cột bắt buộc:
- `Chỉ số`
- `Naïve Bayes`
- `SVM`
- `Random Forest`
- `BERT`

Các giá trị hiện tại lấy theo bảng so sánh 4 mô hình đã cung cấp.

### `data/customer_insights_summary.csv`

Các cột bắt buộc:
- `Nhóm nhận định`
- `Số lượng chủ đề`
- `Tổng lượt đánh giá`

Số liệu hiện tại:
- Điểm hạn chế của khách hàng: 1 chủ đề, 24 lượt đánh giá
- Điểm mạnh của khách hàng: 19 chủ đề, 5.046 lượt đánh giá
- Chủ đề hỗn hợp / Cần theo dõi: 19 chủ đề, 7.567 lượt đánh giá

### `data/top_topics.csv`

Các cột bắt buộc:
- `Chủ đề`
- `Số lượt đánh giá`

Tệp đang để trống dữ liệu vì chưa có bảng Top Topics FINAL kèm số lượng chính xác. Hãy điền dữ liệu BERTopic thật vào đây; không nên dùng số minh họa.

### `data/sentiment_distribution.csv`

Các cột:
- `Cảm xúc`
- `Tỷ lệ`

Mặc định theo giao diện mẫu: Tích cực 69,4%; Tiêu cực 22,4%; Trung lập 8,2%.

## 6. Ghi chú về số liệu

Các KPI tổng quan được khai báo trong `app.py` theo ảnh dashboard mẫu:
- Tổng đánh giá: 40.324
- Sau xử lý: 18.534
- Tích cực: 69,4%
- Tiêu cực: 22,4%
- Trung lập: 8,2%
- Chủ đề: 39

Nếu kết quả FINAL của bạn thay đổi, cập nhật các biến trong phần `SỐ LIỆU MẶC ĐỊNH` của `app.py` và các tệp CSV tương ứng.

## 7. Cập nhật Top Topics

Bạn có thể:
- cập nhật trực tiếp `data/top_topics.csv` trong GitHub; hoặc
- tải CSV lên tại sidebar khi chạy ứng dụng.

Ví dụ cấu trúc (thay bằng kết quả thật):

```csv
Chủ đề,Số lượt đánh giá
Topic A,123
Topic B,100
```
