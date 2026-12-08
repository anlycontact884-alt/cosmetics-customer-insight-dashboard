from pathlib import Path
import math
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# CUSTOMER INSIGHTS DASHBOARD — Historial source-based release
# Dữ liệu nghiên cứu được đóng gói trong ./data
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
GREEN = "#579B76"
RED = "#D9534F"
YELLOW = "#E8B94F"
PURPLE = "#8B78B8"
PALETTE = {"Tiêu cực": RED, "Trung lập": YELLOW, "Tích cực": GREEN}
SENTIMENT_COLUMNS = ["Tiêu cực", "Trung lập", "Tích cực"]

INITIAL_TOTAL = 40324
INITIAL_COUNTS = {"Tiêu cực": 9034, "Trung lập": 3305, "Tích cực": 27985}
PROCESSED_TOTAL = 18534

# ---------- IO / NORMALIZATION ----------
@st.cache_data(show_spinner=False)
def read_csv_file(path_string):
    path = Path(path_string)
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
        try:
            return pd.read_csv(path, encoding=enc, low_memory=False)
        except UnicodeDecodeError:
            continue
        except Exception:
            break
    return pd.DataFrame()

@st.cache_data(show_spinner=False)
def read_excel_sheets(path_string):
    path = Path(path_string)
    try:
        book = pd.ExcelFile(path)
        return {s: pd.read_excel(path, sheet_name=s) for s in book.sheet_names}
    except Exception:
        return {}

def load_csv(filename):
    path = DATA_DIR / filename
    return read_csv_file(str(path)) if path.exists() else pd.DataFrame()

def load_excel(filename):
    path = DATA_DIR / filename
    return read_excel_sheets(str(path)) if path.exists() else {}

def to_num(series):
    return pd.to_numeric(series, errors="coerce")

def fmt_int(value):
    try:
        return f"{int(round(float(value))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "—"

def fmt_pct(value, digits=1):
    try:
        return f"{float(value):.{digits}f}%".replace(".", ",")
    except (TypeError, ValueError):
        return "—"

def clean_topic(value):
    if pd.isna(value):
        return "Chủ đề chưa xác định"
    s = str(value).strip()
    if "_" in s:
        first, rest = s.split("_", 1)
        if first.lstrip("-").isdigit():
            return f"Topic {first} · {rest.replace('_', ' ')}"
    return s.replace("_", " ")

def section(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)

