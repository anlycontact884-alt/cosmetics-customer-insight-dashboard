import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Customer Insights Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).parent
DATA = ROOT / "data"

NAVY = "#18365B"
BLUE = "#2D5F89"
GREEN = "#5AA477"
RED = "#D9534F"
YELLOW = "#E8B94F"
PALETTE = {"Tiêu cực": RED, "Trung lập": YELLOW, "Tích cực": GREEN}

@st.cache_data
def load_csv(name):
    p = DATA / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

@st.cache_data
def load_bert():
    p = DATA / "bert_evaluation.xlsx"
    if not p.exists():
        return {}
    x = pd.ExcelFile(p)
    return {s: pd.read_excel(p, sheet_name=s) for s in x.sheet_names}

insights = load_csv("customer_insights.csv")
directions = load_csv("marketing_directions.csv")
if not insights.empty and not directions.empty:
    direction_cols = [c for c in ["topic_id", "Marketing_Direction", "Decision_Status"] if c in directions.columns]
    if len(direction_cols) > 1:
        insights = insights.merge(directions[direction_cols].drop_duplicates("topic_id"), on="topic_id", how="left")
topic_sent = load_csv("topic_sentiment.csv")
top10 = load_csv("bertopic_top10_keywords.csv")
brand_topic = load_csv("brand_topic_sentiment.csv")
cat_topic = load_csv("topic_category_top10.csv")
product_topic = load_csv("topic_product_top10.csv")
reviews = load_csv("representative_reviews.csv")
bert = load_bert()

def fmt_int(x):
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:
        return "—"

def pct(x):
    try:
        return f"{float(x):.1f}%".replace(".", ",")
    except Exception:
        return "—"

