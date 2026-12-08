import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Bảng điều hành thấu hiểu khách hàng", page_icon="📊", layout="wide")

ROOT = Path(__file__).parent
DATA = ROOT / "data"

NAVY = "#19385E"
BLUE = "#315F89"
GREEN = "#5B9B72"
RED = "#D9534F"
YELLOW = "#E8B94F"
PALETTE = {"Tiêu cực": RED, "Trung lập": YELLOW, "Tích cực": GREEN}

@st.cache_data
def csv(name):
    p = DATA / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

@st.cache_data
def xlsx_sheets(name):
    p = DATA / name
    if not p.exists():
        return {}
    x = pd.ExcelFile(p)
    return {s: pd.read_excel(p, sheet_name=s) for s in x.sheet_names}

insights = csv("customer_insights.csv")
directions = csv("marketing_directions.csv")
topics = csv("topic_sentiment.csv")
top10 = csv("bertopic_top10_keywords.csv")
brand_topic = csv("brand_topic_sentiment.csv")
reviews = csv("representative_reviews.csv")
bert = xlsx_sheets("bert_evaluation.xlsx")

def intfmt(v):
    try: return f"{int(v):,}".replace(",", ".")
    except: return "—"

def pctfmt(v, digits=1):
    try: return f"{float(v):.{digits}f}%".replace(".", ",")
    except: return "—"

def tidy_topic(s):
    if pd.isna(s): return ""
    s = str(s)
    if "_" in s:
        parts = s.split("_")
        return f"Chủ đề {parts[0]} · " + " ".join(parts[1:]).capitalize()
    return s

def style_fig(fig, height=330, legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=16, t=24, b=8),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", size=12, color="#263445"),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=-0.20, xanchor="center", x=0.5),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#D9DDE3", zeroline=False, linecolor="#AEB7C2")
    fig.update_yaxes(showgrid=False, zeroline=False, linecolor="#AEB7C2")
    return fig

def panel_title(title, note=None):
    st.markdown(
        f'<div class="panel-title">{title}</div>',
        unsafe_allow_html=True
    )
    if note:
        st.caption(note)

