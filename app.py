from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# CUSTOMER INSIGHTS DASHBOARD
# Dữ liệu nghiên cứu được đóng gói trong thư mục ./data
# ============================================================
st.set_page_config(
    page_title="Bảng điều hành thấu hiểu khách hàng",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

NAVY = "#19385E"
BLUE = "#315F89"
GREEN = "#5B9B72"
RED = "#D9534F"
YELLOW = "#E8B94F"
PALETTE = {"Tiêu cực": RED, "Trung lập": YELLOW, "Tích cực": GREEN}

INITIAL_TOTAL = 40324
PROCESSED_TOTAL = 18534
INITIAL_COUNTS = {"Tiêu cực": 9034, "Trung lập": 3305, "Tích cực": 27985}

@st.cache_data(show_spinner=False)
def load_csv(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except Exception as exc:
        st.warning(f"Không đọc được {filename}: {exc}")
        return pd.DataFrame()

@st.cache_data(show_spinner=False)
def load_excel_sheets(filename: str) -> dict:
    path = DATA_DIR / filename
    if not path.exists():
        return {}
    try:
        book = pd.ExcelFile(path)
        return {sheet: pd.read_excel(path, sheet_name=sheet) for sheet in book.sheet_names}
    except Exception as exc:
        st.warning(f"Không đọc được {filename}: {exc}")
        return {}

insights = load_csv("customer_insights.csv")
directions = load_csv("marketing_directions.csv")
topics = load_csv("topic_sentiment.csv")
top10 = load_csv("bertopic_top10_keywords.csv")
brand_topic = load_csv("brand_topic_sentiment.csv")
reviews = load_csv("representative_reviews.csv")
bert = load_excel_sheets("bert_evaluation.xlsx")


def fmt_int(value):
    try:
        return f"{int(value):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "—"


def fmt_pct(value, digits=1):
    try:
        return f"{float(value):.{digits}f}%".replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def topic_label(value):
    if pd.isna(value):
        return "Chưa xác định"
    value = str(value).strip()
    parts = value.split("_", 1)
    if len(parts) == 2 and parts[0].isdigit():
        return f"Topic {parts[0]} · {parts[1].replace('_', ' ')}"
    return value


def style_chart(fig, height=320, show_legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=18, t=18, b=12),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", size=11, color="#263445"),
        showlegend=show_legend,
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E5E9EF", zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig


def panel_heading(title, subtitle=None):
    st.markdown(f'<div class="panel-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)


def kpi_card(label, value, color, note=""):
    st.markdown(
        f'''<div class="kpi-card">
        <div class="kpi-head" style="background:{color}">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
        </div>''',
        unsafe_allow_html=True,
    )


# -------------------------- STYLE --------------------------
st.markdown("""
<style>
.block-container {max-width: 1600px; padding-top: 1rem; padding-bottom: 2rem; padding-left: 1.25rem; padding-right: 1.25rem;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer {visibility: hidden;}
.hero {background:#19385E;color:white;padding:17px 20px 14px;border-radius:3px;margin-bottom:12px;}
.hero h1 {font-size:25px;line-height:1.2;margin:0;font-weight:800;letter-spacing:.2px;}
.hero p {font-size:11px;margin:7px 0 0;color:#E3EAF2;letter-spacing:.3px;}
.kpi-card {border:1px solid #D9DFE7;background:white;min-height:96px;border-radius:2px;overflow:hidden;margin-bottom:8px;}
.kpi-head {color:white;font-weight:700;font-size:10px;padding:7px 9px;min-height:29px;text-transform:uppercase;}
.kpi-value {font-size:25px;font-weight:800;color:#1C3555;padding:7px 9px 0;line-height:1.15;}
.kpi-note {font-size:10px;color:#687585;padding:3px 9px 8px;min-height:22px;}
.panel-title {font-size:13px;font-weight:750;color:#27384B;padding:7px 2px;border-bottom:1px solid #D9DFE7;margin:3px 0 5px;}
.chart-panel {border:1px solid #D9DFE7;padding:6px 9px 3px;background:white;margin-bottom:10px;}
.section-title {font-size:16px;font-weight:800;color:#19385E;border-bottom:2px solid #D9DFE7;padding:12px 0 7px;margin:16px 0 8px;}
div[data-testid="stDataFrame"] {border:1px solid #E1E6EC;}
[data-testid="stMetric"] {background:#F7F9FC;padding:10px;border:1px solid #E1E6EC;border-radius:4px;}
</style>
""", unsafe_allow_html=True)

# -------------------------- HEADER --------------------------
st.markdown("""
<div class="hero">
  <h1>BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</h1>
  <p>PHÂN TÍCH ĐÁNH GIÁ NGÀNH MỸ PHẨM &nbsp;•&nbsp; CẢM XÚC &nbsp;•&nbsp; CHỦ ĐỀ &nbsp;•&nbsp; CUSTOMER INSIGHTS &nbsp;•&nbsp; HỖ TRỢ QUYẾT ĐỊNH</p>
</div>
""", unsafe_allow_html=True)

# Show a useful diagnostic instead of letting the app crash or silently show empty charts.
required_files = [
    "customer_insights.csv", "topic_sentiment.csv", "bertopic_top10_keywords.csv",
    "brand_topic_sentiment.csv", "bert_evaluation.xlsx"
]
missing_files = [name for name in required_files if not (DATA_DIR / name).exists()]
if missing_files:
    st.error(
        "Thiếu tệp dữ liệu trong thư mục data/: " + ", ".join(missing_files)
        + ". Hãy tải cả thư mục data lên GitHub cùng cấp với app.py."
    )

# -------------------------- FILTERS --------------------------
f1, f2, f3 = st.columns([1.1, 1.1, 2.2])
with f1:
    min_topic_n = st.selectbox("Ngưỡng đánh giá tối thiểu", [10, 20, 30, 50], index=0)
with f2:
    topic_limit = st.selectbox("Số chủ đề hiển thị", [5, 8, 10, 15], index=1)
with f3:
    st.caption("Dữ liệu sau xử lý: 18.534 đánh giá · BERTopic config 40 · Seed 2026")

# -------------------------- KPI --------------------------
pain_count = int((insights.get("Insight_Type", pd.Series(dtype=str)) == "Customer Pain Point").sum()) if not insights.empty else 0
strength_count = int((insights.get("Insight_Type", pd.Series(dtype=str)) == "Customer Strength").sum()) if not insights.empty else 0
k = st.columns(6, gap="small")
with k[0]: kpi_card("Tổng đánh giá ban đầu", fmt_int(INITIAL_TOTAL), NAVY, "Trước tiền xử lý")
with k[1]: kpi_card("Sau xử lý", fmt_int(PROCESSED_TOTAL), BLUE, "Dữ liệu đưa vào phân tích")
with k[2]: kpi_card("Tích cực", fmt_pct(INITIAL_COUNTS["Tích cực"] / INITIAL_TOTAL * 100), GREEN, f'{fmt_int(INITIAL_COUNTS["Tích cực"])} đánh giá')
with k[3]: kpi_card("Tiêu cực", fmt_pct(INITIAL_COUNTS["Tiêu cực"] / INITIAL_TOTAL * 100), RED, f'{fmt_int(INITIAL_COUNTS["Tiêu cực"])} đánh giá')
with k[4]: kpi_card("Điểm đau", str(pain_count), RED, "Insight được gắn nhãn")
with k[5]: kpi_card("Điểm mạnh", str(strength_count), GREEN, "Insight được gắn nhãn")

# -------------------------- CHART DATA --------------------------
sentiment_df = pd.DataFrame({"Cảm xúc": list(INITIAL_COUNTS.keys()), "Số đánh giá": list(INITIAL_COUNTS.values())})

# BERTopic top topics
if not top10.empty and {"Count", "Name"}.issubset(top10.columns):
    top = top10.sort_values("Count", ascending=False).head(topic_limit).copy()
    top["Chủ đề"] = top["Name"].map(topic_label)
else:
    top = pd.DataFrame()

# Topic-level insights and pain/strength rates
if not insights.empty and {"Total", "Negative_Rate", "Positive_Rate", "topic_name"}.issubset(insights.columns):
    eligible = insights[insights["Total"] >= min_topic_n].copy()
    pain = eligible.sort_values("Negative_Rate", ascending=False).head(5).copy()
    strength = eligible.sort_values("Positive_Rate", ascending=False).head(5).copy()
    pain["Chủ đề"] = pain["topic_name"].map(topic_label)
    strength["Chủ đề"] = strength["topic_name"].map(topic_label)
else:
    pain, strength = pd.DataFrame(), pd.DataFrame()

# Topic × sentiment
if not topics.empty and {"Total", "topic_name"}.issubset(topics.columns):
    topic_plot = topics.sort_values("Total", ascending=False).head(topic_limit).copy()
    topic_plot["Chủ đề"] = topic_plot["topic_name"].map(topic_label)
else:
    topic_plot = pd.DataFrame()

# Brand sentiment rates
brand_plot = pd.DataFrame()
if not brand_topic.empty and {"brand", "Total", "Negative", "Neutral", "Positive"}.issubset(brand_topic.columns):
    brand_plot = brand_topic.groupby("brand", as_index=False).agg(
        Total=("Total", "sum"), Negative=("Negative", "sum"),
        Neutral=("Neutral", "sum"), Positive=("Positive", "sum")
    )
    brand_plot = brand_plot[brand_plot["Total"] >= min_topic_n].copy()
    if not brand_plot.empty:
        brand_plot["Negative_Rate"] = brand_plot["Negative"] / brand_plot["Total"] * 100
        brand_plot = brand_plot.sort_values("Negative_Rate", ascending=False).head(5)

# -------------------------- MAIN DASHBOARD: 3 x 2 --------------------------
r1 = st.columns(3, gap="small")
with r1[0]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_heading("Cơ cấu cảm xúc khách hàng", "Phân bố nhãn trong tập dữ liệu ban đầu (N = 40.324)")
    fig = px.pie(sentiment_df, names="Cảm xúc", values="Số đánh giá", hole=0.56,
                 color="Cảm xúc", color_discrete_map=PALETTE)
    fig.update_traces(texttemplate="%{percent:.1%}", textposition="inside", marker=dict(line=dict(color="white", width=2)))
    fig.update_layout(height=315, margin=dict(l=4, r=4, t=4, b=28), legend=dict(orientation="h", y=-0.12, x=.5, xanchor="center"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with r1[1]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_heading(f"Top {topic_limit} chủ đề có nhiều đánh giá nhất", "Số lượng đánh giá được gán vào từng chủ đề")
    if not top.empty:
        plot = top.sort_values("Count", ascending=True)
        fig = px.bar(plot, x="Count", y="Chủ đề", orientation="h", text="Count", color_discrete_sequence=[BLUE])
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5, r=32, t=5, b=25), xaxis_title="Số đánh giá", yaxis_title="", showlegend=False)
        st.plotly_chart(style_chart(fig, 315, False), use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Chưa có dữ liệu BERTopic. Kiểm tra bertopic_top10_keywords.csv.")
    st.markdown('</div>', unsafe_allow_html=True)

with r1[2]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_heading("Chủ đề có tỷ lệ tiêu cực cao", f"Top 5 chủ đề · chỉ xét chủ đề có ít nhất {min_topic_n} đánh giá")
    if not pain.empty:
        pain_plot = pain.sort_values("Negative_Rate", ascending=True)
        fig = px.bar(pain_plot, x="Negative_Rate", y="Chủ đề", orientation="h", text="Negative_Rate", color_discrete_sequence=[RED])
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5, r=35, t=5, b=25), xaxis_title="Tỷ lệ tiêu cực (%)", yaxis_title="", showlegend=False)
        st.plotly_chart(style_chart(fig, 315, False), use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Không có chủ đề đạt ngưỡng lọc.")
    st.markdown('</div>', unsafe_allow_html=True)

r2 = st.columns(3, gap="small")
with r2[0]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_heading("Điểm mạnh nổi bật", f"Top 5 chủ đề có tỷ lệ tích cực cao · n ≥ {min_topic_n}")
    if not strength.empty:
        plot = strength.sort_values("Positive_Rate", ascending=True)
        fig = px.bar(plot, x="Positive_Rate", y="Chủ đề", orientation="h", text="Positive_Rate", color_discrete_sequence=[GREEN])
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5, r=35, t=5, b=25), xaxis_title="Tỷ lệ tích cực (%)", yaxis_title="", showlegend=False)
        st.plotly_chart(style_chart(fig, 315, False), use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Không có chủ đề đạt ngưỡng lọc.")
    st.markdown('</div>', unsafe_allow_html=True)

with r2[1]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_heading("Cơ cấu cảm xúc trong từng chủ đề", f"Top {topic_limit} chủ đề theo quy mô đánh giá")
    rate_cols = ["Tiêu cực_Rate", "Trung lập_Rate", "Tích cực_Rate"]
    if not topic_plot.empty and all(c in topic_plot.columns for c in rate_cols):
        melt = topic_plot.melt(id_vars=["Chủ đề"], value_vars=rate_cols, var_name="Cảm xúc", value_name="Tỷ lệ")
        melt["Cảm xúc"] = melt["Cảm xúc"].map({"Tiêu cực_Rate": "Tiêu cực", "Trung lập_Rate": "Trung lập", "Tích cực_Rate": "Tích cực"})
        fig = px.bar(melt, x="Tỷ lệ", y="Chủ đề", color="Cảm xúc", orientation="h", color_discrete_map=PALETTE)
        fig.update_layout(barmode="stack", height=315, margin=dict(l=5, r=8, t=5, b=25), xaxis_title="Tỷ lệ (%)", yaxis_title="", xaxis=dict(range=[0, 100]), legend=dict(orientation="h", y=-.22, x=.5, xanchor="center"))
        st.plotly_chart(style_chart(fig, 315, True), use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Chưa có bảng Topic × Sentiment.")
    st.markdown('</div>', unsafe_allow_html=True)

with r2[2]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_heading("Thương hiệu có tỷ lệ tiêu cực cao", f"Top 5 thương hiệu · tổng số đánh giá ≥ {min_topic_n}")
    if not brand_plot.empty:
        plot = brand_plot.sort_values("Negative_Rate", ascending=True)
        fig = px.bar(plot, x="Negative_Rate", y="brand", orientation="h", text="Negative_Rate", color_discrete_sequence=[RED])
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5, r=35, t=5, b=25), xaxis_title="Tỷ lệ tiêu cực (%)", yaxis_title="", showlegend=False)
        st.plotly_chart(style_chart(fig, 315, False), use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Chưa có dữ liệu thương hiệu hoặc chưa đạt ngưỡng mẫu.")
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------- BERT MODEL EVALUATION --------------------------
st.markdown('<div class="section-title">ĐÁNH GIÁ MÔ HÌNH PHÂN LOẠI CẢM XÚC BERT</div>', unsafe_allow_html=True)
report = bert.get("Classification_Report", pd.DataFrame())
cm = bert.get("Confusion_Matrix", pd.DataFrame())
ncm = bert.get("Normalized_CM", pd.DataFrame())
per_class = bert.get("Per_Class_Metrics", pd.DataFrame())

if not report.empty:
    first_col = report.columns[0]
    macro = report[report[first_col].astype(str).eq("macro avg")]
    weighted = report[report[first_col].astype(str).eq("weighted avg")]
    accuracy = report[report[first_col].astype(str).eq("accuracy")]
    accuracy_value = float(accuracy.iloc[0]["precision"]) * 100 if not accuracy.empty else None
    macro_f1 = float(macro.iloc[0]["f1-score"]) * 100 if not macro.empty else None
    weighted_f1 = float(weighted.iloc[0]["f1-score"]) * 100 if not weighted.empty else None
    test_n = int(weighted.iloc[0]["support"]) if not weighted.empty else None
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.metric("Accuracy", fmt_pct(accuracy_value))
    with m2: st.metric("Macro F1", fmt_pct(macro_f1))
    with m3: st.metric("Weighted F1", fmt_pct(weighted_f1))
    with m4: st.metric("Số mẫu kiểm tra", fmt_int(test_n))

b1, b2, b3 = st.columns([1, 1, 1.05], gap="small")
with b1:
    if not cm.empty and cm.shape[1] >= 4:
        fig = px.imshow(cm.iloc[:, 1:4].values, x=["Negative", "Neutral", "Positive"], y=cm.iloc[:, 0].astype(str),
                        text_auto=True, color_continuous_scale="Blues",
                        labels={"x": "Nhãn dự đoán", "y": "Nhãn thực tế", "color": "Số mẫu"})
        fig.update_layout(title="Confusion Matrix", height=350, margin=dict(l=5, r=5, t=45, b=5))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
with b2:
    if not ncm.empty and ncm.shape[1] >= 4:
        fig = px.imshow(ncm.iloc[:, 1:4].values, x=["Negative", "Neutral", "Positive"], y=ncm.iloc[:, 0].astype(str),
                        text_auto=".1f", color_continuous_scale="YlGnBu", zmin=0, zmax=100,
                        labels={"x": "Nhãn dự đoán", "y": "Nhãn thực tế", "color": "Tỷ lệ (%)"})
        fig.update_layout(title="Normalized Confusion Matrix (%)", height=350, margin=dict(l=5, r=5, t=45, b=5))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
with b3:
    if not per_class.empty:
        st.markdown("**Hiệu suất theo từng lớp**")
        view = per_class.copy()
        for col in ["Precision", "Recall", "F1-score"]:
            if col in view.columns:
                view[col] = view[col].apply(lambda x: fmt_pct(float(x) * 100))
        st.dataframe(view, hide_index=True, use_container_width=True, height=230)
        st.caption("Lớp trung lập có F1 thấp hơn hai lớp còn lại; cần lưu ý khi diễn giải kết quả.")

# -------------------------- CUSTOMER INSIGHTS --------------------------
st.markdown('<div class="section-title">CHI TIẾT CUSTOMER INSIGHTS</div>', unsafe_allow_html=True)
if not insights.empty:
    view = insights.copy()
    view["Chủ đề"] = view["topic_name"].map(topic_label)
    rename = {
        "Total": "Số đánh giá", "Negative_Rate": "Tiêu cực (%)", "Neutral_Rate": "Trung lập (%)",
        "Positive_Rate": "Tích cực (%)", "Insight_Type": "Phân loại insight", "Interpretation": "Diễn giải",
        "Key_Product": "Sản phẩm nổi bật", "Key_Category": "Danh mục nổi bật", "Key_Brand": "Thương hiệu nổi bật"
    }
    view = view.rename(columns=rename)
    desired = ["topic_id", "Chủ đề", "Số đánh giá", "Tiêu cực (%)", "Trung lập (%)", "Tích cực (%)",
               "Phân loại insight", "Sản phẩm nổi bật", "Danh mục nổi bật", "Thương hiệu nổi bật", "Diễn giải"]
    desired = [c for c in desired if c in view.columns]
    st.dataframe(view[desired].sort_values("Số đánh giá", ascending=False), hide_index=True, use_container_width=True, height=360)
else:
    st.info("Chưa tìm thấy customer_insights.csv trong thư mục data.")

if not directions.empty:
    with st.expander("Xem định hướng marketing theo chủ đề"):
        cols = [c for c in ["topic_id", "topic_name", "Total", "Insight_Type", "Marketing_Direction", "Decision_Status"] if c in directions.columns]
        st.dataframe(directions[cols], hide_index=True, use_container_width=True, height=300)

if not reviews.empty and "topic_id" in reviews.columns:
    with st.expander("Xem đánh giá đại diện theo chủ đề"):
        topic_options = sorted(reviews["topic_id"].dropna().unique().tolist())
        selected_topic = st.selectbox("Chọn Topic ID", topic_options)
        subset = reviews[reviews["topic_id"].eq(selected_topic)].head(8)
        for _, row in subset.iterrows():
            st.markdown(f"**{row.get('Sentiment', '')} · {row.get('brand', '')} · {row.get('item_reviewed', '')}**")
            st.write(row.get("text", ""))

st.caption("Nguồn: các tệp kết quả nghiên cứu đã cung cấp. Phân bố cảm xúc ban đầu lấy từ dữ liệu gốc (N=40.324); kết quả chủ đề và Customer Insights lấy từ BERTopic config 40, seed 2026. Tỷ lệ theo chủ đề/thương hiệu được tính trên số đánh giá tương ứng.")
