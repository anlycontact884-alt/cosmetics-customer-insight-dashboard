# Dashboard kết quả nghiên cứu

## Chạy trên máy cá nhân
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Chỉnh sửa trên GitHub
Mở `app.py` và sửa trực tiếp các bảng dữ liệu ở phần đầu:
- `PREPROCESSING`: Bảng 5
- `SENTIMENT`: Bảng 6
- `MODELS`: Bảng 7
- `SEEDS`: Bảng 8
- `CONFIGS`: Bảng 9
- `TOPICS`: Bảng 10
- `INSIGHTS`: Bảng 11

## Lưu ý số liệu cần xác minh
Bảng 7 ghi Macro-F1 của BERT là 0,7429 (74,29%), nhưng phần nhận xét trong nội dung nghiên cứu ghi 75,86%. Dashboard giữ nguyên giá trị trong bảng (0,7429) và hiển thị cảnh báo để bạn thống nhất trước khi nộp.
Confusion Matrix chỉ hiển thị các số được nêu trong mô tả; không tự suy diễn các ô còn thiếu.
