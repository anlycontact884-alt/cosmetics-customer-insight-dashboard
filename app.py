import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Bảng điều hành thấu hiểu khách hàng",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Màu sắc theo dashboard mẫu
COLORS = {
    "Naïve Bayes": "#2563EB",   # xanh dương
    "SVM": "#F4C542",           # vàng
    "Random Forest": "#E53935", # đỏ
    "BERT": "#2E9D50",          # xanh lá
    "Tích cực": "#2E9D50",
    "Tiêu cực": "#E53935",
    "Trung lập": "#F4C542",
    "Top 10": "#315F85",
}
FONT = "Times New Roman"

st.markdown(f"""
<style>
html, body, [class*="css"], p, div, span, label, input, button {{
    font-family: "{FONT}", "Liberation Serif", serif !important;
}}
.block-container {{padding-top: 1rem; padding-bottom: 1.5rem; max-width: 1600px;}}
.header {{
    background: #173B5E; color: #fff; border-radius: 7px;
    padding: 11px 16px; font-size: 23px; font-weight: bold;
    margin-bottom: 10px;
}}
.kpi {{
    border: 1px solid #D9DEE5; border-radius: 7px; background: #fff;
    padding: 8px 10px; min-height: 72px;
}}
.kpi-value {{font-size: 23px; font-weight: bold; color: #20252B;}}
.kpi-label {{font-size: 14px; color: #58636F; margin-top: 4px;}}
.section-title {{font-size: 16px; font-weight: bold; color: #26384A; margin: 3px 0 6px;}}
div[data-testid="stPlotlyChart"] {{border: 1px solid #E5E8EC; border-radius: 7px; padding: 3px;}}
</style>
""", unsafe_allow_html=True)

def fmt_int(v):
    return f"{int(v):,}".replace(",", ".")

def load_table(upload, filepath, fallback):
    if upload is not None:
        try:
            return pd.read_csv(upload)
        except Exception as e:
            st.sidebar.error(f"Không đọc được tệp: {e}")
    p = Path(filepath)
    if p.exists():
        try:
            return pd.read_csv(p)
        except Exception:
            pass
    return fallback.copy()

def style_plot(fig, height=None):
    fig.update_layout(
        font=dict(family=FONT, size=12, color="#20252B"),
        legend=dict(font=dict(family=FONT, size=12)),
        margin=dict(l=12, r=18, t=35, b=40),
    )
    fig.update_xaxes(tickfont=dict(family=FONT, size=12), title_font=dict(family=FONT, size=12))
    fig.update_yaxes(tickfont=dict(family=FONT, size=12), title_font=dict(family=FONT, size=12))
    if height:
        fig.update_layout(height=height)
    return fig

# Các số liệu KPI được nhập theo dashboard mẫu của người dùng.
kpi_values = [
    ("Tổng đánh giá", "40.324"),
    ("Sau xử lý", "18.534"),
    ("Chủ đề", "39"),
    ("Điểm mạnh", "19"),
    ("Điểm hạn chế", "19"),
    ("Cần theo dõi", "1"),
]

# Kết quả so sánh 4 mô hình theo bảng người dùng đã cung cấp.
model_default = pd.DataFrame({
    "Chỉ số": ["Accuracy", "Precision", "Recall", "Macro-F1", "Weighted-F1"],
    "Naïve Bayes": [0.7392, 0.5657, 0.3989, 0.3900, 0.6590],
    "SVM": [0.8678, 0.7328, 0.6496, 0.6630, 0.8497],
    "Random Forest": [0.7978, 0.8742, 0.5000, 0.5116, 0.7527],
    "BERT": [0.8969, 0.7605, 0.7673, 0.7638, 0.8977],
})

# Phân bố cảm xúc theo dashboard mẫu.
sentiment_default = pd.DataFrame({
    "Cảm xúc": ["Tích cực", "Tiêu cực", "Trung lập"],
    "Tỷ lệ": [69.4, 22.4, 8.2],
})

# Top 10 chủ đề từ BERTopic Config 40 — Random Seed 2026.
# Nhãn tiếng Việt là diễn giải nội dung dựa trên tên/từ khóa chủ đề.
topics_default = pd.DataFrame({
    "Chủ đề": [
        "Chăm sóc da và da mụn (Topic 0)",
        "Mùi hương sản phẩm (Topic 1)",
        "Môi và sản phẩm dưỡng môi (Topic 2)",
        "Chăm sóc vùng mắt (Topic 3)",
        "Đánh giá sản phẩm nói chung (Topic 4)",
        "Chống nắng và chỉ số SPF (Topic 5)",
        "Chăm sóc và cải thiện tình trạng da (Topic 6)",
        "Phản ứng kích ứng và dị ứng da (Topic 7)",
        "Toner và sản phẩm cân bằng da (Topic 8)",
        "Vitamin, serum và niacinamide (Topic 9)",
    ],
    "Số lượt đánh giá": [3638, 1911, 1799, 1157, 1111, 609, 546, 270, 184, 179],
})

with st.sidebar:
    st.header("Cập nhật dữ liệu")
    st.caption("Tải CSV để thay dữ liệu mặc định trong dashboard.")
    model_upload = st.file_uploader("Kết quả 4 mô hình", type="csv")
    sentiment_upload = st.file_uploader("Phân bố cảm xúc", type="csv")
    topics_upload = st.file_uploader("Top 10 chủ đề BERTopic", type="csv")
    st.divider()
    st.caption("Cột yêu cầu được ghi trong README.md.")

model_df = load_table(model_upload, "data/model_metrics.csv", model_default)
sentiment_df = load_table(sentiment_upload, "data/sentiment_distribution.csv", sentiment_default)
topics_df = load_table(topics_upload, "data/top10_topics.csv", topics_default)

