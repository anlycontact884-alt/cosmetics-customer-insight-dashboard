# Bảng điều hành thấu hiểu khách hàng — Streamlit

## Cấu trúc repository

```text
dashboard_thau_hieu_khach_hang_final/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
└── data/
    ├── model_metrics.csv
    ├── sentiment_distribution.csv
    └── top10_topics.csv
```

## Chạy trên máy tính

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy trên Streamlit Community Cloud

1. Tạo repository GitHub mới.
2. Upload toàn bộ nội dung thư mục này, giữ nguyên cấu trúc.
3. Truy cập https://share.streamlit.io/ và chọn **New app**.
4. Chọn repository, branch và file chính `app.py`.
5. Chọn **Deploy**.

## Thiết kế

- Bố cục theo ảnh dashboard cuối cùng: thanh tiêu đề, 6 KPI, biểu đồ donut cảm xúc, biểu đồ cột so sánh 4 mô hình và biểu đồ thanh ngang Top 10 BERTopic.
- Màu 4 mô hình: xanh dương, vàng, đỏ, xanh lá.
- Các nhãn trục, chú giải, số liệu trên biểu đồ được đặt cỡ chữ từ 12 pt.
- Font giao diện và biểu đồ được khai báo là Times New Roman.

### Lưu ý về Times New Roman trên Streamlit Cloud

Streamlit Community Cloud chạy trên Linux và thường không cài sẵn Times New Roman. Code đã yêu cầu Times New Roman và đặt Liberation Serif làm font dự phòng. Vì vậy, nếu máy chủ không có Times New Roman, trình duyệt sẽ hiển thị font dự phòng. Muốn bảo đảm Times New Roman thật sự, bạn cần cài font có giấy phép phù hợp trong môi trường triển khai; không tải font thương mại lên repository công khai nếu không có quyền phân phối.

## Nguồn và kiểm tra dữ liệu

- `model_metrics.csv`: số liệu theo bảng so sánh 4 mô hình đã cung cấp.
- `sentiment_distribution.csv`: tỷ lệ 69,4% tích cực; 22,4% tiêu cực; 8,2% trung lập.
- `top10_topics.csv`: số lượt của 10 chủ đề theo bảng `LARGEST TOPICS — 50` đã tra cứu.

**Quan trọng:** tên tiếng Việt trong Top 10 là nhãn diễn giải cho mục đích trình bày. Trước khi dùng trong báo cáo học thuật, hãy đối chiếu lại tên chủ đề với `Name`, `Representation` và các review đại diện trong kết quả BERTopic. Ngoài ra, các KPI 39 chủ đề, 19 điểm mạnh, 19 điểm hạn chế, 1 cần theo dõi được trình bày đúng theo ảnh dashboard mẫu; nếu cách phân nhóm này thay đổi theo bảng Customer Insights FINAL, hãy cập nhật trực tiếp danh sách `kpi_values` trong `app.py`.
