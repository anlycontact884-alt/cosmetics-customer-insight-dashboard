from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG
# Case: phân tích đánh giá khách hàng ngành mỹ phẩm
# BERTopic: config 40 | random seed 2026
# ============================================================

st.set_page_config(
    page_title="Bảng điều hành thấu hiểu khách hàng",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

# ------------------------- MÀU SẮC -------------------------
NAVY = "#19385E"
BLUE = "#315F89"
GREEN = "#5B9B72"
RED = "#D9534F"
YELLOW = "#E8B94F"
PALETTE = {
    "Tiêu cực": RED,
    "Trung lập": YELLOW,
    "Tích cực": GREEN,
}
SENTIMENT_ORDER = ["Tiêu cực", "Trung lập", "Tích cực"]

# ------------------------- THÔNG SỐ NGHIÊN CỨU -------------------------
INITIAL_TOTAL = 40_324
PROCESSED_TOTAL = 18_534
INITIAL_COUNTS = {
    "Tiêu cực": 9_034,
    "Trung lập": 3_305,
    "Tích cực": 27_985,
}
TOPIC_ASSIGNED = 12_637
OUTLIER_COUNT = 5_897
TOPIC_COUNT = 39
RANDOM_SEED = 2026
BERT_CONFIG = 40


# ============================================================
# 1. HÀM ĐỌC DỮ LIỆU VÀ CHUẨN HÓA
# ============================================================

@st.cache_data(show_spinner=False)
def load_csv(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="utf-8")
    except Exception as exc:
        st.error(f"Không thể đọc {filename}: {exc}")
        return pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_excel_sheets(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return {}
    try:
        book = pd.ExcelFile(path)
        return {
            sheet: pd.read_excel(path, sheet_name=sheet)
            for sheet in book.sheet_names
        }
    except Exception as exc:
        st.error(f"Không thể đọc {filename}: {exc}")
        return {}


def fmt_int(value):
    try:
        if pd.isna(value):
            return "—"
        return f"{int(round(float(value))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "—"


def fmt_pct(value, digits=1):
    try:
        if pd.isna(value):
            return "—"
        return f"{float(value):.{digits}f}%".replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def numeric(series):
    return pd.to_numeric(series, errors="coerce")


def topic_label(value):
    """Giữ topic ID và chuyển dấu gạch dưới thành nhãn dễ đọc."""
    if pd.isna(value):
        return "Chưa xác định"
    value = str(value).strip()
    parts = value.split("_", 1)
    if len(parts) == 2 and parts[0].isdigit():
        return f"Topic {parts[0]} · {parts[1].replace('_', ' ')}"
    return value.replace("_", " ")


def show_empty(message):
    st.info(message)


def style_fig(fig, height=330, legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=22, t=22, b=38),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", size=11, color="#263445"),
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5,
        ),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E8ECF1", zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig


def panel_title(title, subtitle=None):
    st.markdown(f"**{title}**")
    if subtitle:
        st.caption(subtitle)


def make_bar(data, x, y, color, x_title, height=330, percent=False):
    if data.empty:
        return None
    plot = data.sort_values(x, ascending=True).copy()
    fig = px.bar(
        plot,
        x=x,
        y=y,
        orientation="h",
        text=x,
        color_discrete_sequence=[color],
    )
    if percent:
        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
        )
    else:
        fig.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
            cliponaxis=False,
        )
    fig.update_layout(
        xaxis_title=x_title,
        yaxis_title="",
        height=height,
        showlegend=False,
        margin=dict(l=8, r=35, t=12, b=40),
    )
    return style_fig(fig, height, False)


# ============================================================
# 2. TẢI CÁC KẾT QUẢ NGHIÊN CỨU
# ============================================================

insights = load_csv("customer_insights.csv")
topics = load_csv("topic_sentiment.csv")
top10 = load_csv("bertopic_top10_keywords.csv")
brand_topic = load_csv("brand_topic_sentiment.csv")
directions = load_csv("marketing_directions.csv")
reviews = load_csv("representative_reviews.csv")
products = load_csv("topic_product.csv")
categories = load_csv("topic_category.csv")
bert_sheets = load_excel_sheets("bert_evaluation.xlsx")

required_files = [
    "customer_insights.csv",
    "topic_sentiment.csv",
    "bertopic_top10_keywords.csv",
    "brand_topic_sentiment.csv",
    "bert_evaluation.xlsx",
]
missing_files = [f for f in required_files if not (DATA_DIR / f).exists()]