st.markdown('<div class="header">BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</div>', unsafe_allow_html=True)

# KPI row
cols = st.columns(6, gap="small")
for col, (label, value) in zip(cols, kpi_values):
    with col:
        st.markdown(
            f'<div class="kpi"><div class="kpi-value">{value}</div>'
            f'<div class="kpi-label">{label}</div></div>',
            unsafe_allow_html=True
        )

st.write("")

# Upper charts
left, right = st.columns([0.72, 1.75], gap="medium")

with left:
    st.markdown('<div class="section-title">CƠ CẤU CẢM XÚC</div>', unsafe_allow_html=True)
    if {"Cảm xúc", "Tỷ lệ"}.issubset(sentiment_df.columns):
        sentiment_df["Tỷ lệ"] = pd.to_numeric(sentiment_df["Tỷ lệ"], errors="coerce")
        color_map = {"Tích cực": COLORS["Tích cực"], "Tiêu cực": COLORS["Tiêu cực"], "Trung lập": COLORS["Trung lập"]}
        fig = go.Figure(go.Pie(
            labels=sentiment_df["Cảm xúc"],
            values=sentiment_df["Tỷ lệ"],
            hole=0.62,
            marker=dict(
                colors=[color_map.get(x, "#9AA4AE") for x in sentiment_df["Cảm xúc"]],
                line=dict(color="white", width=2),
            ),
            textinfo="percent",
            textposition="outside",
            textfont=dict(family=FONT, size=12),
            hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
        ))
        fig.add_annotation(
            text="<b>18.534</b><br><span style='font-size:12px'>Đánh giá</span>",
            x=0.5, y=0.5, showarrow=False,
            font=dict(family=FONT, size=18, color="#20252B"),
        )
        fig.update_layout(
            height=285, showlegend=True,
            legend=dict(orientation="h", y=-0.08, x=0.0, font=dict(family=FONT, size=12)),
            margin=dict(l=8, r=8, t=22, b=35),
            font=dict(family=FONT, size=12),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("CSV cảm xúc cần có hai cột: Cảm xúc, Tỷ lệ.")

with right:
    st.markdown('<div class="section-title">SO SÁNH HIỆU QUẢ 4 MÔ HÌNH PHÂN LOẠI CẢM XÚC</div>', unsafe_allow_html=True)
    required = ["Chỉ số", "Naïve Bayes", "SVM", "Random Forest", "BERT"]
    if set(required).issubset(model_df.columns):
        melted = model_df.melt(id_vars="Chỉ số", var_name="Mô hình", value_name="Giá trị")
        fig = px.bar(
            melted, x="Chỉ số", y="Giá trị", color="Mô hình", barmode="group",
            color_discrete_map=COLORS,
            text=melted["Giá trị"].map(lambda x: f"{x:.2f}"),
        )
        fig.update_traces(
            textposition="outside", cliponaxis=False,
            textfont=dict(family=FONT, size=12),
        )
        fig.update_layout(
            height=300,
            yaxis=dict(range=[0, 1.13], title="Giá trị chỉ số", tickformat=".1f"),
            xaxis_title="Chỉ số đánh giá",
            legend=dict(orientation="h", y=-0.25, x=0.0),
            bargap=0.18, bargroupgap=0.04,
        )
        style_plot(fig, 300)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("CSV mô hình cần các cột: Chỉ số, Naïve Bayes, SVM, Random Forest, BERT.")

# Full-width Top 10 chart, as in the final mockup.
st.markdown('<div class="section-title" style="text-align:center; font-size:18px;">TOP 10 CHỦ ĐỀ NỔI BẬT TỪ BERTopic</div>', unsafe_allow_html=True)
if {"Chủ đề", "Số lượt đánh giá"}.issubset(topics_df.columns) and not topics_df.empty:
    topics_df["Số lượt đánh giá"] = pd.to_numeric(topics_df["Số lượt đánh giá"], errors="coerce")
    top = topics_df.dropna(subset=["Số lượt đánh giá"]).nlargest(10, "Số lượt đánh giá").sort_values("Số lượt đánh giá")
    fig = px.bar(top, x="Số lượt đánh giá", y="Chủ đề", orientation="h", text="Số lượt đánh giá")
    fig.update_traces(
        marker_color=COLORS["Top 10"],
        texttemplate="%{x:,.0f}",
        textposition="outside",
        cliponaxis=False,
        textfont=dict(family=FONT, size=12),
    )
    fig.update_layout(
        height=470,
        xaxis_title="Số lượt đánh giá",
        yaxis_title="",
        xaxis=dict(range=[0, max(top["Số lượt đánh giá"].max() * 1.18, 1)]),
        margin=dict(l=15, r=45, t=12, b=48),
    )
    style_plot(fig, 470)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Chưa có dữ liệu Top 10. CSV cần hai cột: Chủ đề, Số lượt đánh giá.")

with st.expander("Xem bảng dữ liệu đang hiển thị"):
    st.subheader("So sánh 4 mô hình")
    st.dataframe(model_df, use_container_width=True, hide_index=True)
    st.subheader("Phân bố cảm xúc")
    st.dataframe(sentiment_df, use_container_width=True, hide_index=True)
    st.subheader("Top 10 chủ đề BERTopic")
    st.dataframe(topics_df, use_container_width=True, hide_index=True)

st.caption("Ghi chú: tên chủ đề tiếng Việt là diễn giải để trình bày. Nên đối chiếu với Name/Representation và các review đại diện của mô hình BERTopic trước khi chốt nhãn trong báo cáo.")
