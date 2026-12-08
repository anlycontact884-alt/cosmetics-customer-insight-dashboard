
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# -------------------- CẤU HÌNH --------------------
st.set_page_config(
    page_title="Bảng điều hành thấu hiểu khách hàng",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

FONT = "Times New Roman"
NAVY = "#173B5E"
BLUE = "#2563EB"
YELLOW = "#F4C542"
RED = "#E53935"
GREEN = "#2E9D50"
GREY = "#65717D"

# Font Times New Roman cho toàn bộ giao diện và biểu đồ.
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Libre+Caslon+Text&display=swap');
html, body, [class*="css"], p, div, span, label, input, button {{
    font-family: "{FONT}", "Liberation Serif", serif !important;
}}
.block-container {{padding-top: 1rem; padding-bottom: 1.5rem; max-width: 1600px;}}
.dashboard-header {{
    background: {NAVY}; color: white; padding: 12px 18px;
    border-radius: 8px; font-size: 24px; font-weight: bold;
    margin-bottom: 12px;
}}
.metric-card {{
    border: 1px solid #D9DEE5; border-radius: 7px; padding: 9px 11px;
    min-height: 78px; background: white;
}}
.metric-value {{font-size: 23px; font-weight: bold; color: #20252B;}}
.metric-label {{font-size: 15px; color: #4F5963; margin-top: 5px;}}
.section-title {{font-size: 17px; font-weight: bold; color: #25364A; margin: 3px 0 7px;}}
div[data-testid="stPlotlyChart"] {{border: 1px solid #E1E5EA; border-radius: 7px; padding: 4px;}}
small, .small-note {{font-size: 13px !important; color: #606B75;}}
</style>
""", unsafe_allow_html=True)

def fmt_int(x):
    return f"{int(x):,}".replace(",", ".")

def read_csv_or_default(upload, path, default):
    if upload is not None:
        try:
            return pd.read_csv(upload)
        except Exception as e:
            st.sidebar.error(f"Không đọc được {upload.name}: {e}")
    p = Path(path)
    if p.exists():
        try:
            return pd.read_csv(p)
        except Exception:
            pass
    return default.copy()

def apply_plot_font(fig, height=None):
    fig.update_layout(
        font=dict(family=FONT, size=12, color="#20252B"),
        title_font=dict(family=FONT, size=15),
        legend=dict(font=dict(family=FONT, size=12)),
        margin=dict(l=12, r=18, t=42, b=38),
    )
    fig.update_xaxes(tickfont=dict(family=FONT, size=12), title_font=dict(family=FONT, size=12))
    fig.update_yaxes(tickfont=dict(family=FONT, size=12), title_font=dict(family=FONT, size=12))
    if height:
        fig.update_layout(height=height)
    return fig

# -------------------- SỐ LIỆU MẶC ĐỊNH --------------------
# KPI và số liệu dưới đây được nhập theo dashboard mẫu / bảng kết quả người dùng cung cấp.
kpi = {
    "total_raw": 40324,
    "total_clean": 18534,
    "positive": 69.4,
    "negative": 22.4,
    "neutral": 8.2,
    "topics": 39,
}

model_default = pd.DataFrame({
    "Chỉ số": ["Accuracy", "Precision", "Recall", "Macro-F1", "Weighted-F1"],
    "Naïve Bayes": [0.7392, 0.5657, 0.3989, 0.3900, 0.6590],
    "SVM": [0.8678, 0.7328, 0.6496, 0.6630, 0.8497],
    "Random Forest": [0.7978, 0.8742, 0.5000, 0.5116, 0.7527],
    "BERT": [0.8969, 0.7605, 0.7673, 0.7638, 0.8977],
})
insight_default = pd.DataFrame({
    "Nhóm nhận định": [
        "Điểm hạn chế của khách hàng",
        "Điểm mạnh của khách hàng",
        "Chủ đề hỗn hợp / Cần theo dõi",
    ],
    "Số lượng chủ đề": [1, 19, 19],
    "Tổng lượt đánh giá": [24, 5046, 7567],
})
# Chưa có bảng Top chủ đề FINAL kèm số lượt review trong dữ liệu hiện tại.
# Người dùng có thể tải CSV chính thức lên sidebar hoặc cập nhật data/top_topics.csv.
topics_default = pd.DataFrame(columns=["Chủ đề", "Số lượt đánh giá"])

with st.sidebar:
    st.header("Dữ liệu đầu vào")
    st.caption("Tải các bảng CSV kết quả FINAL để cập nhật biểu đồ.")
    model_upload = st.file_uploader("So sánh 4 mô hình (.csv)", type="csv")
    insight_upload = st.file_uploader("Customer Insights (.csv)", type="csv")
    topics_upload = st.file_uploader("Top chủ đề BERTopic (.csv)", type="csv")
    sentiment_upload = st.file_uploader("Phân bố cảm xúc (.csv, tùy chọn)", type="csv")
    st.divider()
    st.caption("Định dạng cột mẫu được mô tả trong README.md.")

model_df = read_csv_or_default(model_upload, "data/model_metrics.csv", model_default)
insight_df = read_csv_or_default(insight_upload, "data/customer_insights_summary.csv", insight_default)
topics_df = read_csv_or_default(topics_upload, "data/top_topics.csv", topics_default)

positive, negative, neutral = kpi["positive"], kpi["negative"], kpi["neutral"]
if sentiment_upload is not None:
    try:
        s = pd.read_csv(sentiment_upload)
        if {"Cảm xúc", "Tỷ lệ"}.issubset(s.columns):
            d = dict(zip(s["Cảm xúc"].astype(str), s["Tỷ lệ"].astype(float)))
            positive = d.get("Tích cực", positive)
            negative = d.get("Tiêu cực", negative)
            neutral = d.get("Trung lập", neutral)
    except Exception as e:
        st.sidebar.warning(f"Không đọc được bảng cảm xúc: {e}")

# -------------------- TIÊU ĐỀ + KPI --------------------
st.markdown('<div class="dashboard-header">BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</div>', unsafe_allow_html=True)

kcols = st.columns(6)
kpi_items = [
    ("Tổng đánh giá", fmt_int(kpi["total_raw"])),
    ("Sau xử lý", fmt_int(kpi["total_clean"])),
    ("Tích cực", f"{positive:.1f}%".replace(".", ",")),
    ("Tiêu cực", f"{negative:.1f}%".replace(".", ",")),
    ("Trung lập", f"{neutral:.1f}%".replace(".", ",")),
    ("Chủ đề", str(kpi["topics"])),
]
for c, (label, value) in zip(kcols, kpi_items):
    with c:
        st.markdown(
            f'<div class="metric-card"><div class="metric-value">{value}</div>'
            f'<div class="metric-label">{label}</div></div>',
            unsafe_allow_html=True
        )

st.write("")

# -------------------- HÀNG 1: SENTIMENT + MODEL COMPARISON --------------------
left, right = st.columns([0.78, 1.55], gap="medium")

with left:
    st.markdown('<div class="section-title">CƠ CẤU CẢM XÚC</div>', unsafe_allow_html=True)
    sentiment_labels = ["Tích cực", "Tiêu cực", "Trung lập"]
    sentiment_values = [positive, negative, neutral]
    fig = go.Figure(go.Pie(
        labels=sentiment_labels, values=sentiment_values, hole=0.62,
        marker=dict(colors=[GREEN, RED, YELLOW], line=dict(color="white", width=2)),
        textinfo="percent", textposition="outside",
        textfont=dict(family=FONT, size=12),
        hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{fmt_int(kpi['total_clean'])}</b><br><span style='font-size:13px'>Đánh giá</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(family=FONT, size=21, color="#20252B")
    )
    fig.update_layout(
        font=dict(family=FONT, size=12), height=350,
        showlegend=True, legend=dict(orientation="h", y=-0.08, x=0.02, font=dict(size=12)),
        margin=dict(l=12, r=12, t=30, b=38),
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown('<div class="section-title">SO SÁNH HIỆU QUẢ 4 MÔ HÌNH PHÂN LOẠI CẢM XÚC</div>', unsafe_allow_html=True)
    required = ["Chỉ số", "Naïve Bayes", "SVM", "Random Forest", "BERT"]
    if set(required).issubset(model_df.columns):
        melted = model_df.melt(id_vars="Chỉ số", var_name="Mô hình", value_name="Giá trị")
        fig = px.bar(
            melted, x="Chỉ số", y="Giá trị", color="Mô hình", barmode="group",
            color_discrete_map={
                "Naïve Bayes": BLUE, "SVM": YELLOW,
                "Random Forest": RED, "BERT": GREEN,
            },
            text=melted["Giá trị"].map(lambda v: f"{v:.4f}"),
        )
        fig.update_traces(textposition="outside", textfont=dict(family=FONT, size=12), cliponaxis=False)
        fig.update_layout(
            yaxis=dict(range=[0, 1.12], title="Giá trị chỉ số", tickformat=".1f"),
            xaxis_title="Chỉ số đánh giá", height=390,
            legend=dict(orientation="h", y=-0.22, x=0.02),
            bargap=0.18, bargroupgap=0.05,
        )
        apply_plot_font(fig, 390)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("CSV mô hình cần các cột: Chỉ số, Naïve Bayes, SVM, Random Forest, BERT.")

st.write("")

# -------------------- HÀNG 2: CUSTOMER INSIGHTS + TOP TOPICS --------------------
left2, right2 = st.columns([1.05, 1.0], gap="medium")

with left2:
    st.markdown('<div class="section-title">TỔNG QUAN PHÂN TÍCH NHẬN ĐỊNH KHÁCH HÀNG</div>', unsafe_allow_html=True)
    req = ["Nhóm nhận định", "Số lượng chủ đề", "Tổng lượt đánh giá"]
    if set(req).issubset(insight_df.columns) and not insight_df.empty:
        cats = insight_df["Nhóm nhận định"].tolist()
        color_map = {
            "Điểm hạn chế của khách hàng": RED,
            "Điểm mạnh của khách hàng": GREEN,
            "Chủ đề hỗn hợp / Cần theo dõi": YELLOW,
        }
        colors = [color_map.get(c, BLUE) for c in cats]
        fig = go.Figure()
        # Hai nhóm cột ngang riêng biệt, cùng thứ tự nhãn và cùng màu.
        fig.add_trace(go.Bar(
            x=insight_df["Số lượng chủ đề"], y=cats, orientation="h",
            marker_color=colors, text=insight_df["Số lượng chủ đề"],
            textposition="outside", name="Số lượng chủ đề",
            xaxis="x", yaxis="y", textfont=dict(family=FONT, size=12),
        ))
        fig.add_trace(go.Bar(
            x=insight_df["Tổng lượt đánh giá"], y=cats, orientation="h",
            marker_color=colors, text=[fmt_int(v) for v in insight_df["Tổng lượt đánh giá"]],
            textposition="outside", name="Tổng lượt đánh giá",
            xaxis="x2", yaxis="y2", textfont=dict(family=FONT, size=12),
        ))
        fig.update_layout(
            height=355, showlegend=False,
            grid=dict(rows=1, columns=2, pattern="independent"),
            xaxis=dict(domain=[0, 0.43], title="Số lượng chủ đề", range=[0, max(22, int(insight_df["Số lượng chủ đề"].max()*1.25))]),
            xaxis2=dict(domain=[0.57, 1], title="Số lượt đánh giá", range=[0, int(insight_df["Tổng lượt đánh giá"].max()*1.3)]),
            yaxis=dict(autorange="reversed", tickfont=dict(family=FONT, size=12)),
            yaxis2=dict(autorange="reversed", tickfont=dict(family=FONT, size=12), matches="y"),
            margin=dict(l=10, r=30, t=18, b=55),
            font=dict(family=FONT, size=12),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Bảng Customer Insights chưa đúng định dạng.")

with right2:
    st.markdown('<div class="section-title">TOP CHỦ ĐỀ BERTopic</div>', unsafe_allow_html=True)
    if {"Chủ đề", "Số lượt đánh giá"}.issubset(topics_df.columns) and not topics_df.empty:
        topics_df["Số lượt đánh giá"] = pd.to_numeric(topics_df["Số lượt đánh giá"], errors="coerce")
        top = topics_df.dropna(subset=["Số lượt đánh giá"]).nlargest(10, "Số lượt đánh giá").sort_values("Số lượt đánh giá")
        fig = px.bar(top, x="Số lượt đánh giá", y="Chủ đề", orientation="h", text="Số lượt đánh giá")
        fig.update_traces(marker_color="#315F85", texttemplate="%{x:,.0f}", textposition="outside",
                          textfont=dict(family=FONT, size=12), cliponaxis=False)
        fig.update_layout(
            height=355, xaxis_title="Số lượt đánh giá", yaxis_title="",
            margin=dict(l=12, r=35, t=18, b=45),
        )
        apply_plot_font(fig, 355)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Chưa có bảng Top chủ đề kèm số lượt đánh giá FINAL. Hãy tải CSV ở thanh bên hoặc cập nhật data/top_topics.csv.")
        st.markdown(
            "**Định dạng CSV cần có:** `Chủ đề`, `Số lượt đánh giá`.",
        )

with st.expander("Xem bảng dữ liệu đang hiển thị"):
    st.subheader("So sánh 4 mô hình")
    st.dataframe(model_df, use_container_width=True, hide_index=True)
    st.subheader("Tổng hợp Customer Insights")
    st.dataframe(insight_df, use_container_width=True, hide_index=True)
    st.subheader("Top chủ đề")
    st.dataframe(topics_df, use_container_width=True, hide_index=True)

st.caption("Dashboard sử dụng số liệu theo bảng kết quả đã cung cấp. Trước khi nộp báo cáo, hãy đối chiếu KPI và biểu đồ với các tệp kết quả FINAL.")