# ============================================================
# 3. CSS / GIAO DIỆN
# ============================================================

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1650px;
        padding-top: 1.0rem;
        padding-bottom: 2rem;
        padding-left: 1.4rem;
        padding-right: 1.4rem;
    }
    header[data-testid="stHeader"] {background: transparent;}
    #MainMenu, footer {visibility: hidden;}
    .hero {
        background: #19385E;
        color: white;
        padding: 18px 22px 15px;
        border-radius: 4px;
        margin-bottom: 14px;
    }
    .hero h1 {
        font-size: 25px;
        line-height: 1.25;
        margin: 0;
        font-weight: 800;
        letter-spacing: .2px;
    }
    .hero p {
        font-size: 11px;
        margin: 8px 0 0;
        color: #E3EAF2;
        letter-spacing: .25px;
    }
    .kpi-card {
        border: 1px solid #D9DFE7;
        background: white;
        min-height: 98px;
        border-radius: 3px;
        overflow: hidden;
        margin-bottom: 8px;
    }
    .kpi-head {
        color: white;
        font-weight: 700;
        font-size: 10px;
        padding: 8px 9px;
        min-height: 30px;
        text-transform: uppercase;
    }
    .kpi-value {
        font-size: 25px;
        font-weight: 800;
        color: #1C3555;
        padding: 8px 9px 0;
        line-height: 1.15;
    }
    .kpi-note {
        font-size: 10px;
        color: #687585;
        padding: 4px 9px 8px;
        min-height: 22px;
    }
    .section-title {
        font-size: 17px;
        font-weight: 800;
        color: #19385E;
        border-bottom: 2px solid #D9DFE7;
        padding: 13px 0 7px;
        margin: 18px 0 10px;
    }
    .panel {
        border: 1px solid #D9DFE7;
        padding: 8px 10px 5px;
        background: white;
        border-radius: 3px;
        margin-bottom: 12px;
        min-height: 420px;
    }
    .small-note {
        color: #64748b;
        font-size: 11px;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #E1E6EC;
    }
    [data-testid="stMetric"] {
        background: #F7F9FC;
        padding: 10px;
        border: 1px solid #E1E6EC;
        border-radius: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 4. HEADER VÀ CẢNH BÁO DỮ LIỆU
# ============================================================

st.markdown(
    """
    <div class="hero">
      <h1>BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</h1>
      <p>PHÂN TÍCH ĐÁNH GIÁ NGÀNH MỸ PHẨM
      &nbsp;•&nbsp; CẢM XÚC
      &nbsp;•&nbsp; CHỦ ĐỀ
      &nbsp;•&nbsp; CUSTOMER INSIGHTS
      &nbsp;•&nbsp; HỖ TRỢ QUYẾT ĐỊNH</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if missing_files:
    st.error(
        "Thiếu dữ liệu trong thư mục data/: "
        + ", ".join(missing_files)
        + ". Hãy tải nguyên thư mục data đi kèm source code lên GitHub."
    )
    st.stop()


# ============================================================
# 5. BỘ LỌC
# ============================================================

f1, f2, f3 = st.columns([1.0, 1.0, 2.2])
with f1:
    min_topic_n = st.selectbox(
        "Ngưỡng đánh giá tối thiểu",
        [10, 20, 30, 50, 100],
        index=2,
        help="Dùng để tránh xếp hạng chủ đề/thương hiệu chỉ dựa trên vài đánh giá.",
    )
with f2:
    topic_limit = st.selectbox(
        "Số chủ đề hiển thị",
        [5, 8, 10, 15, 20],
        index=1,
    )
with f3:
    st.markdown(
        f"<div class='small-note'>"
        f"Dữ liệu sau tiền xử lý: {fmt_int(PROCESSED_TOTAL)} đánh giá"
        f" &nbsp;·&nbsp; BERTopic config {BERT_CONFIG}"
        f" &nbsp;·&nbsp; Random seed {RANDOM_SEED}"
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 6. KPI TỔNG QUAN
# ============================================================

pain_count = 0
strength_count = 0
mixed_count = 0
if not insights.empty and "Insight_Type" in insights.columns:
    types = insights["Insight_Type"].astype(str)
    pain_count = int((types == "Customer Pain Point").sum())
    strength_count = int((types == "Customer Strength").sum())
    mixed_count = int((types == "Mixed / Monitor").sum())

kpi_cols = st.columns(6, gap="small")
kpi_items = [
    ("Tổng đánh giá ban đầu", fmt_int(INITIAL_TOTAL), NAVY, "Tập dữ liệu trước tiền xử lý"),
    ("Sau tiền xử lý", fmt_int(PROCESSED_TOTAL), BLUE, "Dữ liệu đầu vào mô hình"),
    ("Tích cực", fmt_pct(INITIAL_COUNTS["Tích cực"] / INITIAL_TOTAL * 100), GREEN, f'{fmt_int(INITIAL_COUNTS["Tích cực"])} đánh giá'),
    ("Tiêu cực", fmt_pct(INITIAL_COUNTS["Tiêu cực"] / INITIAL_TOTAL * 100), RED, f'{fmt_int(INITIAL_COUNTS["Tiêu cực"])} đánh giá'),
    ("Điểm đau", str(pain_count), RED, "Chủ đề gắn nhãn Customer Pain Point"),
    ("Điểm mạnh", str(strength_count), GREEN, "Chủ đề gắn nhãn Customer Strength"),
]
for col, item in zip(kpi_cols, kpi_items):
    with col:
        label, value, color, note = item
        st.markdown(
            f"""
            <div class="kpi-card">
              <div class="kpi-head" style="background:{color}">{label}</div>
              <div class="kpi-value">{value}</div>
              <div class="kpi-note">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Chỉ số về phân cụm chủ đề và outlier được trình bày riêng để không nhầm
# 18.534 mẫu sau tiền xử lý với 12.637 mẫu có chủ đề ý nghĩa.
m1, m2, m3, m4 = st.columns(4)
m1.metric("Đánh giá được gán chủ đề", fmt_int(TOPIC_ASSIGNED))
m2.metric("Outlier BERTopic (-1)", fmt_int(OUTLIER_COUNT))
m3.metric("Tỷ lệ outlier", fmt_pct(OUTLIER_COUNT / PROCESSED_TOTAL * 100, 2))
m4.metric("Số chủ đề có ý nghĩa", fmt_int(TOPIC_COUNT))

st.caption(
    "Lưu ý: BERTopic phân cụm được 18.534 đánh giá; trong đó 12.637 đánh giá "
    "thuộc 39 chủ đề có ý nghĩa và 5.897 đánh giá được gán nhãn outlier (-1). "
    "Các phân tích Topic × Sentiment và Customer Insights dưới đây sử dụng "
    "12.637 đánh giá thuộc các chủ đề có ý nghĩa."
)


# ============================================================
# 7. CHUẨN HÓA BẢNG PHÂN TÍCH CHO BIỂU ĐỒ
# ============================================================

# Top 10 BERTopic
top = pd.DataFrame()
if not top10.empty and {"Count", "Name"}.issubset(top10.columns):
    top = top10.copy()
    top["Count"] = numeric(top["Count"])
    top = top.dropna(subset=["Count"])
    top["Chủ đề"] = top["Name"].map(topic_label)
    top = top.sort_values("Count", ascending=False).head(topic_limit)

# Topic sentiment summary
topic_plot = pd.DataFrame()
if not topics.empty and {"Total", "topic_name"}.issubset(topics.columns):
    topic_plot = topics.copy()
    topic_plot["Total"] = numeric(topic_plot["Total"])
    topic_plot = topic_plot.dropna(subset=["Total"])
    topic_plot["Chủ đề"] = topic_plot["topic_name"].map(topic_label)
    topic_plot = topic_plot.sort_values("Total", ascending=False).head(topic_limit)

# Customer Insights topic-level pain/strength
pain = pd.DataFrame()
strength = pd.DataFrame()
if not insights.empty and {
    "Total", "Negative_Rate", "Positive_Rate", "topic_name"
}.issubset(insights.columns):
    eligible = insights.copy()
    for c in ["Total", "Negative_Rate", "Positive_Rate"]:
        eligible[c] = numeric(eligible[c])
    eligible = eligible[eligible["Total"] >= min_topic_n].copy()
    eligible["Chủ đề"] = eligible["topic_name"].map(topic_label)
    pain = eligible.sort_values("Negative_Rate", ascending=False).head(5)
    strength = eligible.sort_values("Positive_Rate", ascending=False).head(5)

# Brand-level sentiment, cộng số lượng theo thương hiệu qua các topic
brand_plot = pd.DataFrame()
brand_required = {"brand", "Total", "Negative", "Neutral", "Positive"}
if not brand_topic.empty and brand_required.issubset(brand_topic.columns):
    bt = brand_topic.copy()
    for c in ["Total", "Negative", "Neutral", "Positive"]:
        bt[c] = numeric(bt[c]).fillna(0)
    brand_plot = (
        bt.groupby("brand", as_index=False)
        .agg(
            Total=("Total", "sum"),
            Negative=("Negative", "sum"),
            Neutral=("Neutral", "sum"),
            Positive=("Positive", "sum"),
        )
    )
    brand_plot = brand_plot[brand_plot["Total"] >= min_topic_n].copy()
    if not brand_plot.empty:
        brand_plot["Negative_Rate"] = brand_plot["Negative"] / brand_plot["Total"] * 100
        brand_plot["Positive_Rate"] = brand_plot["Positive"] / brand_plot["Total"] * 100
        brand_plot = brand_plot.sort_values("Negative_Rate", ascending=False).head(5)


# ============================================================
# 8. DASHBOARD TỔNG QUAN: 3 CỘT × 2 HÀNG
# ============================================================

st.markdown('<div class="section-title">TỔNG QUAN CẢM XÚC VÀ CHỦ ĐỀ</div>', unsafe_allow_html=True)

row1 = st.columns(3, gap="medium")

# 8.1 Donut sentiment
with row1[0]:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title(
        "Cơ cấu cảm xúc khách hàng",
        "Phân bố nhãn cảm xúc trong tập dữ liệu ban đầu (N = 40.324)",
    )
    sentiment_df = pd.DataFrame({
        "Cảm xúc": SENTIMENT_ORDER,
        "Số đánh giá": [INITIAL_COUNTS[x] for x in SENTIMENT_ORDER],
    })
    fig = px.pie(
        sentiment_df,
        names="Cảm xúc",
        values="Số đánh giá",
        hole=0.58,
        color="Cảm xúc",
        color_discrete_map=PALETTE,
    )
    fig.update_traces(
        texttemplate="%{percent:.1%}",
        textposition="inside",
        marker=dict(line=dict(color="white", width=2)),
        hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>",
    )
    fig.update_layout(
        height=330,
        margin=dict(l=5, r=5, t=8, b=35),
        legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

# 8.2 Top topics
with row1[1]:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title(
        f"Top {topic_limit} chủ đề có nhiều đánh giá nhất",
        "Số lượng đánh giá được BERTopic gán vào từng chủ đề",
    )
    if not top.empty:
        fig = make_bar(top, "Count", "Chủ đề", BLUE, "Số đánh giá", 330)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        show_empty("Không tìm thấy dữ liệu chủ đề trong bertopic_top10_keywords.csv.")
    st.markdown('</div>', unsafe_allow_html=True)

# 8.3 Pain points
with row1[2]:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title(
        "Chủ đề có tỷ lệ tiêu cực cao",
        f"Top 5 chủ đề có ít nhất {min_topic_n} đánh giá",
    )
    if not pain.empty:
        fig = make_bar(
            pain, "Negative_Rate", "Chủ đề", RED,
            "Tỷ lệ tiêu cực (%)", 330, percent=True
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        show_empty("Không có chủ đề đạt ngưỡng đánh giá tối thiểu.")
    st.markdown('</div>', unsafe_allow_html=True)

row2 = st.columns(3, gap="medium")

# 8.4 Strength topics
with row2[0]:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title(
        "Điểm mạnh nổi bật",
        f"Top 5 chủ đề có tỷ lệ tích cực cao · n ≥ {min_topic_n}",
    )
    if not strength.empty:
        fig = make_bar(
            strength, "Positive_Rate", "Chủ đề", GREEN,
            "Tỷ lệ tích cực (%)", 330, percent=True
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        show_empty("Không có chủ đề đạt ngưỡng đánh giá tối thiểu.")
    st.markdown('</div>', unsafe_allow_html=True)

# 8.5 Topic x sentiment
with row2[1]:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title(
        "Cơ cấu cảm xúc trong từng chủ đề",
        f"Top {topic_limit} chủ đề theo quy mô đánh giá",
    )
    rate_cols = ["Tiêu cực_Rate", "Trung lập_Rate", "Tích cực_Rate"]
    if not topic_plot.empty and all(c in topic_plot.columns for c in rate_cols):
        melt = topic_plot.melt(
            id_vars=["Chủ đề"],
            value_vars=rate_cols,
            var_name="Cảm xúc",
            value_name="Tỷ lệ",
        )
        melt["Cảm xúc"] = melt["Cảm xúc"].map({
            "Tiêu cực_Rate": "Tiêu cực",
            "Trung lập_Rate": "Trung lập",
            "Tích cực_Rate": "Tích cực",
        })
        melt["Tỷ lệ"] = numeric(melt["Tỷ lệ"])
        fig = px.bar(
            melt,
            x="Tỷ lệ",
            y="Chủ đề",
            color="Cảm xúc",
            orientation="h",
            color_discrete_map=PALETTE,
            category_orders={"Cảm xúc": SENTIMENT_ORDER},
        )
        fig.update_layout(
            barmode="stack",
            height=330,
            margin=dict(l=8, r=8, t=10, b=45),
            xaxis_title="Tỷ lệ (%)",
            yaxis_title="",
            xaxis=dict(range=[0, 100]),
            legend=dict(orientation="h", y=-0.22, x=0.5, xanchor="center"),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        show_empty("Không tìm thấy các cột tỷ lệ cảm xúc trong topic_sentiment.csv.")
    st.markdown('</div>', unsafe_allow_html=True)

# 8.6 Brand pain
with row2[2]:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title(
        "Thương hiệu có tỷ lệ tiêu cực cao",
        f"Top 5 thương hiệu · tổng số đánh giá ≥ {min_topic_n}",
    )
    if not brand_plot.empty:
        brand_plot = brand_plot.copy()
        brand_plot["Thương hiệu"] = brand_plot["brand"].astype(str)
        fig = make_bar(
            brand_plot, "Negative_Rate", "Thương hiệu", RED,
            "Tỷ lệ tiêu cực (%)", 330, percent=True
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        show_empty("Không có thương hiệu đạt ngưỡng đánh giá tối thiểu.")
    st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# 9. PHÂN TÍCH CHI TIẾT CHỦ ĐỀ / SẢN PHẨM / THƯƠNG HIỆU
# ============================================================

st.markdown('<div class="section-title">PHÂN TÍCH TÍCH HỢP CHỦ ĐỀ – SẢN PHẨM – THƯƠNG HIỆU</div>', unsafe_allow_html=True)

tab_topic, tab_product, tab_brand = st.tabs([
    "Chủ đề và cảm xúc",
    "Sản phẩm và danh mục",
    "Thương hiệu",
])

with tab_topic:
    if not topics.empty:
        topic_view = topics.copy()
        topic_view["Chủ đề"] = topic_view["topic_name"].map(topic_label)
        cols = [
            c for c in [
                "topic_id", "Chủ đề", "Total",
                "Tiêu cực", "Trung lập", "Tích cực",
                "Tiêu cực_Rate", "Trung lập_Rate", "Tích cực_Rate",
            ] if c in topic_view.columns
        ]
        st.dataframe(
            topic_view[cols].sort_values("Total", ascending=False),
            hide_index=True,
            use_container_width=True,
            height=420,
        )
    else:
        show_empty("Chưa có dữ liệu Topic × Sentiment.")

with tab_product:
    p1, p2 = st.columns(2)
    with p1:
        panel_title("Sản phẩm được nhắc đến nhiều theo chủ đề")
        if not products.empty and {"topic_name", "name", "Review_Count"}.issubset(products.columns):
            topic_options = sorted(products["topic_name"].dropna().unique().tolist())
            selected_product_topic = st.selectbox(
                "Chọn chủ đề để xem sản phẩm",
                topic_options,
                format_func=topic_label,
                key="product_topic",
            )
            pview = products[products["topic_name"].eq(selected_product_topic)].copy()
            pview["Review_Count"] = numeric(pview["Review_Count"])
            pview = pview.sort_values("Review_Count", ascending=False).head(10)
            fig = px.bar(
                pview.sort_values("Review_Count"),
                x="Review_Count",
                y="name",
                orientation="h",
                text="Review_Count",
                color_discrete_sequence=[BLUE],
            )
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(
                height=420,
                xaxis_title="Số lượt đánh giá",
                yaxis_title="",
                showlegend=False,
                margin=dict(l=5, r=30, t=10, b=35),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            show_empty("Không có bảng Topic_Product trong bộ kết quả.")

    with p2:
        panel_title("Danh mục sản phẩm nổi bật theo chủ đề")
        if not categories.empty and {"topic_name", "category", "Review_Count"}.issubset(categories.columns):
            topic_options_cat = sorted(categories["topic_name"].dropna().unique().tolist())
            selected_cat_topic = st.selectbox(
                "Chọn chủ đề để xem danh mục",
                topic_options_cat,
                format_func=topic_label,
                key="category_topic",
            )
            cview = categories[categories["topic_name"].eq(selected_cat_topic)].copy()
            cview["Review_Count"] = numeric(cview["Review_Count"])
            cview = cview.sort_values("Review_Count", ascending=False).head(10)
            fig = px.bar(
                cview.sort_values("Review_Count"),
                x="Review_Count",
                y="category",
                orientation="h",
                text="Review_Count",
                color_discrete_sequence=[GREEN],
            )
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(
                height=420,
                xaxis_title="Số lượt đánh giá",
                yaxis_title="",
                showlegend=False,
                margin=dict(l=5, r=30, t=10, b=35),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            show_empty("Không có bảng Topic_Category trong bộ kết quả.")

with tab_brand:
    if not brand_topic.empty:
        brand_options = sorted(brand_topic["brand"].dropna().astype(str).unique().tolist())
        selected_brand = st.selectbox("Chọn thương hiệu", brand_options)
        bv = brand_topic[brand_topic["brand"].astype(str).eq(selected_brand)].copy()
        for c in ["Negative", "Neutral", "Positive", "Total"]:
            bv[c] = numeric(bv[c]).fillna(0)
        bv["Chủ đề"] = bv["topic_name"].map(topic_label)
        bv = bv.sort_values("Total", ascending=False)
        st.markdown(f"**Phân bố cảm xúc của {selected_brand} theo chủ đề**")
        if not bv.empty:
            melt = bv.melt(
                id_vars=["Chủ đề"],
                value_vars=["Negative", "Neutral", "Positive"],
                var_name="Sentiment",
                value_name="Reviews",
            )
            sentiment_en_map = {
                "Negative": "Tiêu cực",
                "Neutral": "Trung lập",
                "Positive": "Tích cực",
            }
            melt["Cảm xúc"] = melt["Sentiment"].map(sentiment_en_map)
            fig = px.bar(
                melt,
                x="Reviews",
                y="Chủ đề",
                color="Cảm xúc",
                orientation="h",
                color_discrete_map=PALETTE,
            )
            fig.update_layout(
                barmode="stack",
                height=420,
                xaxis_title="Số đánh giá",
                yaxis_title="",
                legend_title="Cảm xúc",
            )
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(
                bv[["Chủ đề", "Negative", "Neutral", "Positive", "Total"]],
                hide_index=True,
                use_container_width=True,
            )
    else:
        show_empty("Không có dữ liệu thương hiệu.")


# ============================================================
# 10. ĐÁNH GIÁ MÔ HÌNH PHÂN LOẠI CẢM XÚC BERT
# ============================================================

st.markdown('<div class="section-title">ĐÁNH GIÁ MÔ HÌNH PHÂN LOẠI CẢM XÚC BERT</div>', unsafe_allow_html=True)

report = bert_sheets.get("Classification_Report", pd.DataFrame())
cm = bert_sheets.get("Confusion_Matrix", pd.DataFrame())
ncm = bert_sheets.get("Normalized_CM", pd.DataFrame())
per_class = bert_sheets.get("Per_Class_Metrics", pd.DataFrame())
misclassified = bert_sheets.get("Misclassified", pd.DataFrame())

if not report.empty:
    first_col = report.columns[0]
    report[first_col] = report[first_col].astype(str)
    macro = report[report[first_col].eq("macro avg")]
    weighted = report[report[first_col].eq("weighted avg")]
    accuracy_row = report[report[first_col].eq("accuracy")]

    accuracy_value = (
        float(accuracy_row.iloc[0]["precision"]) * 100
        if not accuracy_row.empty else None
    )
    macro_f1 = (
        float(macro.iloc[0]["f1-score"]) * 100
        if not macro.empty else None
    )
    weighted_f1 = (
        float(weighted.iloc[0]["f1-score"]) * 100
        if not weighted.empty else None
    )
    test_n = (
        int(weighted.iloc[0]["support"])
        if not weighted.empty else None
    )

    bmet1, bmet2, bmet3, bmet4 = st.columns(4)
    bmet1.metric("Accuracy", fmt_pct(accuracy_value))
    bmet2.metric("Macro F1-score", fmt_pct(macro_f1))
    bmet3.metric("Weighted F1-score", fmt_pct(weighted_f1))
    bmet4.metric("Số mẫu kiểm tra", fmt_int(test_n))

    st.caption(
        "Các chỉ số được đọc trực tiếp từ Classification_Report trong "
        "BERT_Detailed_Evaluation.xlsx. Macro F1 được trình bày riêng "
        "để phản ánh hiệu suất giữa các lớp cảm xúc."
    )
else:
    st.warning("Không tìm thấy sheet Classification_Report trong bert_evaluation.xlsx.")

bert_cols = st.columns([1, 1, 1.05], gap="medium")

with bert_cols[0]:
    panel_title("Confusion Matrix", "Số lượng dự đoán theo nhãn thực tế và nhãn dự đoán")
    if not cm.empty and cm.shape[1] >= 4:
        matrix_values = cm.iloc[:, 1:4].apply(pd.to_numeric, errors="coerce").values
        labels_y = cm.iloc[:, 0].astype(str).tolist()
        labels_x = ["Negative", "Neutral", "Positive"]
        fig = px.imshow(
            matrix_values,
            x=labels_x,
            y=labels_y,
            text_auto=True,
            color_continuous_scale="Blues",
            labels={
                "x": "Nhãn dự đoán",
                "y": "Nhãn thực tế",
                "color": "Số mẫu",
            },
            aspect="auto",
        )
        fig.update_layout(height=390, margin=dict(l=5, r=5, t=15, b=40))
        st.plotly_chart(fig, use_container_width=True)
    else:
        show_empty("Không tìm thấy sheet Confusion_Matrix.")

with bert_cols[1]:
    panel_title("Normalized Confusion Matrix", "Tỷ lệ phần trăm theo từng nhãn thực tế")
    if not ncm.empty and ncm.shape[1] >= 4:
        matrix_values = ncm.iloc[:, 1:4].apply(pd.to_numeric, errors="coerce").values
        labels_y = ncm.iloc[:, 0].astype(str).tolist()
        fig = px.imshow(
            matrix_values,
            x=["Negative", "Neutral", "Positive"],
            y=labels_y,
            text_auto=".2f",
            color_continuous_scale="YlGnBu",
            zmin=0,
            zmax=100,
            labels={
                "x": "Nhãn dự đoán",
                "y": "Nhãn thực tế",
                "color": "Tỷ lệ (%)",
            },
            aspect="auto",
        )
        fig.update_layout(height=390, margin=dict(l=5, r=5, t=15, b=40))
        st.plotly_chart(fig, use_container_width=True)
    else:
        show_empty("Không tìm thấy sheet Normalized_CM.")

with bert_cols[2]:
    panel_title("Hiệu suất theo từng lớp")
    if not per_class.empty:
        view = per_class.copy()
        for col in ["Precision", "Recall", "F1-score"]:
            if col in view.columns:
                view[col] = numeric(view[col]).apply(
                    lambda x: fmt_pct(x * 100, 2) if pd.notna(x) else "—"
                )
        st.dataframe(view, hide_index=True, use_container_width=True, height=260)
        st.caption(
            "Lớp Neutral có Precision và F1-score thấp hơn Negative và Positive. "
            "Đây là điểm cần lưu ý khi sử dụng kết quả phân loại cảm xúc."
        )
    else:
        show_empty("Không tìm thấy sheet Per_Class_Metrics.")

if not misclassified.empty:
    with st.expander("Xem phân bố các trường hợp phân loại nhầm"):
        if "Error_Type" in misclassified.columns:
            err = (
                misclassified["Error_Type"]
                .value_counts()
                .rename_axis("Loại nhầm lẫn")
                .reset_index(name="Số trường hợp")
            )
            fig = px.bar(
                err.sort_values("Số trường hợp"),
                x="Số trường hợp",
                y="Loại nhầm lẫn",
                orientation="h",
                text="Số trường hợp",
                color_discrete_sequence=[RED],
            )
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(height=350, xaxis_title="Số trường hợp", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(misclassified, hide_index=True, use_container_width=True)


# ============================================================
# 11. CUSTOMER INSIGHTS VÀ HÀM Ý QUẢN TRỊ
# ============================================================

st.markdown('<div class="section-title">CHI TIẾT CUSTOMER INSIGHTS</div>', unsafe_allow_html=True)

if not insights.empty:
    insight_view = insights.copy()
    if "topic_name" in insight_view.columns:
        insight_view["Chủ đề"] = insight_view["topic_name"].map(topic_label)

    rename_map = {
        "Total": "Số đánh giá",
        "Negative": "Số tiêu cực",
        "Neutral": "Số trung lập",
        "Positive": "Số tích cực",
        "Negative_Rate": "Tiêu cực (%)",
        "Neutral_Rate": "Trung lập (%)",
        "Positive_Rate": "Tích cực (%)",
        "Insight_Type": "Phân loại insight",
        "Interpretation": "Diễn giải",
        "Key_Product": "Sản phẩm nổi bật",
        "Key_Category": "Danh mục nổi bật",
        "Key_Brand": "Thương hiệu nổi bật",
        "Key_Brand_Negative_Rate": "Tỷ lệ tiêu cực thương hiệu (%)",
        "Key_Brand_Positive_Rate": "Tỷ lệ tích cực thương hiệu (%)",
    }
    insight_view = insight_view.rename(columns=rename_map)

    filter1, filter2 = st.columns([1, 2])
    with filter1:
        insight_types = ["Tất cả"] + sorted(
            insight_view["Phân loại insight"].dropna().astype(str).unique().tolist()
        ) if "Phân loại insight" in insight_view.columns else ["Tất cả"]
        selected_type = st.selectbox("Lọc theo loại insight", insight_types)
    with filter2:
        search_topic = st.text_input("Tìm chủ đề", placeholder="Nhập tên hoặc từ khóa chủ đề...")

    filtered = insight_view.copy()
    if selected_type != "Tất cả" and "Phân loại insight" in filtered.columns:
        filtered = filtered[filtered["Phân loại insight"].astype(str).eq(selected_type)]
    if search_topic and "Chủ đề" in filtered.columns:
        filtered = filtered[
            filtered["Chủ đề"].astype(str).str.contains(search_topic, case=False, na=False)
        ]

    display_cols = [
        "topic_id", "Chủ đề", "Số đánh giá",
        "Số tiêu cực", "Số trung lập", "Số tích cực",
        "Tiêu cực (%)", "Trung lập (%)", "Tích cực (%)",
        "Phân loại insight", "Sản phẩm nổi bật",
        "Danh mục nổi bật", "Thương hiệu nổi bật", "Diễn giải",
    ]
    display_cols = [c for c in display_cols if c in filtered.columns]
    sort_col = "Số đánh giá" if "Số đánh giá" in filtered.columns else display_cols[0]
    st.dataframe(
        filtered[display_cols].sort_values(sort_col, ascending=False),
        hide_index=True,
        use_container_width=True,
        height=430,
    )

    # Chi tiết một chủ đề
    if "topic_id" in insights.columns:
        topic_ids = insights["topic_id"].dropna().tolist()
        topic_map = {
            row["topic_id"]: topic_label(row["topic_name"])
            for _, row in insights[["topic_id", "topic_name"]].drop_duplicates().iterrows()
        }
        selected_id = st.selectbox(
            "Xem chi tiết một chủ đề",
            topic_ids,
            format_func=lambda x: f"{x} · {topic_map.get(x, x)}",
            key="insight_topic_detail",
        )
        selected_rows = insights[insights["topic_id"].eq(selected_id)]
        if not selected_rows.empty:
            row = selected_rows.iloc[0]
            d1, d2, d3, d4 = st.columns(4)
            d1.metric("Tổng đánh giá", fmt_int(row.get("Total")))
            d2.metric("Tiêu cực", fmt_pct(row.get("Negative_Rate")))
            d3.metric("Trung lập", fmt_pct(row.get("Neutral_Rate")))
            d4.metric("Tích cực", fmt_pct(row.get("Positive_Rate")))

            detail_cols = st.columns(2)
            with detail_cols[0]:
                st.markdown("**Liên kết sản phẩm và danh mục**")
                st.write("Sản phẩm nổi bật:", row.get("Key_Product") or "Chưa có dữ liệu liên kết")
                st.write("Danh mục nổi bật:", row.get("Key_Category") or "Chưa có dữ liệu liên kết")
            with detail_cols[1]:
                st.markdown("**Liên kết thương hiệu**")
                st.write("Thương hiệu nổi bật:", row.get("Key_Brand") or "Chưa có dữ liệu liên kết")
                st.write("Loại insight:", row.get("Insight_Type", "Chưa phân loại"))
            if pd.notna(row.get("Interpretation")):
                st.info(str(row.get("Interpretation")))
else:
    st.warning("Không tìm thấy customer_insights.csv.")


# ============================================================
# 12. HỖ TRỢ QUYẾT ĐỊNH MARKETING
# ============================================================

st.markdown('<div class="section-title">HÀM Ý VÀ ĐỊNH HƯỚNG MARKETING TỪ DỮ LIỆU</div>', unsafe_allow_html=True)

if not directions.empty:
    if "Insight_Type" in directions.columns:
        decision_counts = (
            directions["Insight_Type"]
            .fillna("Chưa phân loại")
            .value_counts()
            .rename_axis("Loại insight")
            .reset_index(name="Số chủ đề")
        )
        c1, c2 = st.columns([1, 1.5])
        with c1:
            fig = px.pie(
                decision_counts,
                names="Loại insight",
                values="Số chủ đề",
                hole=0.55,
                title="Cơ cấu nhóm Customer Insights",
            )
            fig.update_layout(height=330)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            if "Decision_Status" in directions.columns:
                status = (
                    directions["Decision_Status"]
                    .fillna("Chưa xác định")
                    .value_counts()
                    .rename_axis("Trạng thái")
                    .reset_index(name="Số chủ đề")
                )
                fig = px.bar(
                    status.sort_values("Số chủ đề"),
                    x="Số chủ đề",
                    y="Trạng thái",
                    orientation="h",
                    text="Số chủ đề",
                    color_discrete_sequence=[BLUE],
                    title="Trạng thái đề xuất",
                )
                fig.update_layout(height=330, xaxis_title="Số chủ đề", yaxis_title="")
                fig.update_traces(textposition="outside")
                st.plotly_chart(fig, use_container_width=True)

    direction_cols = [
        c for c in [
            "topic_id", "topic_name", "Total",
            "Negative_Rate", "Neutral_Rate", "Positive_Rate",
            "Insight_Type", "Interpretation",
            "Marketing_Direction", "Decision_Status",
        ] if c in directions.columns
    ]
    with st.expander("Xem toàn bộ định hướng marketing theo chủ đề", expanded=True):
        direction_view = directions[direction_cols].copy()
        if "topic_name" in direction_view.columns:
            direction_view["topic_name"] = direction_view["topic_name"].map(topic_label)
        st.dataframe(
            direction_view.sort_values("Total", ascending=False)
            if "Total" in direction_view.columns else direction_view,
            hide_index=True,
            use_container_width=True,
            height=430,
        )
else:
    show_empty("Chưa có marketing_directions.csv trong thư mục data.")


# ============================================================
# 13. ĐÁNH GIÁ ĐẠI DIỆN THEO CHỦ ĐỀ
# ============================================================

st.markdown('<div class="section-title">ĐÁNH GIÁ ĐẠI DIỆN CỦA KHÁCH HÀNG</div>', unsafe_allow_html=True)

if not reviews.empty and "topic_id" in reviews.columns:
    review_topic_ids = sorted(reviews["topic_id"].dropna().unique().tolist())
    review_topic_names = {}
    if "topic_name" in reviews.columns:
        review_topic_names = (
            reviews[["topic_id", "topic_name"]]
            .drop_duplicates()
            .set_index("topic_id")["topic_name"]
            .to_dict()
        )
    selected_review_topic = st.selectbox(
        "Chọn chủ đề để đọc đánh giá đại diện",
        review_topic_ids,
        format_func=lambda x: f"{x} · {topic_label(review_topic_names.get(x, x))}",
        key="review_topic",
    )
    review_subset = reviews[reviews["topic_id"].eq(selected_review_topic)].copy()

    if "Sentiment" in review_subset.columns:
        sentiment_filter = st.multiselect(
            "Lọc cảm xúc",
            ["Tiêu cực", "Trung lập", "Tích cực"],
            default=["Tiêu cực", "Trung lập", "Tích cực"],
        )
        review_subset = review_subset[review_subset["Sentiment"].isin(sentiment_filter)]

    for _, row in review_subset.head(10).iterrows():
        sentiment = row.get("Sentiment", "Chưa rõ")
        st.markdown(
            f"**{sentiment}** · {row.get('brand', 'Chưa rõ thương hiệu')} "
            f"· {row.get('item_reviewed', 'Chưa rõ sản phẩm')}"
        )
        st.write(row.get("text", ""))
        st.divider()
else:
    show_empty("Chưa có representative_reviews.csv hoặc thiếu cột topic_id.")


# ============================================================
# 14. GHI CHÚ PHƯƠNG PHÁP VÀ NGUỒN DỮ LIỆU
# ============================================================

with st.expander("Ghi chú dữ liệu và cách đọc dashboard"):
    st.markdown(
        f"""
        **Phạm vi dữ liệu**
        - Tập dữ liệu ban đầu: **{fmt_int(INITIAL_TOTAL)}** đánh giá.
        - Sau tiền xử lý: **{fmt_int(PROCESSED_TOTAL)}** đánh giá.
        - BERTopic config: **{BERT_CONFIG}**, random seed: **{RANDOM_SEED}**.
        - Số đánh giá được gán vào 39 chủ đề có ý nghĩa: **{fmt_int(TOPIC_ASSIGNED)}**.
        - Số đánh giá outlier (Topic -1): **{fmt_int(OUTLIER_COUNT)}**
          ({fmt_pct(OUTLIER_COUNT / PROCESSED_TOTAL * 100, 2)}).

        **Cách diễn giải**
        - Biểu đồ cảm xúc tổng quan sử dụng nhãn cảm xúc của tập dữ liệu ban đầu
          (N = 40.324), không phải tỷ lệ dự đoán trên tập test BERT.
        - Các biểu đồ chủ đề, thương hiệu và Customer Insights sử dụng các đánh giá
          được phân vào chủ đề có ý nghĩa (N = 12.637).
        - Các đánh giá outlier (Topic -1) không được đưa vào bảng Topic × Sentiment
          và Customer Insights theo chủ đề.
        - Tỷ lệ tiêu cực/tích cực theo thương hiệu được tính bằng tổng số đánh giá
          tương ứng qua các chủ đề, sau đó chia cho tổng đánh giá của thương hiệu.
        - Ngưỡng mẫu được dùng để hạn chế diễn giải tỷ lệ của nhóm có số lượng đánh giá nhỏ.
        - Các định hướng marketing là kết quả gợi ý dựa trên dữ liệu, cần được doanh nghiệp
          xem xét trước khi triển khai.

        **Nguồn tệp:** các kết quả nghiên cứu đã cung cấp trong thư mục `data/`.
        """
    )

st.caption(
    "Customer Insights Dashboard · BERTopic config 40 · random seed 2026 "
    "· BERT evaluation · dữ liệu nghiên cứu ngành mỹ phẩm"
)