def chart_layout(fig, height=360):
    fig.update_layout(
        height=height, margin=dict(l=12, r=12, t=42, b=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", color="#263445"),
        legend_title_text=""
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E9EDF2", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#E9EDF2", zeroline=False)
    return fig

def section_title(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)

def kpi(label, value, note=None, color=None):
    st.markdown(
        f"""<div style="background:#fff;border:1px solid #E4EAF0;border-top:4px solid {color or BLUE};
        border-radius:8px;padding:13px 15px;min-height:104px">
        <div style="font-size:12px;color:#667789;font-weight:650;text-transform:uppercase">{label}</div>
        <div style="font-size:29px;font-weight:750;color:#18365B;margin-top:7px">{value}</div>
        <div style="font-size:11px;color:#7B8794;margin-top:3px">{note or ""}</div></div>""",
        unsafe_allow_html=True
    )

# Header
st.markdown(
    f"""<div style="background:{NAVY};padding:20px 24px;border-radius:9px;color:white;margin-bottom:14px">
    <div style="font-size:25px;font-weight:800;letter-spacing:.3px">BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</div>
    <div style="font-size:12px;opacity:.88;margin-top:7px">
    PHÂN TÍCH ĐÁNH GIÁ NGÀNH MỸ PHẨM &nbsp;•&nbsp; CẢM XÚC &nbsp;•&nbsp; CHỦ ĐỀ &nbsp;•&nbsp; CUSTOMER INSIGHTS
    </div></div>""",
    unsafe_allow_html=True
)

with st.sidebar:
    st.markdown("## 📊 Customer Insights")
    page = st.radio(
        "Điều hướng",
        ["Tổng quan", "Dữ liệu nghiên cứu", "Đánh giá BERT", "Chủ đề BERTopic",
         "Phân tích tích hợp", "Customer Insights"],
        label_visibility="collapsed"
    )
    st.divider()
    st.caption("Cấu hình BERTopic được chọn: 40 chủ đề mục tiêu · Random Seed 2026")
    st.caption("Dashboard sử dụng các bảng kết quả đã xuất; không huấn luyện lại mô hình.")

# Derived totals for topic-assigned, non-outlier customer insights
if not topic_sent.empty:
    sentiment_totals = {
        "Tiêu cực": int(topic_sent["Tiêu cực"].sum()),
        "Trung lập": int(topic_sent["Trung lập"].sum()),
        "Tích cực": int(topic_sent["Tích cực"].sum())
    }
    insight_total = int(topic_sent["Total"].sum())
else:
    sentiment_totals = {"Tiêu cực": 0, "Trung lập": 0, "Tích cực": 0}
    insight_total = 0

# -------------------- OVERVIEW --------------------
if page == "Tổng quan":
    st.caption("Tổng hợp kết quả từ dữ liệu đầu vào, phân loại cảm xúc, mô hình hóa chủ đề và phân tích tích hợp.")
    a,b,c,d,e = st.columns(5)
    kpi("Tổng đánh giá sau xử lý", "18.534", "Tập dữ liệu đưa vào quy trình", NAVY)
    kpi("Đánh giá gán chủ đề", fmt_int(insight_total), "Không bao gồm Topic -1 theo kiểm định seed 2026", BLUE)
    kpi("Chủ đề có ý nghĩa", "39", "Cấu hình BERTopic mục tiêu 40", GREEN)
    kpi("Tỷ lệ tích cực ban đầu", "69,4%", "Tập dữ liệu ban đầu · 27.985 đánh giá", GREEN)
    kpi("Tỷ lệ tiêu cực ban đầu", "22,4%", "Tập dữ liệu ban đầu · 9.034 đánh giá", RED)

    left,right = st.columns([1,1.35], gap="medium")
    with left:
        section_title("Cơ cấu cảm xúc trong tập dữ liệu ban đầu")
        init = pd.DataFrame({"Cảm xúc":["Tiêu cực","Trung lập","Tích cực"],
                             "Số đánh giá":[9034,3305,27985],
                             "Tỷ lệ":[22.4,8.2,69.4]})
        fig = px.pie(init, names="Cảm xúc", values="Số đánh giá", hole=.58,
                     color="Cảm xúc", color_discrete_map=PALETTE)
        fig.update_traces(textinfo="percent", textposition="inside")
        st.plotly_chart(chart_layout(fig,350), use_container_width=True)
        st.caption("Tổng cộng 40.324 đánh giá trước bước chuẩn bị dữ liệu.")
    with right:
        section_title("10 chủ đề có số lượng đánh giá lớn nhất")
        if not top10.empty:
            t = top10.sort_values("Count", ascending=True)
            fig = px.bar(t, x="Count", y="Name", orientation="h",
                         text="Count", color_discrete_sequence=[BLUE])
            fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
            fig.update_layout(yaxis_title="", xaxis_title="Số đánh giá")
            st.plotly_chart(chart_layout(fig,350), use_container_width=True)
        else:
            st.info("Chưa có dữ liệu Top 10 chủ đề.")

    section_title("Cơ cấu cảm xúc trong các chủ đề được giữ lại")
    if insight_total:
        sentiment_df = pd.DataFrame({
            "Cảm xúc": list(sentiment_totals.keys()),
            "Số đánh giá": list(sentiment_totals.values())
        })
        sentiment_df["Tỷ lệ"] = sentiment_df["Số đánh giá"] / insight_total * 100
        cols = st.columns(3)
        for col, (_, r) in zip(cols, sentiment_df.iterrows()):
            with col:
                kpi(r["Cảm xúc"], pct(r["Tỷ lệ"]), f'{fmt_int(r["Số đánh giá"])} đánh giá',
                    PALETTE[r["Cảm xúc"]])
    st.info("Lưu ý: tỷ lệ cảm xúc 69,4% / 22,4% / 8,2% là phân bố nhãn của tập dữ liệu ban đầu. Các biểu đồ chủ đề sử dụng tập đánh giá được gán vào 39 chủ đề có ý nghĩa; Topic -1 được báo cáo riêng và không đưa vào Customer Insights.")

# -------------------- DATA --------------------
elif page == "Dữ liệu nghiên cứu":
    section_title("Quy mô và phạm vi dữ liệu")
    cols = st.columns(4)
    for col, lab, val, note in [
        (cols[0],"Tập dữ liệu ban đầu","40.324","Đánh giá"),
        (cols[1],"Sau xử lý","18.534","Đưa vào quy trình mô hình"),
        (cols[2],"Chủ đề có ý nghĩa","39","BERTopic config 40"),
        (cols[3],"Đánh giá Customer Insights",fmt_int(insight_total),"Không gồm Topic -1")
    ]:
        with col: kpi(lab,val,note)
    st.markdown("#### Phân bố nhãn cảm xúc ban đầu")
    init = pd.DataFrame({"Nhãn":["Tiêu cực","Trung lập","Tích cực"],
                         "Số lượng":[9034,3305,27985],
                         "Tỷ lệ (%)":[22.40,8.20,69.40]})
    st.dataframe(init, hide_index=True, use_container_width=True)
    st.markdown("#### Kiểm định cấu hình được chọn")
    st.write("Random Seed: **2026** · BERTopic Configuration: **40**")
    st.write("Theo file kiểm định seed 2026: 18.534 đánh giá được phân chủ đề; 5.897 đánh giá thuộc Topic -1 (31,82%); 12.637 đánh giá thuộc 39 chủ đề có ý nghĩa.")
    st.warning("Các tệp kết quả tải lên có một số phiên bản chạy khác nhau. Dashboard ưu tiên bộ kiểm định seed 2026 và các bảng tổng hợp khớp tổng 12.637 đánh giá; không sử dụng các file dataset gán chủ đề có số outlier khác để tính KPI.")
    st.markdown("#### Tóm tắt nhãn cảm xúc sau gán chủ đề")
    if insight_total:
        st.dataframe(pd.DataFrame({"Cảm xúc":sentiment_totals.keys(),
                                   "Số đánh giá":sentiment_totals.values()}),
                     hide_index=True,use_container_width=True)

# -------------------- BERT --------------------
elif page == "Đánh giá BERT":
    section_title("Đánh giá mô hình phân loại cảm xúc BERT",
                  "Các chỉ số được lấy từ workbook BERT_Detailed_Evaluation, tập Test.")
    if bert:
        report = bert.get("Classification_Report", pd.DataFrame())
        cm = bert.get("Confusion_Matrix", pd.DataFrame())
        ncm = bert.get("Normalized_CM", pd.DataFrame())
        per = bert.get("Per_Class_Metrics", pd.DataFrame())
        if not report.empty:
            class_rows = report[report.iloc[:,0].isin(["Negative","Neutral","Positive"])]
            acc_row = report[report.iloc[:,0].eq("accuracy")]
            macro_row = report[report.iloc[:,0].eq("macro avg")]
            weighted_row = report[report.iloc[:,0].eq("weighted avg")]
            accuracy = float(acc_row.iloc[0]["precision"]) if not acc_row.empty else None
            macro_f1 = float(macro_row.iloc[0]["f1-score"]) if not macro_row.empty else None
            weighted_f1 = float(weighted_row.iloc[0]["f1-score"]) if not weighted_row.empty else None
            a,b,c = st.columns(3)
            with a: kpi("Accuracy",pct(accuracy*100) if accuracy is not None else "—","Tập Test",GREEN)
            with b: kpi("Macro F1",pct(macro_f1*100) if macro_f1 is not None else "—","Trung bình F1 giữa 3 lớp",BLUE)
            with c: kpi("Weighted F1",pct(weighted_f1*100) if weighted_f1 is not None else "—","Có trọng số theo support",NAVY)
            st.markdown("#### Hiệu suất theo lớp cảm xúc")
            if not per.empty:
                show = per.rename(columns={"Class":"Lớp","Precision":"Precision","Recall":"Recall","F1-score":"F1-score","Support":"Số mẫu"})
                for col in ["Precision","Recall","F1-score"]:
                    if col in show: show[col] = (show[col]*100).round(2).astype(str)+"%"
                st.dataframe(show,hide_index=True,use_container_width=True)
        if not cm.empty:
            labels = cm.iloc[:,0].astype(str).tolist()
            z = cm.iloc[:,1:4].values
            left,right = st.columns(2)
            with left:
                st.markdown("#### Confusion Matrix")
                fig = px.imshow(z, x=["Negative","Neutral","Positive"], y=labels,
                                text_auto=True, color_continuous_scale="Blues",
                                labels=dict(x="Predicted Label",y="Actual Label",color="Số mẫu"))
                st.plotly_chart(chart_layout(fig,390),use_container_width=True)
            with right:
                st.markdown("#### Normalized Confusion Matrix (%)")
                if not ncm.empty:
                    nz=ncm.iloc[:,1:4].values
                    fig=px.imshow(nz,x=["Negative","Neutral","Positive"],y=labels,
                                  text_auto=".2f",color_continuous_scale="YlGnBu",
                                  zmin=0,zmax=100,
                                  labels=dict(x="Predicted Label",y="Actual Label",color="%"))
                    st.plotly_chart(chart_layout(fig,390),use_container_width=True)
        st.caption("Lưu ý kiểm soát chất lượng: file bert_test_evaluation_metrics.csv có các chỉ số không khớp ma trận nhầm lẫn và workbook đánh giá chi tiết; dashboard không sử dụng file CSV đó.")
    else:
        st.warning("Không tìm thấy workbook đánh giá BERT.")

# -------------------- TOPICS --------------------
elif page == "Chủ đề BERTopic":
    section_title("Kết quả mô hình hóa chủ đề BERTopic")
    if not topic_sent.empty:
        a,b,c=st.columns(3)
        with a: kpi("Chủ đề có ý nghĩa",str(topic_sent.topic_id.nunique()),"Cấu hình mục tiêu 40",GREEN)
        with b: kpi("Đánh giá thuộc chủ đề",fmt_int(topic_sent.Total.sum()),"Không gồm outlier",BLUE)
        with c: kpi("Chủ đề hiển thị",str(len(top10)),"Top 10 theo số lượng",NAVY)
        st.markdown("#### Top 10 chủ đề")
        if not top10.empty:
            t=top10.sort_values("Count",ascending=True)
            fig=px.bar(t,x="Count",y="Name",orientation="h",text="Count",
                       color_discrete_sequence=[BLUE])
            fig.update_traces(texttemplate="%{text:,.0f}",textposition="outside",cliponaxis=False)
            fig.update_layout(xaxis_title="Số đánh giá",yaxis_title="")
            st.plotly_chart(chart_layout(fig,440),use_container_width=True)
            show=top10.copy()
            if "Keywords_Vietnamese" in show:
                st.dataframe(show[["Rank","Topic","Count","Percentage","Name","Keywords_Vietnamese"]].rename(columns={"Keywords_Vietnamese":"Từ khóa trong file nguồn"}),
                             hide_index=True,use_container_width=True)
            else:
                st.dataframe(show,hide_index=True,use_container_width=True)
        st.markdown("#### Phân bố cảm xúc theo chủ đề")
        chosen=st.selectbox("Chọn chủ đề",topic_sent.sort_values("Total",ascending=False).topic_id.tolist(),
                            format_func=lambda x: topic_sent.loc[topic_sent.topic_id.eq(x),"topic_name"].iloc[0])
        row=topic_sent.loc[topic_sent.topic_id.eq(chosen)].iloc[0]
        vals=pd.DataFrame({"Cảm xúc":["Tiêu cực","Trung lập","Tích cực"],
                           "Số đánh giá":[row["Tiêu cực"],row["Trung lập"],row["Tích cực"]]})
        fig=px.bar(vals,x="Cảm xúc",y="Số đánh giá",color="Cảm xúc",
                   color_discrete_map=PALETTE,text="Số đánh giá")
        fig.update_layout(showlegend=False)
        st.plotly_chart(chart_layout(fig,300),use_container_width=True)
    else:
        st.warning("Thiếu bảng topic sentiment.")

# -------------------- INTEGRATED --------------------
elif page == "Phân tích tích hợp":
    section_title("Phân tích chủ đề kết hợp cảm xúc, thương hiệu, danh mục và sản phẩm")
    if not topic_sent.empty:
        st.markdown("#### Cảm xúc trong từng chủ đề")
        plot=topic_sent.copy()
        plot["topic_label"]=plot["topic_id"].astype(str)+" · "+plot["topic_name"].str.slice(0,34)
        melt=plot.melt(id_vars=["topic_label","Total"],
                       value_vars=["Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"],
                       var_name="Cảm xúc",value_name="Tỷ lệ")
        melt["Cảm xúc"]=melt["Cảm xúc"].map({"Tiêu cực_Rate":"Tiêu cực","Trung lập_Rate":"Trung lập","Tích cực_Rate":"Tích cực"})
        fig=px.bar(melt,x="Tỷ lệ",y="topic_label",color="Cảm xúc",orientation="h",
                   color_discrete_map=PALETTE)
        fig.update_layout(barmode="stack",xaxis_title="Tỷ lệ (%)",yaxis_title="",height=850)
        st.plotly_chart(chart_layout(fig,850),use_container_width=True)
    st.markdown("#### Thương hiệu × Chủ đề × Cảm xúc")
    if not brand_topic.empty:
        brands=sorted(brand_topic.brand.dropna().unique().tolist())
        selected=st.multiselect("Lọc thương hiệu",brands,default=[])
        view=brand_topic[brand_topic.brand.isin(selected)] if selected else brand_topic
        if not view.empty:
            view=view.copy()
            view["topic_label"]=view["topic_id"].astype(str)+" · "+view["topic_name"].str.slice(0,30)
            agg=view.groupby("brand",as_index=False)["Total"].sum().sort_values("Total",ascending=False).head(20)
            keep=agg.brand.tolist()
            view=view[view.brand.isin(keep)]
            fig=px.bar(view,x="Total",y="brand",color="Positive",
                       orientation="h",hover_data=["topic_name","Negative","Neutral","Positive"],
                       color_continuous_scale="Greens")
            fig.update_layout(yaxis_title="",xaxis_title="Số đánh giá",height=520)
            st.plotly_chart(chart_layout(fig,520),use_container_width=True)
            st.dataframe(view.sort_values("Total",ascending=False),hide_index=True,use_container_width=True)
    else:
        st.info("Không có bảng Brand × Topic × Sentiment.")
    st.warning("Kiểm định seed 2026 ghi nhận Key_Product chưa liên kết được ở 39/39 chủ đề; Key_Brand có dữ liệu ở 8/39 chủ đề và Key_Category ở 16/39 chủ đề. Vì vậy, các trường thiếu được để trống, không suy diễn hoặc tự gán sản phẩm.")

# -------------------- CUSTOMER INSIGHTS --------------------
elif page == "Customer Insights":
    section_title("Thấu hiểu khách hàng theo chủ đề",
                  "Tập trung vào điểm mạnh, điểm chưa hài lòng và các chủ đề cần theo dõi.")
    if not insights.empty:
        # filters
        c1,c2,c3=st.columns([1,1,1.4])
        types=sorted(insights.Insight_Type.dropna().unique().tolist())
        with c1:
            selected_type=st.selectbox("Nhóm insight",["Tất cả"]+types)
        with c2:
            min_n=st.number_input("Số đánh giá tối thiểu",min_value=0,max_value=int(insights.Total.max()),value=0,step=10)
        with c3:
            search=st.text_input("Tìm chủ đề / từ khóa")
        view=insights.copy()
        if selected_type!="Tất cả": view=view[view.Insight_Type.eq(selected_type)]
        view=view[view.Total>=min_n]
        if search:
            view=view[view.topic_name.str.contains(search,case=False,na=False)]
        a,b,c=st.columns(3)
        with a: kpi("Số chủ đề đang xem",str(len(view)),"Sau khi áp dụng bộ lọc",BLUE)
        with b: kpi("Tổng đánh giá",fmt_int(view.Total.sum()),"Trong các chủ đề đang xem",NAVY)
        with c: kpi("Chủ đề có tỷ lệ tiêu cực cao nhất",
                    str(view.loc[view.Negative_Rate.idxmax(),"topic_id"]) if not view.empty else "—",
                    "Topic ID trong tập đang lọc",RED)
        st.markdown("#### Bảng Customer Insights")
        cols=["topic_id","topic_name","Total","Negative_Rate","Neutral_Rate","Positive_Rate",
              "Insight_Type","Key_Product","Key_Category","Key_Brand","Interpretation","Marketing_Direction","Decision_Status"]
        cols=[x for x in cols if x in view.columns]
        st.dataframe(view[cols].sort_values("Total",ascending=False),hide_index=True,use_container_width=True)
        if not view.empty:
            st.markdown("#### So sánh tỷ lệ cảm xúc theo chủ đề")
            p=view.copy()
            p["label"]=p.topic_id.astype(str)+" · "+p.topic_name.str.slice(0,30)
            pm=p.melt(id_vars="label",value_vars=["Negative_Rate","Neutral_Rate","Positive_Rate"],
                      var_name="Cảm xúc",value_name="Tỷ lệ")
            pm["Cảm xúc"]=pm["Cảm xúc"].map({"Negative_Rate":"Tiêu cực","Neutral_Rate":"Trung lập","Positive_Rate":"Tích cực"})
            fig=px.bar(pm,x="Tỷ lệ",y="label",color="Cảm xúc",orientation="h",
                       color_discrete_map=PALETTE)
            fig.update_layout(barmode="stack",yaxis_title="",xaxis_title="Tỷ lệ (%)",
                              height=max(380,len(view)*26))
            st.plotly_chart(chart_layout(fig,max(380,len(view)*26)),use_container_width=True)
        st.markdown("#### Đánh giá đại diện theo chủ đề")
        if not reviews.empty:
            topic_options=sorted(reviews.topic_id.dropna().unique().tolist())
            topic_pick=st.selectbox("Chủ đề cần xem đánh giá",topic_options,
                                    format_func=lambda x: insights.loc[insights.topic_id.eq(x),"topic_name"].iloc[0]
                                    if insights.topic_id.eq(x).any() else f"Topic {x}")
            rv=reviews[reviews.topic_id.eq(topic_pick)]
            for _,r in rv.head(8).iterrows():
                with st.expander(f'{r.get("Sentiment","")} · {r.get("brand","")} · {r.get("item_reviewed","")}'):
                    st.write(r.get("text",""))
    else:
        st.warning("Không tìm thấy bảng Customer Insights.")

st.divider()
st.caption("Nguồn: các tệp kết quả nghiên cứu do người dùng cung cấp. Các số liệu được hiển thị theo đúng bảng nguồn; những trường liên kết thiếu không được tự suy diễn.")