def panel(title, subtitle=None):
    st.markdown(f'<div class="panel-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)

def chart_layout(fig, height=330, legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=18, t=22, b=24),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", size=11, color="#263445"),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E7EBF0", zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig

def empty_state(message):
    st.info(message)

def kpi_card(label, value, color, note=""):
    st.markdown(
        f"""<div class="kpi-card">
        <div class="kpi-head" style="background:{color}">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
        </div>""",
        unsafe_allow_html=True,
    )

def safe_numeric(df, columns):
    out = df.copy()
    for c in columns:
        if c in out.columns:
            out[c] = to_num(out[c]).fillna(0)
    return out

# ---------- LOAD ACTUAL RESEARCH OUTPUTS ----------
topic = load_csv("topic_sentiment.csv")
top10 = load_csv("bertopic_top10_topics.csv")
insights = load_csv("marketing_decision_support.csv")
brand_topic = load_csv("brand_topic_sentiment.csv")
reviews = load_csv("representative_reviews.csv")
topic_product = load_csv("topic_product.csv")
topic_category = load_csv("topic_category.csv")
bert = load_excel("bert_evaluation.xlsx")

# Normalize columns / types using the actual supplied files.
if not topic.empty:
    topic = safe_numeric(topic, ["topic_id", "Tiêu cực", "Trung lập", "Tích cực", "Total",
                                 "Tiêu cực_Rate", "Trung lập_Rate", "Tích cực_Rate"])
    topic["topic_id"] = topic["topic_id"].astype("Int64")
    topic["Topic_Label"] = topic["topic_name"].map(clean_topic)

if not top10.empty:
    top10 = safe_numeric(top10, ["Rank", "Topic", "Count", "Percentage"])
    top10["Topic_Label"] = top10["Name"].map(clean_topic)

if not insights.empty:
    insights = safe_numeric(insights, [
        "topic_id", "Total", "Negative", "Neutral", "Positive",
        "Negative_Rate", "Neutral_Rate", "Positive_Rate",
        "Key_Product_Reviews", "Key_Category_Reviews", "Key_Brand_Reviews",
        "Key_Brand_Negative_Rate", "Key_Brand_Positive_Rate"
    ])
    insights["topic_id"] = insights["topic_id"].astype("Int64")
    insights["Topic_Label"] = insights["topic_name"].map(clean_topic)

if not brand_topic.empty:
    brand_topic = safe_numeric(brand_topic, ["topic_id", "Negative", "Neutral", "Positive", "Total"])

if not topic_product.empty:
    topic_product = safe_numeric(topic_product, ["topic_id", "Review_Count", "Rank", "Percentage"])
if not topic_category.empty:
    topic_category = safe_numeric(topic_category, ["topic_id", "Review_Count", "Rank", "Percentage"])

# ---------- STYLES ----------
st.markdown("""
<style>
.block-container {max-width: 1680px; padding-top: 1.15rem; padding-bottom: 2rem; padding-left: 1.35rem; padding-right: 1.35rem;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer {visibility: hidden;}
.hero {background:#19385E;color:white;padding:19px 22px 15px;border-radius:4px;margin-bottom:12px;}
.hero h1 {font-size:25px;line-height:1.2;margin:0;font-weight:800;letter-spacing:.25px;}
.hero p {font-size:10px;margin:8px 0 0;color:#E3EAF2;letter-spacing:.35px;}
.kpi-card {border:1px solid #D9DFE7;background:white;min-height:96px;border-radius:3px;overflow:hidden;margin-bottom:8px;}
.kpi-head {color:white;font-weight:750;font-size:10px;padding:8px 9px;min-height:30px;text-transform:uppercase;letter-spacing:.15px;}
.kpi-value {font-size:25px;font-weight:800;color:#1C3555;padding:7px 9px 0;line-height:1.15;}
.kpi-note {font-size:10px;color:#687585;padding:3px 9px 8px;min-height:23px;}
.panel-title {font-size:13px;font-weight:750;color:#27384B;padding:8px 2px 6px;border-bottom:1px solid #D9DFE7;margin:3px 0 5px;}
.chart-panel {border:1px solid #D9DFE7;padding:7px 9px 4px;background:white;margin-bottom:10px;border-radius:3px;}
.section-title {font-size:16px;font-weight:800;color:#19385E;border-bottom:2px solid #D9DFE7;padding:15px 0 8px;margin:18px 0 9px;}
.small-note {font-size:11px;color:#687585;}
div[data-testid="stDataFrame"] {border:1px solid #E1E6EC;}
[data-testid="stMetric"] {background:#F7F9FC;padding:10px;border:1px solid #E1E6EC;border-radius:4px;}
div[data-testid="stAlert"] {border-radius:5px;}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("""
<div class="hero">
  <h1>BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</h1>
  <p>PHÂN TÍCH ĐÁNH GIÁ NGÀNH MỸ PHẨM &nbsp;•&nbsp; CẢM XÚC &nbsp;•&nbsp; CHỦ ĐỀ &nbsp;•&nbsp; CUSTOMER INSIGHTS &nbsp;•&nbsp; HỖ TRỢ QUYẾT ĐỊNH</p>
</div>
""", unsafe_allow_html=True)

# Only truly essential files trigger a prominent diagnostic. Optional files get section-level notices.
essential = {
    "topic_sentiment.csv": topic,
    "marketing_decision_support.csv": insights,
    "bertopic_top10_topics.csv": top10,
}
missing = [name for name, df in essential.items() if df.empty]
if missing:
    st.error("Không đọc được các tệp dữ liệu bắt buộc: " + ", ".join(missing) +
             ". Hãy kiểm tra thư mục data/ nằm cùng cấp với app.py và giữ nguyên tên tệp trong gói source.")
    st.stop()

# ---------- FILTERS ----------
f1, f2, f3, f4 = st.columns([1.05, 1.05, 1.05, 2.2])
with f1:
    min_n = st.selectbox("Ngưỡng đánh giá tối thiểu", [10, 20, 30, 50, 100], index=0)
with f2:
    topic_limit = st.selectbox("Số chủ đề hiển thị", [5, 8, 10, 15], index=1)
with f3:
    sentiment_scope = st.selectbox("Phạm vi cảm xúc", ["Dữ liệu ban đầu", "Dữ liệu theo chủ đề"], index=0)
with f4:
    st.caption("BERTopic: cấu hình 40 chủ đề mục tiêu · 39 chủ đề có ý nghĩa trong bảng Topic × Sentiment · dữ liệu sau tiền xử lý: 18.534 đánh giá")

# ---------- KPI ----------
topic_assigned = int(topic["Total"].sum()) if "Total" in topic.columns else 0
pain_n = int((insights["Insight_Type"] == "Customer Pain Point").sum()) if "Insight_Type" in insights.columns else 0
strength_n = int((insights["Insight_Type"] == "Customer Strength").sum()) if "Insight_Type" in insights.columns else 0
mixed_n = int((insights["Insight_Type"] == "Mixed / Monitor").sum()) if "Insight_Type" in insights.columns else 0
sentiment_total = sum(INITIAL_COUNTS.values())

k = st.columns(6, gap="small")
with k[0]: kpi_card("Tổng đánh giá ban đầu", fmt_int(INITIAL_TOTAL), NAVY, "Tập dữ liệu trước tiền xử lý")
with k[1]: kpi_card("Sau tiền xử lý", fmt_int(PROCESSED_TOTAL), BLUE, "Tập dữ liệu nghiên cứu")
with k[2]: kpi_card("Tích cực", fmt_pct(INITIAL_COUNTS["Tích cực"]/sentiment_total*100), GREEN, f'{fmt_int(INITIAL_COUNTS["Tích cực"])} đánh giá')
with k[3]: kpi_card("Tiêu cực", fmt_pct(INITIAL_COUNTS["Tiêu cực"]/sentiment_total*100), RED, f'{fmt_int(INITIAL_COUNTS["Tiêu cực"])} đánh giá')
with k[4]: kpi_card("Điểm đau", fmt_int(pain_n), RED, "Chủ đề được gắn nhãn Pain Point")
with k[5]: kpi_card("Điểm mạnh", fmt_int(strength_n), GREEN, "Chủ đề được gắn nhãn Strength")

# ---------- TOPIC DATA PREP ----------
topic_by_size = topic.sort_values("Total", ascending=False).head(topic_limit).copy()
eligible = insights[insights["Total"] >= min_n].copy()
pain = eligible.sort_values(["Negative_Rate", "Total"], ascending=[False, False]).head(5).copy()
strength = eligible.sort_values(["Positive_Rate", "Total"], ascending=[False, False]).head(5).copy()

# Brand aggregate across topics
brand_plot = pd.DataFrame()
if not brand_topic.empty and {"brand", "Total", "Negative", "Neutral", "Positive"}.issubset(brand_topic.columns):
    brand_plot = brand_topic.groupby("brand", as_index=False).agg(
        Total=("Total", "sum"), Negative=("Negative", "sum"),
        Neutral=("Neutral", "sum"), Positive=("Positive", "sum")
    )
    brand_plot = brand_plot[brand_plot["Total"] >= min_n].copy()
    if not brand_plot.empty:
        brand_plot["Negative_Rate"] = brand_plot["Negative"] / brand_plot["Total"] * 100
        brand_plot["Positive_Rate"] = brand_plot["Positive"] / brand_plot["Total"] * 100
        brand_plot = brand_plot.sort_values(["Negative_Rate", "Total"], ascending=[False, False])

# ---------- OVERVIEW DASHBOARD: 3 COLUMNS x 2 ROWS ----------
r1 = st.columns(3, gap="small")
with r1[0]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel("Cơ cấu cảm xúc khách hàng", "Phân bố nhãn cảm xúc trong tập dữ liệu ban đầu (N = 40.324)")
    sent_df = pd.DataFrame({"Cảm xúc": list(INITIAL_COUNTS.keys()), "Số đánh giá": list(INITIAL_COUNTS.values())})
    fig = px.pie(sent_df, names="Cảm xúc", values="Số đánh giá", hole=.58,
                 color="Cảm xúc", color_discrete_map=PALETTE)
    fig.update_traces(texttemplate="%{percent:.1%}", textposition="inside",
                      marker=dict(line=dict(color="white", width=2)))
    fig.update_layout(height=315, margin=dict(l=3,r=3,t=4,b=28),
                      legend=dict(orientation="h", y=-.13, x=.5, xanchor="center"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with r1[1]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel(f"Top {topic_limit} chủ đề có nhiều đánh giá nhất", "Số đánh giá được gán vào từng chủ đề trong bảng Topic × Sentiment")
    plot = topic_by_size.sort_values("Total", ascending=True)
    fig = px.bar(plot, x="Total", y="Topic_Label", orientation="h", text="Total",
                 color_discrete_sequence=[BLUE], hover_data=["topic_id", "Tiêu cực_Rate", "Tích cực_Rate"])
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig.update_layout(height=315, margin=dict(l=5,r=35,t=5,b=24), xaxis_title="Số đánh giá", yaxis_title="", showlegend=False)
    st.plotly_chart(chart_layout(fig,315,False), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with r1[2]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel("Chủ đề có tỷ lệ tiêu cực cao", f"Top 5 chủ đề · chỉ xét chủ đề có ít nhất {min_n} đánh giá")
    if not pain.empty:
        p = pain.sort_values("Negative_Rate", ascending=True)
        fig = px.bar(p, x="Negative_Rate", y="Topic_Label", orientation="h", text="Negative_Rate",
                     color_discrete_sequence=[RED], hover_data=["Total","Positive_Rate"])
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5,r=38,t=5,b=24), xaxis_title="Tỷ lệ tiêu cực (%)", yaxis_title="", showlegend=False)
        st.plotly_chart(chart_layout(fig,315,False), use_container_width=True, config={"displayModeBar": False})
    else:
        empty_state("Không có chủ đề đạt ngưỡng lọc.")
    st.markdown('</div>', unsafe_allow_html=True)

r2 = st.columns(3, gap="small")
with r2[0]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel("Điểm mạnh nổi bật", f"Top 5 chủ đề có tỷ lệ tích cực cao · n ≥ {min_n}")
    if not strength.empty:
        p = strength.sort_values("Positive_Rate", ascending=True)
        fig = px.bar(p, x="Positive_Rate", y="Topic_Label", orientation="h", text="Positive_Rate",
                     color_discrete_sequence=[GREEN], hover_data=["Total","Negative_Rate"])
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5,r=38,t=5,b=24), xaxis_title="Tỷ lệ tích cực (%)", yaxis_title="", showlegend=False)
        st.plotly_chart(chart_layout(fig,315,False), use_container_width=True, config={"displayModeBar": False})
    else:
        empty_state("Không có chủ đề đạt ngưỡng lọc.")
    st.markdown('</div>', unsafe_allow_html=True)

with r2[1]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel("Cơ cấu cảm xúc trong từng chủ đề", f"Top {topic_limit} chủ đề theo quy mô đánh giá")
    cols = ["Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"]
    if all(c in topic_by_size.columns for c in cols):
        melt = topic_by_size.melt(id_vars=["Topic_Label"], value_vars=cols, var_name="Cảm xúc", value_name="Tỷ lệ")
        melt["Cảm xúc"] = melt["Cảm xúc"].map({"Tiêu cực_Rate":"Tiêu cực","Trung lập_Rate":"Trung lập","Tích cực_Rate":"Tích cực"})
        fig = px.bar(melt, x="Tỷ lệ", y="Topic_Label", color="Cảm xúc", orientation="h", color_discrete_map=PALETTE)
        fig.update_layout(barmode="stack", height=315, margin=dict(l=5,r=7,t=5,b=24),
                          xaxis_title="Tỷ lệ (%)", yaxis_title="", xaxis=dict(range=[0,100]),
                          legend=dict(orientation="h", y=-.24, x=.5, xanchor="center"))
        st.plotly_chart(chart_layout(fig,315,True), use_container_width=True, config={"displayModeBar": False})
    else:
        empty_state("Bảng Topic × Sentiment chưa có đủ cột tỷ lệ.")
    st.markdown('</div>', unsafe_allow_html=True)

with r2[2]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel("Thương hiệu có tỷ lệ tiêu cực cao", f"Top 5 thương hiệu · tổng số đánh giá ≥ {min_n}")
    if not brand_plot.empty:
        p = brand_plot.head(5).sort_values("Negative_Rate", ascending=True)
        fig = px.bar(p, x="Negative_Rate", y="brand", orientation="h", text="Negative_Rate",
                     color_discrete_sequence=[RED], hover_data=["Total","Positive_Rate"])
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=315, margin=dict(l=5,r=38,t=5,b=24), xaxis_title="Tỷ lệ tiêu cực (%)", yaxis_title="", showlegend=False)
        st.plotly_chart(chart_layout(fig,315,False), use_container_width=True, config={"displayModeBar": False})
    else:
        empty_state("Chưa có dữ liệu thương hiệu đạt ngưỡng mẫu.")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------- INTEGRATED ANALYSIS ----------
section("PHÂN TÍCH TÍCH HỢP CHỦ ĐỀ – SẢN PHẨM – DANH MỤC – THƯƠNG HIỆU",
        "Các bảng và biểu đồ bên dưới sử dụng các tệp kết quả nghiên cứu đã cung cấp; không huấn luyện lại BERTopic.")
tab1, tab2, tab3 = st.tabs(["Topic × Sentiment", "Sản phẩm & danh mục", "Thương hiệu × Chủ đề × Cảm xúc"])

with tab1:
    c1,c2 = st.columns([1.35,1], gap="medium")
    with c1:
        panel("Bảng phân bố cảm xúc theo 39 chủ đề")
        view = topic.sort_values("Total", ascending=False).copy()
        cols = ["topic_id","Topic_Label","Total","Tiêu cực","Trung lập","Tích cực",
                "Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"]
        cols = [c for c in cols if c in view.columns]
        rename = {"topic_id":"Topic ID","Topic_Label":"Chủ đề","Total":"Tổng đánh giá",
                  "Tiêu cực":"Tiêu cực (n)","Trung lập":"Trung lập (n)","Tích cực":"Tích cực (n)",
                  "Tiêu cực_Rate":"Tiêu cực (%)","Trung lập_Rate":"Trung lập (%)","Tích cực_Rate":"Tích cực (%)"}
        st.dataframe(view[cols].rename(columns=rename), hide_index=True, use_container_width=True, height=520)
    with c2:
        panel("Tương quan quy mô và tỷ lệ tiêu cực")
        fig = px.scatter(topic, x="Total", y="Tiêu cực_Rate", size="Total", color="Tích cực_Rate",
                         hover_name="Topic_Label", hover_data=["topic_id","Tiêu cực_Rate","Tích cực_Rate"],
                         color_continuous_scale="RdYlGn", labels={"Total":"Số đánh giá","Tiêu cực_Rate":"Tiêu cực (%)","Tích cực_Rate":"Tích cực (%)"})
        fig.update_layout(height=490, margin=dict(l=5,r=5,t=15,b=5))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with tab2:
    c1,c2 = st.columns(2, gap="medium")
    with c1:
        panel("Các danh mục sản phẩm được nhắc đến nhiều")
        if not topic_category.empty and "category" in topic_category.columns:
            cat_agg = topic_category.groupby("category", as_index=False)["Review_Count"].sum().sort_values("Review_Count",ascending=False).head(15)
            fig = px.bar(cat_agg.sort_values("Review_Count"), x="Review_Count", y="category", orientation="h",
                         text="Review_Count", color_discrete_sequence=[BLUE])
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(height=480, margin=dict(l=5,r=35,t=15,b=5), xaxis_title="Số đánh giá", yaxis_title="")
            st.plotly_chart(chart_layout(fig,480,False), use_container_width=True, config={"displayModeBar": False})
        else:
            empty_state("Không có topic_category.csv.")
    with c2:
        panel("Sản phẩm được nhắc đến nhiều trong các chủ đề")
        if not topic_product.empty and "name" in topic_product.columns:
            prod_agg = topic_product.groupby("name", as_index=False)["Review_Count"].sum().sort_values("Review_Count",ascending=False).head(15)
            fig = px.bar(prod_agg.sort_values("Review_Count"), x="Review_Count", y="name", orientation="h",
                         text="Review_Count", color_discrete_sequence=[GREEN])
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(height=480, margin=dict(l=5,r=35,t=15,b=5), xaxis_title="Số đánh giá", yaxis_title="")
            st.plotly_chart(chart_layout(fig,480,False), use_container_width=True, config={"displayModeBar": False})
        else:
            empty_state("Không có topic_product.csv.")
    st.caption("Lưu ý: số lượt nhắc đến sản phẩm/danh mục được tổng hợp từ bảng Topic_Product và Topic_Category; một đánh giá có thể đóng góp vào nhiều thực thể.")

with tab3:
    if not brand_topic.empty:
        b1,b2 = st.columns([1.15,1], gap="medium")
        with b1:
            panel("Top thương hiệu theo số lượng đánh giá")
            brand_totals = brand_plot.sort_values("Total",ascending=False).head(15).sort_values("Total")
            fig = px.bar(brand_totals, x="Total", y="brand", orientation="h", text="Total",
                         color_discrete_sequence=[BLUE])
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(height=470, margin=dict(l=5,r=35,t=15,b=5), xaxis_title="Số đánh giá", yaxis_title="")
            st.plotly_chart(chart_layout(fig,470,False), use_container_width=True, config={"displayModeBar": False})
        with b2:
            panel("Bảng thương hiệu theo chủ đề và cảm xúc")
            brand_options = sorted(brand_topic["brand"].dropna().astype(str).unique().tolist())
            selected_brand = st.selectbox("Chọn thương hiệu", brand_options, key="brand_detail")
            bv = brand_topic[brand_topic["brand"].astype(str)==selected_brand].copy()
            bv["Chủ đề"] = bv["topic_name"].map(clean_topic)
            st.dataframe(bv[["Chủ đề","Negative","Neutral","Positive","Total"]].sort_values("Total",ascending=False),
                         hide_index=True, use_container_width=True, height=390)
    else:
        empty_state("Chưa có brand_topic_sentiment.csv.")

# ---------- BERT EVALUATION ----------
section("ĐÁNH GIÁ MÔ HÌNH PHÂN LOẠI CẢM XÚC BERT",
        "Sử dụng trực tiếp các sheet Classification_Report, Confusion_Matrix, Normalized_CM, Per_Class_Metrics và Misclassified trong workbook.")
report = bert.get("Classification_Report", pd.DataFrame())
cm = bert.get("Confusion_Matrix", pd.DataFrame())
ncm = bert.get("Normalized_CM", pd.DataFrame())
per_class = bert.get("Per_Class_Metrics", pd.DataFrame())
mis = bert.get("Misclassified", pd.DataFrame())

if not report.empty:
    first = report.columns[0]
    r = report.copy()
    r[first] = r[first].astype(str)
    macro = r[r[first].str.lower().eq("macro avg")]
    weighted = r[r[first].str.lower().eq("weighted avg")]
    acc = r[r[first].str.lower().eq("accuracy")]
    accuracy = float(acc.iloc[0]["precision"])*100 if not acc.empty else None
    macro_f1 = float(macro.iloc[0]["f1-score"])*100 if not macro.empty else None
    weighted_f1 = float(weighted.iloc[0]["f1-score"])*100 if not weighted.empty else None
    test_n = int(weighted.iloc[0]["support"]) if not weighted.empty else None
    m = st.columns(4)
    with m[0]: st.metric("Accuracy", fmt_pct(accuracy))
    with m[1]: st.metric("Macro F1", fmt_pct(macro_f1))
    with m[2]: st.metric("Weighted F1", fmt_pct(weighted_f1))
    with m[3]: st.metric("Số mẫu kiểm tra", fmt_int(test_n))
else:
    st.warning("Không đọc được sheet Classification_Report trong bert_evaluation.xlsx.")

b1,b2,b3 = st.columns([1,1,1.05], gap="small")
labels_en = ["Negative","Neutral","Positive"]
with b1:
    panel("Confusion Matrix")
    if not cm.empty:
        val = cm.copy()
        idx = val.columns[0]
        fig = px.imshow(val.iloc[:,1:4].values, x=labels_en, y=val[idx].astype(str),
                        text_auto=True, color_continuous_scale="Blues",
                        labels={"x":"Nhãn dự đoán","y":"Nhãn thực tế","color":"Số mẫu"})
        fig.update_layout(height=360, margin=dict(l=5,r=5,t=10,b=5))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    else:
        empty_state("Thiếu sheet Confusion_Matrix.")
with b2:
    panel("Normalized Confusion Matrix (%)")
    if not ncm.empty:
        val = ncm.copy()
        idx = val.columns[0]
        fig = px.imshow(val.iloc[:,1:4].values, x=labels_en, y=val[idx].astype(str),
                        text_auto=".2f", color_continuous_scale="YlGnBu", zmin=0,zmax=100,
                        labels={"x":"Nhãn dự đoán","y":"Nhãn thực tế","color":"Tỷ lệ (%)"})
        fig.update_layout(height=360, margin=dict(l=5,r=5,t=10,b=5))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    else:
        empty_state("Thiếu sheet Normalized_CM.")
with b3:
    panel("Hiệu suất theo từng lớp")
    if not per_class.empty:
        pv = per_class.copy()
        for col in ["Precision","Recall","F1-score"]:
            if col in pv.columns:
                pv[col] = pv[col].map(lambda x: fmt_pct(float(x)*100,2) if pd.notna(x) else "—")
        st.dataframe(pv,hide_index=True,use_container_width=True,height=250)
        st.caption("Macro F1 phản ánh hiệu suất trung bình giữa các lớp; cần chú ý lớp Neutral do số mẫu ít hơn.")
    else:
        empty_state("Thiếu sheet Per_Class_Metrics.")

if not per_class.empty:
    pv = per_class.copy()
    metric_cols = [c for c in ["Precision","Recall","F1-score"] if c in pv.columns]
    if metric_cols and "Class" in pv.columns:
        long = pv.melt(id_vars="Class",value_vars=metric_cols,var_name="Chỉ số",value_name="Giá trị")
        long["Giá trị"] = pd.to_numeric(long["Giá trị"],errors="coerce")*100
        fig = px.bar(long,x="Class",y="Giá trị",color="Chỉ số",barmode="group",
                     color_discrete_sequence=[BLUE,GREEN,YELLOW],text_auto=".1f")
        fig.update_layout(height=330,margin=dict(l=5,r=5,t=15,b=5),yaxis_title="Điểm (%)",xaxis_title="Lớp cảm xúc")
        st.plotly_chart(chart_layout(fig,330,True),use_container_width=True,config={"displayModeBar":False})

if not mis.empty:
    with st.expander("Xem các trường hợp BERT phân loại nhầm"):
        st.dataframe(mis,hide_index=True,use_container_width=True,height=300)

# ---------- CUSTOMER INSIGHTS / DECISION SUPPORT ----------
section("CHI TIẾT CUSTOMER INSIGHTS",
        "39 chủ đề được tổng hợp theo quy mô, cảm xúc, sản phẩm, danh mục và thương hiệu. Nhãn insight lấy từ kết quả phân tích đã cung cấp.")
filter_cols = st.columns([1,1,1.5])
with filter_cols[0]:
    insight_types = ["Tất cả"] + sorted(insights["Insight_Type"].dropna().astype(str).unique().tolist())
    chosen_type = st.selectbox("Nhóm insight",insight_types)
with filter_cols[1]:
    topic_ids = ["Tất cả"] + [str(x) for x in sorted(insights["topic_id"].dropna().astype(int).unique().tolist())]
    chosen_topic = st.selectbox("Topic ID",topic_ids)
with filter_cols[2]:
    search_term = st.text_input("Tìm chủ đề / sản phẩm / thương hiệu",placeholder="Nhập từ khóa...")

view = insights.copy()
if chosen_type != "Tất cả":
    view = view[view["Insight_Type"].astype(str)==chosen_type]
if chosen_topic != "Tất cả":
    view = view[view["topic_id"].astype("Int64").astype(str)==chosen_topic]
if search_term.strip():
    mask = pd.Series(False,index=view.index)
    for col in ["topic_name","Key_Product","Key_Category","Key_Brand","Interpretation","Marketing_Direction"]:
        if col in view.columns:
            mask |= view[col].fillna("").astype(str).str.contains(search_term,case=False,regex=False)
    view = view[mask]

view = view.sort_values("Total",ascending=False)
display_cols = ["topic_id","Topic_Label","Total","Negative_Rate","Neutral_Rate","Positive_Rate",
                "Insight_Type","Key_Product","Key_Category","Key_Brand","Interpretation"]
display_cols = [c for c in display_cols if c in view.columns]
rename = {"topic_id":"Topic ID","Topic_Label":"Chủ đề","Total":"Số đánh giá",
          "Negative_Rate":"Tiêu cực (%)","Neutral_Rate":"Trung lập (%)","Positive_Rate":"Tích cực (%)",
          "Insight_Type":"Nhóm insight","Key_Product":"Sản phẩm nổi bật","Key_Category":"Danh mục nổi bật",
          "Key_Brand":"Thương hiệu nổi bật","Interpretation":"Diễn giải"}
st.dataframe(view[display_cols].rename(columns=rename),hide_index=True,use_container_width=True,height=420)

# Insight type chart
type_counts = insights["Insight_Type"].value_counts().rename_axis("Nhóm insight").reset_index(name="Số chủ đề")
if not type_counts.empty:
    fig = px.pie(type_counts,names="Nhóm insight",values="Số chủ đề",hole=.55,
                 color="Nhóm insight",
                 color_discrete_map={"Customer Pain Point":RED,"Customer Strength":GREEN,"Mixed / Monitor":YELLOW})
    fig.update_traces(textposition="inside",texttemplate="%{label}<br>%{value}")
    fig.update_layout(height=300,margin=dict(l=5,r=5,t=12,b=10),legend=dict(orientation="h",y=-.12,x=.5,xanchor="center"))
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})

# ---------- MARKETING DIRECTION ----------
section("HÀM Ý VÀ ĐỊNH HƯỚNG HỖ TRỢ QUYẾT ĐỊNH MARKETING",
        "Đây là các định hướng được ghi nhận trong tệp marketing_decision_support_FINAL; cần được doanh nghiệp xác nhận trước khi triển khai.")
if "Marketing_Direction" in insights.columns:
    dir_counts = insights.groupby("Marketing_Direction",dropna=False).size().reset_index(name="Số chủ đề")
    dir_counts = dir_counts.sort_values("Số chủ đề",ascending=False).head(12)
    fig = px.bar(dir_counts.sort_values("Số chủ đề"),x="Số chủ đề",y="Marketing_Direction",
                 orientation="h",text="Số chủ đề",color_discrete_sequence=[PURPLE])
    fig.update_traces(textposition="outside",cliponaxis=False)
    fig.update_layout(height=400,margin=dict(l=5,r=35,t=10,b=5),xaxis_title="Số chủ đề",yaxis_title="")
    st.plotly_chart(chart_layout(fig,400,False),use_container_width=True,config={"displayModeBar":False})

direction_cols = [c for c in ["topic_id","topic_name","Total","Insight_Type","Interpretation","Marketing_Direction","Decision_Status"] if c in insights.columns]
if direction_cols:
    st.dataframe(insights[direction_cols].sort_values("Total",ascending=False).rename(columns={
        "topic_id":"Topic ID","topic_name":"Chủ đề","Total":"Số đánh giá","Insight_Type":"Nhóm insight",
        "Interpretation":"Diễn giải","Marketing_Direction":"Định hướng marketing","Decision_Status":"Trạng thái"
    }),hide_index=True,use_container_width=True,height=360)

# ---------- REPRESENTATIVE CUSTOMER VOICE ----------
section("TIẾNG NÓI KHÁCH HÀNG – ĐÁNH GIÁ ĐẠI DIỆN",
        "Các trích dẫn dưới đây lấy từ representative_reviews_by_topic.csv; giữ nguyên ngôn ngữ gốc của đánh giá.")
if not reviews.empty and "topic_id" in reviews.columns:
    rv = reviews.copy()
    rv["topic_id"] = to_num(rv["topic_id"])
    rv["Topic_Label"] = rv["topic_name"].map(clean_topic) if "topic_name" in rv.columns else rv["topic_id"].map(lambda x:f"Topic {int(x)}")
    q1,q2 = st.columns(2)
    with q1:
        review_topics = sorted(rv["topic_id"].dropna().astype(int).unique().tolist())
        selected_review_topic = st.selectbox("Chọn chủ đề để đọc đánh giá",review_topics,key="review_topic")
    with q2:
        sentiment_opts = ["Tất cả"] + sorted(rv["Sentiment"].dropna().astype(str).unique().tolist())
        selected_review_sent = st.selectbox("Lọc cảm xúc",sentiment_opts,key="review_sentiment")
    subset = rv[rv["topic_id"]==selected_review_topic]
    if selected_review_sent != "Tất cả":
        subset = subset[subset["Sentiment"].astype(str)==selected_review_sent]
    for _, row in subset.head(8).iterrows():
        sentiment = str(row.get("Sentiment",""))
        color = PALETTE.get(sentiment,"#718096")
        st.markdown(f"""<div style="border:1px solid #E1E6EC;border-left:4px solid {color};padding:10px 13px;border-radius:4px;margin:7px 0;background:#fff">
        <div style="font-size:11px;color:#64748b;font-weight:700">{sentiment} · {row.get('brand','')} · {row.get('item_reviewed','')}</div>
        <div style="font-size:13px;color:#263445;margin-top:5px">{row.get('text','')}</div></div>""",unsafe_allow_html=True)
    if subset.empty:
        empty_state("Không có đánh giá đại diện phù hợp với bộ lọc.")
else:
    empty_state("Không có representative_reviews.csv.")

# ---------- DATA PROVENANCE / QUALITY ----------
with st.expander("Nguồn dữ liệu, phạm vi và lưu ý diễn giải"):
    st.markdown("""
    - **Phân bố cảm xúc ban đầu:** 40.324 đánh giá; Tiêu cực 9.034, Trung lập 3.305, Tích cực 27.985.
    - **Dữ liệu sau tiền xử lý:** 18.534 đánh giá.
    - **Topic × Sentiment:** 39 chủ đề, tổng 12.637 lượt đánh giá trong bảng kết quả chủ đề.
    - **Top 10 BERTopic:** lấy từ BERTopic_Top10_Topics_Config40.
    - **BERT:** lấy từ workbook đánh giá chi tiết; ma trận nhầm lẫn có 2.781 mẫu kiểm tra.
    - **Customer Insights và định hướng:** lấy từ marketing_decision_support_FINAL.
    - **Lưu ý đối chiếu:** các tệp kết quả có thể được xuất ở các giai đoạn/cấu hình khác nhau. Dashboard chỉ kết hợp các bảng thuộc bộ kết quả đã chọn và không tự suy diễn phần chênh lệch giữa tổng dữ liệu sau tiền xử lý với tổng số đánh giá trong bảng Topic × Sentiment thành số outlier.
    - Các tỷ lệ theo thương hiệu/chủ đề chỉ nên so sánh khi xem kèm quy mô mẫu.
    """)
st.caption("Dashboard được xây dựng từ các tệp kết quả nghiên cứu do người dùng cung cấp. Không huấn luyện lại BERT hoặc BERTopic khi chạy ứng dụng.")