def kpi(label, value, color, note=""):
    st.markdown(f"""
    <div class="kpi">
      <div class="kpi-head" style="background:{color}">{label}</div>
      <div class="kpi-value">{value}</div>
      <div class="kpi-note">{note}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("""
<style>
.block-container {max-width: 1600px; padding-top: 1.0rem; padding-bottom: 2rem; padding-left: 1.1rem; padding-right: 1.1rem;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer {visibility:hidden;}
.hero {background:#19385E; color:#fff; padding:16px 20px 13px 20px; border-radius:3px; margin-bottom:12px;}
.hero h1 {font-size:25px; line-height:1.2; margin:0; font-weight:800; letter-spacing:.2px;}
.hero p {font-size:11px; margin:7px 0 0 0; color:#E3EAF2; letter-spacing:.35px;}
.kpi {border:1px solid #D9DFE7; background:#fff; min-height:100px; border-radius:2px; overflow:hidden; margin-bottom:8px;}
.kpi-head {color:#fff; font-weight:700; font-size:11px; padding:7px 9px; min-height:31px; text-transform:uppercase;}
.kpi-value {font-size:27px; font-weight:800; color:#1C3555; padding:7px 9px 0 9px; line-height:1.15;}
.kpi-note {font-size:10px; color:#687585; padding:3px 9px 8px 9px; min-height:22px;}
.panel-title {font-size:14px; font-weight:750; color:#27384B; padding:6px 2px 7px 2px; border-bottom:1px solid #D9DFE7; margin:2px 0 4px 0;}
.chart-panel {border:1px solid #D9DFE7; padding:5px 8px 3px 8px; background:#fff; margin-bottom:10px;}
.small-note {font-size:11px;color:#667789;}
div[data-testid="stDataFrame"] {border:1px solid #E1E6EC;}
</style>
""", unsafe_allow_html=True)

# Dataset facts and KPI values from source files / user-provided original distribution chart
initial_total = 40324
initial_counts = {"Tiêu cực": 9034, "Trung lập": 3305, "Tích cực": 27985}
initial_pct = {"Tiêu cực": 22.40, "Trung lập": 8.20, "Tích cực": 69.40}
processed_total = 18534
topic_count = int(topics.topic_id.nunique()) if not topics.empty else 39
assigned_total = int(topics.Total.sum()) if not topics.empty else 0
pain_count = int((insights.Insight_Type == "Customer Pain Point").sum()) if not insights.empty else 0
strength_count = int((insights.Insight_Type == "Customer Strength").sum()) if not insights.empty else 0

st.markdown("""
<div class="hero">
  <h1>BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</h1>
  <p>PHÂN TÍCH ĐÁNH GIÁ NGÀNH MỸ PHẨM &nbsp;•&nbsp; CẢM XÚC &nbsp;•&nbsp; CHỦ ĐỀ &nbsp;•&nbsp; CUSTOMER INSIGHTS &nbsp;•&nbsp; HỖ TRỢ QUYẾT ĐỊNH</p>
</div>
""", unsafe_allow_html=True)

# compact filters: only meaningful controls; no sidebar or multi-page navigation
f1, f2, f3 = st.columns([1.2, 1.2, 2.2])
with f1:
    min_topic_n = st.selectbox("Ngưỡng số đánh giá / chủ đề", [10, 20, 30, 50], index=2)
with f2:
    topic_limit = st.selectbox("Số chủ đề hiển thị", [5, 8, 10, 15], index=1)
with f3:
    st.markdown('<div class="small-note" style="padding-top:30px">Bộ dữ liệu hiển thị: 18.534 đánh giá sau xử lý · BERTopic cấu hình 40 · Random Seed 2026</div>', unsafe_allow_html=True)

# KPI strip
k = st.columns(6, gap="small")
with k[0]: kpi("Tổng đánh giá ban đầu", intfmt(initial_total), NAVY, "Trước tiền xử lý")
with k[1]: kpi("Sau xử lý", intfmt(processed_total), BLUE, "Dữ liệu đưa vào mô hình")
with k[2]: kpi("Tích cực", pctfmt(initial_pct["Tích cực"]), GREEN, f'{intfmt(initial_counts["Tích cực"])} đánh giá ban đầu')
with k[3]: kpi("Tiêu cực", pctfmt(initial_pct["Tiêu cực"]), RED, f'{intfmt(initial_counts["Tiêu cực"])} đánh giá ban đầu')
with k[4]: kpi("Điểm đau", str(pain_count), "#BE4D4D", "Theo nhãn Customer Pain Point")
with k[5]: kpi("Điểm mạnh", str(strength_count), GREEN, "Theo nhãn Customer Strength")

# Derive chart datasets
sentiment_df = pd.DataFrame({"Cảm xúc": list(initial_counts.keys()), "Số đánh giá": list(initial_counts.values())})
top = top10.sort_values("Count", ascending=False).head(topic_limit).copy() if not top10.empty else pd.DataFrame()
if not top.empty:
    top["Nhãn"] = top["Name"].map(tidy_topic)
    top = top.sort_values("Count", ascending=True)

pain = insights[insights.Total >= min_topic_n].sort_values("Negative_Rate", ascending=False).head(5).copy() if not insights.empty else pd.DataFrame()
if not pain.empty: pain["Nhãn"] = pain.topic_name.map(tidy_topic)

strength = insights[insights.Total >= min_topic_n].sort_values("Positive_Rate", ascending=False).head(5).copy() if not insights.empty else pd.DataFrame()
if not strength.empty: strength["Nhãn"] = strength.topic_name.map(tidy_topic)

topic_plot = topics.sort_values("Total", ascending=False).head(topic_limit).copy() if not topics.empty else pd.DataFrame()
if not topic_plot.empty:
    topic_plot["Nhãn"] = topic_plot.topic_name.map(tidy_topic)
    topic_plot = topic_plot.sort_values("Total", ascending=True)

# brand aggregation with minimum denominator to avoid over-interpreting tiny samples
brand_plot = pd.DataFrame()
if not brand_topic.empty:
    brand_plot = brand_topic.groupby("brand", as_index=False).agg(
        Total=("Total","sum"), Negative=("Negative","sum"),
        Neutral=("Neutral","sum"), Positive=("Positive","sum")
    )
    brand_plot = brand_plot[brand_plot.Total >= min_topic_n].copy()
    brand_plot["Negative_Rate"] = brand_plot.Negative / brand_plot.Total * 100
    brand_plot = brand_plot.sort_values("Negative_Rate", ascending=False).head(5)
    brand_plot = brand_plot.sort_values("Negative_Rate", ascending=True)

# Row 1: sentiment donut, top themes, pain points
r1 = st.columns(3, gap="small")
with r1[0]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_title("Cơ cấu cảm xúc khách hàng", "Phân bố nhãn trong tập dữ liệu ban đầu (N = 40.324)")
    fig = px.pie(sentiment_df, names="Cảm xúc", values="Số đánh giá", hole=.56,
                 color="Cảm xúc", color_discrete_map=PALETTE)
    fig.update_traces(texttemplate="%{percent:.1%}", textposition="inside",
                      marker=dict(line=dict(color="white", width=2)))
    fig.update_layout(height=315, margin=dict(l=5,r=5,t=5,b=28), legend=dict(orientation="h",y=-.12,x=.5,xanchor="center"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    st.markdown('</div>', unsafe_allow_html=True)
with r1[1]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_title(f"{topic_limit} chủ đề có nhiều đánh giá nhất", "Số lượng đánh giá được gán vào từng chủ đề")
    if not top.empty:
        fig=px.bar(top,x="Count",y="Nhãn",orientation="h",text="Count",color_discrete_sequence=[BLUE])
        fig.update_traces(texttemplate="%{text:,.0f}",textposition="outside",cliponaxis=False)
        fig.update_layout(height=315,margin=dict(l=5,r=32,t=5,b=25),xaxis_title="Số đánh giá",yaxis_title="",showlegend=False)
        st.plotly_chart(style_fig(fig,315,False),use_container_width=True,config={"displayModeBar":False})
    else: st.info("Chưa có dữ liệu chủ đề.")
    st.markdown('</div>', unsafe_allow_html=True)
with r1[2]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_title("Chủ đề có tỷ lệ tiêu cực cao", f"Top 5 chủ đề · chỉ xét chủ đề có ít nhất {min_topic_n} đánh giá")
    if not pain.empty:
        pain["Nhãn hiển thị"] = pain["Nhãn"] + " (n=" + pain.Total.astype(int).astype(str) + ")"
        fig=px.bar(pain,x="Negative_Rate",y="Nhãn hiển thị",orientation="h",text="Negative_Rate",color_discrete_sequence=[RED])
        fig.update_traces(texttemplate="%{text:.1f}%",textposition="outside",cliponaxis=False)
        fig.update_layout(height=315,margin=dict(l=5,r=35,t=5,b=25),xaxis_title="Tỷ lệ tiêu cực (%)",yaxis_title="",showlegend=False)
        st.plotly_chart(style_fig(fig,315,False),use_container_width=True,config={"displayModeBar":False})
    else: st.info("Không có chủ đề đạt ngưỡng lọc.")
    st.markdown('</div>', unsafe_allow_html=True)

# Row 2: strengths, sentiment by topic, brands
r2 = st.columns(3, gap="small")
with r2[0]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_title("Điểm mạnh nổi bật", f"Top 5 chủ đề có tỷ lệ tích cực cao · n ≥ {min_topic_n}")
    if not strength.empty:
        strength["Nhãn hiển thị"] = strength["Nhãn"] + " (n=" + strength.Total.astype(int).astype(str) + ")"
        fig=px.bar(strength,x="Positive_Rate",y="Nhãn hiển thị",orientation="h",text="Positive_Rate",color_discrete_sequence=[GREEN])
        fig.update_traces(texttemplate="%{text:.1f}%",textposition="outside",cliponaxis=False)
        fig.update_layout(height=315,margin=dict(l=5,r=35,t=5,b=25),xaxis_title="Tỷ lệ tích cực (%)",yaxis_title="",showlegend=False)
        st.plotly_chart(style_fig(fig,315,False),use_container_width=True,config={"displayModeBar":False})
    else: st.info("Không có chủ đề đạt ngưỡng lọc.")
    st.markdown('</div>', unsafe_allow_html=True)
with r2[1]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_title("Cơ cấu cảm xúc trong từng chủ đề", f"Top {topic_limit} chủ đề theo quy mô đánh giá")
    if not topic_plot.empty:
        m=topic_plot.melt(id_vars=["Nhãn"],value_vars=["Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"],var_name="Cảm xúc",value_name="Tỷ lệ")
        m["Cảm xúc"]=m["Cảm xúc"].map({"Tiêu cực_Rate":"Tiêu cực","Trung lập_Rate":"Trung lập","Tích cực_Rate":"Tích cực"})
        fig=px.bar(m,x="Tỷ lệ",y="Nhãn",color="Cảm xúc",orientation="h",color_discrete_map=PALETTE)
        fig.update_layout(barmode="stack",height=315,margin=dict(l=5,r=8,t=5,b=25),xaxis_title="Tỷ lệ (%)",yaxis_title="",legend=dict(orientation="h",y=-.22,x=.5,xanchor="center"))
        st.plotly_chart(style_fig(fig,315,True),use_container_width=True,config={"displayModeBar":False})
    else: st.info("Chưa có bảng Topic × Sentiment.")
    st.markdown('</div>', unsafe_allow_html=True)
with r2[2]:
    st.markdown('<div class="chart-panel">', unsafe_allow_html=True)
    panel_title("Thương hiệu có tỷ lệ tiêu cực cao", f"Top 5 thương hiệu · tổng số đánh giá ≥ {min_topic_n}")
    if not brand_plot.empty:
        fig=px.bar(brand_plot,x="Negative_Rate",y="brand",orientation="h",text="Negative_Rate",color_discrete_sequence=[RED])
        fig.update_traces(texttemplate="%{text:.1f}%",textposition="outside",cliponaxis=False)
        fig.update_layout(height=315,margin=dict(l=5,r=35,t=5,b=25),xaxis_title="Tỷ lệ tiêu cực (%)",yaxis_title="",showlegend=False)
        st.plotly_chart(style_fig(fig,315,False),use_container_width=True,config={"displayModeBar":False})
    else: st.info("Không có thương hiệu đạt ngưỡng số lượng.")
    st.markdown('</div>', unsafe_allow_html=True)

# Lower dashboard detail: BERT performance and matrices
st.markdown('<div class="panel-title">ĐÁNH GIÁ MÔ HÌNH PHÂN LOẠI CẢM XÚC BERT</div>', unsafe_allow_html=True)
report=bert.get("Classification_Report",pd.DataFrame())
cm=bert.get("Confusion_Matrix",pd.DataFrame())
ncm=bert.get("Normalized_CM",pd.DataFrame())
per=bert.get("Per_Class_Metrics",pd.DataFrame())
if not report.empty:
    macro=report[report.iloc[:,0].eq("macro avg")]
    weighted=report[report.iloc[:,0].eq("weighted avg")]
    acc=report[report.iloc[:,0].eq("accuracy")]
    metric_cols=st.columns(4)
    vals=[
        ("Accuracy",float(acc.iloc[0]["precision"])*100 if not acc.empty else None,BLUE),
        ("Macro F1",float(macro.iloc[0]["f1-score"])*100 if not macro.empty else None,GREEN),
        ("Weighted F1",float(weighted.iloc[0]["f1-score"])*100 if not weighted.empty else None,NAVY),
        ("Test samples",int(report.loc[report.iloc[:,0].eq("weighted avg"),"support"].iloc[0]) if not weighted.empty else None,YELLOW)
    ]
    for col,(lab,val,colr) in zip(metric_cols,vals):
        with col:
            kpi(lab, pctfmt(val) if lab!="Test samples" else intfmt(val), colr, "Tập kiểm tra")
c1,c2,c3=st.columns([1,1,1.15],gap="small")
with c1:
    if not cm.empty:
        z=cm.iloc[:,1:4].values
        fig=px.imshow(z,x=["Negative","Neutral","Positive"],y=cm.iloc[:,0].astype(str),
                      text_auto=True,color_continuous_scale="Blues",
                      labels={"x":"Nhãn dự đoán","y":"Nhãn thực tế","color":"Số mẫu"})
        fig.update_layout(title="Confusion Matrix",height=330,margin=dict(l=5,r=5,t=45,b=5))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
with c2:
    if not ncm.empty:
        z=ncm.iloc[:,1:4].values
        fig=px.imshow(z,x=["Negative","Neutral","Positive"],y=ncm.iloc[:,0].astype(str),
                      text_auto=".1f",color_continuous_scale="YlGnBu",zmin=0,zmax=100,
                      labels={"x":"Nhãn dự đoán","y":"Nhãn thực tế","color":"Tỷ lệ (%)"})
        fig.update_layout(title="Normalized Confusion Matrix (%)",height=330,margin=dict(l=5,r=5,t=45,b=5))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
with c3:
    if not per.empty:
        q=per.copy()
        q=q.rename(columns={"Class":"Lớp","Precision":"Precision","Recall":"Recall","F1-score":"F1-score","Support":"Số mẫu"})
        st.markdown("**Hiệu suất theo lớp**")
        for col in ["Precision","Recall","F1-score"]:
            q[col]=q[col].map(lambda v:pctfmt(float(v)*100,1))
        st.dataframe(q,hide_index=True,use_container_width=True,height=220)
        st.caption("Lớp trung lập có F1 thấp hơn hai lớp còn lại; cần lưu ý khi diễn giải kết quả.")

# Customer insight detail, not a separate page
st.markdown('<div class="panel-title">CHI TIẾT CUSTOMER INSIGHTS</div>', unsafe_allow_html=True)
if not insights.empty:
    show=insights.copy()
    show["Chủ đề"]=show.topic_name.map(tidy_topic)
    show=show.rename(columns={"Total":"Số đánh giá","Negative_Rate":"Tiêu cực (%)","Neutral_Rate":"Trung lập (%)","Positive_Rate":"Tích cực (%)","Insight_Type":"Phân loại insight","Interpretation":"Diễn giải"})
    keep=["topic_id","Chủ đề","Số đánh giá","Tiêu cực (%)","Trung lập (%)","Tích cực (%)","Phân loại insight","Diễn giải"]
    keep=[c for c in keep if c in show.columns]
    st.dataframe(show[keep].sort_values("Số đánh giá",ascending=False),hide_index=True,use_container_width=True,height=360)

if not reviews.empty:
    with st.expander("Xem đánh giá đại diện theo chủ đề"):
        opts=sorted(reviews.topic_id.dropna().unique().tolist())
        chosen=st.selectbox("Chọn Topic ID",opts,key="review_topic")
        for _,r in reviews[reviews.topic_id.eq(chosen)].head(6).iterrows():
            st.markdown(f"**{r.get('Sentiment','')} · {r.get('brand','')} · {r.get('item_reviewed','')}**")
            st.write(r.get("text",""))

st.caption("Nguồn: các tệp kết quả nghiên cứu đã cung cấp. Phân bố cảm xúc ban đầu lấy từ biểu đồ dữ liệu gốc (N=40.324); kết quả chủ đề và Customer Insights lấy từ bộ BERTopic config 40, seed 2026. Tỷ lệ theo thương hiệu/chủ đề chỉ hiển thị khi đạt ngưỡng mẫu đã chọn.")

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. CẤU HÌNH GIAO DIỆN
# ==========================================

COLORS = {
    "Positive": "#63A47D",
    "Negative": "#D9534F",
    "Neutral": "#E8BD4F"
}

SENTIMENT_ORDER = ["Negative", "Neutral", "Positive"]

st.set_page_config(
    page_title="Customer Insights Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# 2. HÀM TÌM TÊN CỘT TỰ ĐỘNG
# ==========================================

def find_column(df, candidates):
    lookup = {str(c).lower().strip(): c for c in df.columns}

    for candidate in candidates:
        if candidate.lower() in lookup:
            return lookup[candidate.lower()]

    return None


def normalize_sentiment(value):
    if pd.isna(value):
        return None

    value = str(value).strip().lower()

    mapping = {
        "positive": "Positive",
        "tích cực": "Positive",
        "pos": "Positive",
        "negative": "Negative",
        "tiêu cực": "Negative",
        "neg": "Negative",
        "neutral": "Neutral",
        "trung lập": "Neutral",
        "neu": "Neutral"
    }

    return mapping.get(value)


# ==========================================
# 3. CHUẨN BỊ DỮ LIỆU
# ==========================================

def prepare_data(df):

    df = df.copy()

    sentiment_col = find_column(
        df,
        ["sentiment", "label", "predicted_sentiment",
         "sentiment_label", "emotion"]
    )

    topic_col = find_column(
        df,
        ["topic_name", "topic_label", "topic",
         "topic_id", "topic_representation"]
    )

    brand_col = find_column(
        df,
        ["brand", "product_brand", "brand_name"]
    )

    if sentiment_col is None:
        st.error("Không tìm thấy cột cảm xúc trong dữ liệu.")
        return None

    df["sentiment_clean"] = df[sentiment_col].apply(
        normalize_sentiment
    )

    df = df.dropna(subset=["sentiment_clean"])

    if topic_col is not None:
        df["topic_clean"] = df[topic_col].astype(str)

        # Loại bỏ Topic -1 (nếu đây là kết quả BERTopic)
        df.loc[
            df["topic_clean"].str.strip() == "-1",
            "topic_clean"
        ] = None

    if brand_col is not None:
        df["brand_clean"] = df[brand_col].astype(str)

    return df


# ==========================================
# 4. BIỂU ĐỒ 1: CƠ CẤU CẢM XÚC
# ==========================================

def chart_sentiment(df):

    counts = (
        df["sentiment_clean"]
        .value_counts()
        .reindex(SENTIMENT_ORDER, fill_value=0)
        .reset_index()
    )

    counts.columns = ["Sentiment", "Count"]

    fig = px.pie(
        counts,
        names="Sentiment",
        values="Count",
        hole=0.55,
        color="Sentiment",
        color_discrete_map=COLORS
    )

    fig.update_traces(
        textposition="inside",
        texttemplate="%{percent:.1%}",
        hovertemplate="%{label}: %{value:,}<extra></extra>"
    )

    fig.update_layout(
        showlegend=True,
        margin=dict(l=10, r=10, t=10, b=10),
        height=330
    )

    return fig


# ==========================================
# 5. BIỂU ĐỒ 2: TOP 8 CHỦ ĐỀ NHIỀU ĐÁNH GIÁ
# ==========================================

def chart_top_topics(df, top_n=8):

    if "topic_clean" not in df.columns:
        return None

    data = df.dropna(subset=["topic_clean"])

    result = (
        data.groupby("topic_clean")
        .size()
        .reset_index(name="Review_Count")
        .sort_values("Review_Count", ascending=False)
        .head(top_n)
    )

    if result.empty:
        return None

    fig = px.bar(
        result.sort_values("Review_Count"),
        x="Review_Count",
        y="topic_clean",
        orientation="h",
        text="Review_Count",
        color_discrete_sequence=["#24476B"]
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Số lượng đánh giá",
        yaxis_title="Chủ đề",
        height=350,
        showlegend=False
    )

    return fig


# ==========================================
# 6. BIỂU ĐỒ 3: TOP CHỦ ĐỀ CÓ TỶ LỆ TIÊU CỰC CAO
# ==========================================

def chart_negative_topics(df, min_reviews=30, top_n=5):

    if "topic_clean" not in df.columns:
        return None

    data = df.dropna(subset=["topic_clean"])

    summary = (
        data.groupby("topic_clean")
        .agg(
            Total=("sentiment_clean", "size"),
            Negative=(
                "sentiment_clean",
                lambda x: (x == "Negative").sum()
            )
        )
        .reset_index()
    )

    summary = summary[summary["Total"] >= min_reviews]

    if summary.empty:
        return None

    summary["Negative_Rate"] = (
        summary["Negative"] / summary["Total"] * 100
    )

    summary = summary.sort_values(
        "Negative_Rate", ascending=False
    ).head(top_n)

    fig = px.bar(
        summary.sort_values("Negative_Rate"),
        x="Negative_Rate",
        y="topic_clean",
        orientation="h",
        text="Negative_Rate",
        color_discrete_sequence=["#D9534F"]
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Tỷ lệ tiêu cực (%)",
        yaxis_title="Chủ đề",
        height=350
    )

    return fig


# ==========================================
# 7. BIỂU ĐỒ 4: TOP CHỦ ĐỀ CÓ TỶ LỆ TÍCH CỰC CAO
# ==========================================

def chart_positive_topics(df, min_reviews=30, top_n=5):

    if "topic_clean" not in df.columns:
        return None

    data = df.dropna(subset=["topic_clean"])

    summary = (
        data.groupby("topic_clean")
        .agg(
            Total=("sentiment_clean", "size"),
            Positive=(
                "sentiment_clean",
                lambda x: (x == "Positive").sum()
            )
        )
        .reset_index()
    )

    summary = summary[summary["Total"] >= min_reviews]

    if summary.empty:
        return None

    summary["Positive_Rate"] = (
        summary["Positive"] / summary["Total"] * 100
    )

    summary = summary.sort_values(
        "Positive_Rate", ascending=False
    ).head(top_n)

    fig = px.bar(
        summary.sort_values("Positive_Rate"),
        x="Positive_Rate",
        y="topic_clean",
        orientation="h",
        text="Positive_Rate",
        color_discrete_sequence=["#63A47D"]
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Tỷ lệ tích cực (%)",
        yaxis_title="Chủ đề",
        height=350
    )

    return fig


# ==========================================
# 8. BIỂU ĐỒ 5: CẢM XÚC THEO TỪNG CHỦ ĐỀ
# ==========================================

def chart_topic_sentiment(df, top_n=8):

    if "topic_clean" not in df.columns:
        return None

    data = df.dropna(subset=["topic_clean"])

    top_topics = (
        data["topic_clean"]
        .value_counts()
        .head(top_n)
        .index
    )

    data = data[data["topic_clean"].isin(top_topics)]

    table = pd.crosstab(
        data["topic_clean"],
        data["sentiment_clean"],
        normalize="index"
    ) * 100

    table = table.reindex(
        columns=SENTIMENT_ORDER,
        fill_value=0
    )

    table = table.reset_index()

    fig = go.Figure()

    for sentiment in SENTIMENT_ORDER:

        fig.add_trace(
            go.Bar(
                name=sentiment,
                y=table["topic_clean"],
                x=table[sentiment],
                orientation="h",
                marker_color=COLORS[sentiment],
                hovertemplate=(
                    "%{y}<br>"
                    + sentiment
                    + ": %{x:.1f}%<extra></extra>"
                )
            )
        )

    fig.update_layout(
        barmode="stack",
        xaxis=dict(
            title="Tỷ lệ cảm xúc (%)",
            range=[0, 100]
        ),
        yaxis_title="Chủ đề",
        height=420,
        legend_title="Cảm xúc"
    )

    return fig


# ==========================================
# 9. BIỂU ĐỒ 6: THƯƠNG HIỆU CÓ TỶ LỆ TIÊU CỰC CAO
# ==========================================

def chart_negative_brands(df, min_reviews=30, top_n=5):

    if "brand_clean" not in df.columns:
        return None

    data = df.dropna(subset=["brand_clean"])

    summary = (
        data.groupby("brand_clean")
        .agg(
            Total=("sentiment_clean", "size"),
            Negative=(
                "sentiment_clean",
                lambda x: (x == "Negative").sum()
            )
        )
        .reset_index()
    )

    summary = summary[summary["Total"] >= min_reviews]

    if summary.empty:
        return None

    summary["Negative_Rate"] = (
        summary["Negative"] / summary["Total"] * 100
    )

    summary = summary.sort_values(
        "Negative_Rate", ascending=False
    ).head(top_n)

    fig = px.bar(
        summary.sort_values("Negative_Rate"),
        x="Negative_Rate",
        y="brand_clean",
        orientation="h",
        text="Negative_Rate",
        color_discrete_sequence=["#D9534F"]
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Tỷ lệ tiêu cực (%)",
        yaxis_title="Thương hiệu",
        height=350
    )

    return fig


# ==========================================
# 10. HIỂN THỊ DASHBOARD
# ==========================================

def show_chart(title, fig, empty_message):

    st.markdown(f"**{title}**")

    if fig is None:
        st.info(empty_message)
    else:
        st.plotly_chart(
            fig,
            use_container_width=True
        )


def render_dashboard(raw_df):

    df = prepare_data(raw_df)

    if df is None or df.empty:
        st.warning("Không có dữ liệu hợp lệ để trực quan hóa.")
        return

    # KPI
    total = len(df)

    sentiment_counts = (
        df["sentiment_clean"].value_counts(normalize=True) * 100
    )

    positive = sentiment_counts.get("Positive", 0)
    negative = sentiment_counts.get("Negative", 0)
    neutral = sentiment_counts.get("Neutral", 0)

    st.markdown("## BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Tổng đánh giá", f"{total:,}")
    k2.metric("Tích cực", f"{positive:.1f}%")
    k3.metric("Tiêu cực", f"{negative:.1f}%")
    k4.metric("Trung lập", f"{neutral:.1f}%")

    st.divider()

    # HÀNG 1
    c1, c2, c3 = st.columns(3)

    with c1:
        show_chart(
            "Cơ cấu cảm xúc khách hàng",
            chart_sentiment(df),
            "Chưa có dữ liệu cảm xúc."
        )

    with c2:
        show_chart(
            "Top 8 chủ đề có nhiều đánh giá nhất",
            chart_top_topics(df),
            "Chưa có dữ liệu chủ đề."
        )

    with c3:
        show_chart(
            "Chủ đề có tỷ lệ tiêu cực cao",
            chart_negative_topics(df),
            "Không có chủ đề đạt ngưỡng lọc."
        )

    st.divider()

    # HÀNG 2
    c4, c5, c6 = st.columns(3)

    with c4:
        show_chart(
            "Điểm mạnh nổi bật",
            chart_positive_topics(df),
            "Không có chủ đề đạt ngưỡng lọc."
        )

    with c5:
        show_chart(
            "Cơ cấu cảm xúc trong từng chủ đề",
            chart_topic_sentiment(df),
            "Chưa có dữ liệu Topic × Sentiment."
        )

    with c6:
        show_chart(
            "Thương hiệu có tỷ lệ tiêu cực cao",
            chart_negative_brands(df),
            "Chưa có dữ liệu thương hiệu."
        )
# Đọc dữ liệu đã tích hợp kết quả phân tích
df = pd.read_csv("data/customer_insights.csv")

# Hiển thị dashboard
render_dashboard(df)
