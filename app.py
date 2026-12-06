import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Cosmetics Customer Insight Dashboard", page_icon="📊", layout="wide")
DATA = Path(__file__).parent / "data"

@st.cache_data
def load_csv(name):
    p = DATA / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

def metric(label, value, delta=None):
    st.metric(label, value, delta)

def fmt(n):
    return f"{int(n):,}".replace(",", ".")

def bar_sentiment(df, sentiment_col="Sentiment", count_col="Count", title="Phân bố cảm xúc"):
    if df.empty: return
    fig = px.bar(df, x=sentiment_col, y=count_col, text=count_col, color=sentiment_col,
                 color_discrete_map={"Tích cực":"#16A34A","Tiêu cực":"#DC5252","Trung lập":"#E5A32A"},
                 title=title)
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(showlegend=False, yaxis_title="Số đánh giá", xaxis_title="", margin=dict(t=65,b=20))
    st.plotly_chart(fig, use_container_width=True)

st.title("📊 Cosmetics Customer Insight Dashboard")
st.caption("Phân tích đánh giá khách hàng ngành mỹ phẩm | Quy trình: Dữ liệu → Tiền xử lý → BERT → BERTopic → Phân tích tích hợp → Customer Insights → Marketing")
pages = [
    "01. Tổng quan quy trình", "02. Chọn & chuẩn bị dữ liệu", "03. Phân loại cảm xúc – BERT",
    "04. Mô hình hóa chủ đề – BERTopic", "05. Phân tích tích hợp", "06. Thấu hiểu khách hàng",
    "07. Hỗ trợ quyết định Marketing", "08. Kiểm tra nhất quán dữ liệu"
]
page = st.sidebar.radio("Điều hướng theo quy trình nghiên cứu", pages)
st.sidebar.markdown("---")
st.sidebar.caption("Dữ liệu được đóng gói trong thư mục data/. Các số liệu có nguồn khác nhau được ghi chú riêng.")

# Load sources
initial = load_csv("initial_sentiment_distribution.csv")
funnel = load_csv("preprocessing_funnel.csv")
final = load_csv("final_dataset_with_topics.csv")
topic_sent = load_csv("topic_sentiment.csv")
topic_cat = load_csv("topic_category.csv")
topic_prod = load_csv("topic_product.csv")
brand = load_csv("brand_topic_sentiment.csv")
insights = load_csv("customer_insights.csv")
marketing = load_csv("marketing_decision_support.csv")
topic_info = load_csv("bertopic_topic_info.csv")
reps = load_csv("representative_reviews.csv")
structure = load_csv("topic_structure_evaluation.csv")
bert_report = load_csv("bert_classification_report.csv")
cm = load_csv("bert_confusion_matrix.csv")
ncm = load_csv("bert_normalized_confusion_matrix.csv")
perclass = load_csv("bert_per_class_metrics.csv")

if page == pages[0]:
    st.subheader("Toàn cảnh nghiên cứu")
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric("Đánh giá ban đầu", "40.324")
    with c2: metric("Mẫu cuối cùng", "18.534")
    with c3: metric("Mô hình cảm xúc", "BERT")
    with c4: metric("Chủ đề có ý nghĩa", "39")
    st.markdown("### Quy trình phân tích")
    steps = [
        ("1. Chọn dữ liệu","40.324 đánh giá khách hàng"),
        ("2. Chuẩn bị dữ liệu","Tích hợp · làm sạch · chuẩn hóa · gán nhãn"),
        ("3. Phân loại cảm xúc","So sánh NB / SVM / RF / BERT"),
        ("4. Mô hình hóa chủ đề","BERTopic · cấu hình mục tiêu 40 → 39 chủ đề"),
        ("5. Phân tích tích hợp","Topic × Sentiment × Product × Category × Brand"),
        ("6. Thấu hiểu khách hàng","Điểm mạnh · vấn đề · chủ đề cần theo dõi"),
        ("7. Hỗ trợ Marketing","Ưu tiên vấn đề · định hướng hành động · KPI"),
    ]
    for i,(h,d) in enumerate(steps):
        st.markdown(f"**{h}**  \n{d}")
        if i < len(steps)-1: st.markdown("↓")
    st.markdown("### Những con số nổi bật")
    st.info("18.534 đánh giá sau tiền xử lý · 89,46% Accuracy của BERT · 39 chủ đề BERTopic · 4 chủ đề vấn đề khách hàng · 26 chủ đề điểm mạnh")
    if not initial.empty:
        st.markdown("### Phân bố cảm xúc trên dữ liệu ban đầu")
        bar_sentiment(initial)
    st.caption("Lưu ý: các chỉ số ở từng giai đoạn có mẫu số khác nhau; xem ghi chú ở trang Kiểm tra nhất quán dữ liệu.")

elif page == pages[1]:
    st.subheader("02. Chọn và chuẩn bị dữ liệu")
    a,b,c = st.columns(3)
    with a: metric("Dữ liệu ban đầu","40.324")
    with b: metric("Dữ liệu sau làm sạch","18.754")
    with c: metric("Dữ liệu cuối cùng","18.534")
    st.markdown("### Quy mô dữ liệu qua các bước")
    if not funnel.empty:
        f=funnel.copy()
        fig=px.funnel(f,x="Records",y="Step",title="Funnel tiền xử lý dữ liệu",text="Records")
        fig.update_traces(texttemplate="%{x:,.0f}")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown("### Tỷ lệ cảm xúc: ban đầu và sau tiền xử lý")
    col1,col2=st.columns(2)
    with col1:
        st.markdown("**Tập dữ liệu ban đầu – 40.324 đánh giá**")
        bar_sentiment(initial)
    with col2:
        if not final.empty:
            counts=final["Sentiment"].value_counts().rename_axis("Sentiment").reset_index(name="Count")
            st.markdown("**Tập dữ liệu cuối – 18.534 đánh giá**")
            bar_sentiment(counts)
    st.markdown("### Kiểm tra dữ liệu cuối")
    if not final.empty:
        st.write(f"Số dòng: **{fmt(len(final))}**")
        st.dataframe(final[["review_id","rating_value","brand","category","Sentiment","topic_id","topic_name"]].head(20),use_container_width=True)
    st.caption("Biểu đồ phân bố ban đầu sử dụng số liệu từ hình kết quả người dùng cung cấp; phân bố cuối lấy từ final_dataset_with_topics.csv.")

elif page == pages[2]:
    st.subheader("03. Phân loại cảm xúc bằng BERT")
    if not bert_report.empty:
        acc=float(bert_report.loc[bert_report["Class"]=="accuracy","precision"].iloc[0])
        macro=bert_report[bert_report["Class"]=="macro avg"].iloc[0]
        weighted=bert_report[bert_report["Class"]=="weighted avg"].iloc[0]
        a,b,c=st.columns(3)
        with a: metric("Accuracy",f"{acc:.2%}")
        with b: metric("Macro-F1",f"{float(macro['f1-score']):.2%}")
        with c: metric("Weighted-F1",f"{float(weighted['f1-score']):.2%}")
        st.markdown("### Classification report")
        show=bert_report.copy()
        st.dataframe(show,use_container_width=True,hide_index=True)
    left,right=st.columns(2)
    with left:
        st.markdown("### Confusion Matrix – số lượng")
        if not cm.empty:
            mat=cm.set_index("Actual")
            fig=px.imshow(mat,text_auto=True,aspect="auto",color_continuous_scale="Blues",
                          labels=dict(x="Nhãn dự đoán",y="Nhãn thực tế",color="Số mẫu"))
            st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("### Confusion Matrix – chuẩn hóa (%)")
        if not ncm.empty:
            mat=ncm.set_index("Actual")
            fig=px.imshow(mat,text_auto=".2f",aspect="auto",color_continuous_scale="YlGnBu",
                          labels=dict(x="Nhãn dự đoán",y="Nhãn thực tế",color="Tỷ lệ (%)"))
            st.plotly_chart(fig,use_container_width=True)
    if not perclass.empty:
        st.markdown("### Hiệu suất theo từng lớp cảm xúc")
        melt=perclass.melt(id_vars="Class",value_vars=["Precision","Recall","F1-score"],var_name="Metric",value_name="Score")
        fig=px.bar(melt,x="Class",y="Score",color="Metric",barmode="group",text_auto=".1%")
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig,use_container_width=True)
    st.warning("Macro-F1 chính thức theo workbook BERT_Detailed_Evaluation.xlsx là 74,29%. Không dùng bert_test_evaluation_metrics.csv vì file này không khớp workbook.")

elif page == pages[3]:
    st.subheader("04. Mô hình hóa chủ đề bằng BERTopic")
    if not structure.empty:
        selected=structure[structure["actual_topics"]==39]
        row=selected.iloc[0] if not selected.empty else structure.iloc[0]
        a,b,c,d=st.columns(4)
        with a: metric("Số chủ đề thực tế",fmt(row["actual_topics"]))
        with b: metric("Coherence (C_V)",f'{row["coherence_cv"]:.4f}')
        with c: metric("Topic Diversity",f'{row["topic_diversity"]:.4f}')
        with d: metric("Outlier rate (bảng cấu hình)",f'{row["outlier_rate"]:.2f}%')
        st.markdown("### So sánh cấu hình 30 / 40 / 50")
        st.dataframe(structure,use_container_width=True,hide_index=True)
        fig=px.bar(structure,x="target_topics",y=["coherence_cv","topic_diversity"],barmode="group",
                   labels={"target_topics":"Số chủ đề mục tiêu","value":"Điểm","variable":"Chỉ số"})
        st.plotly_chart(fig,use_container_width=True)
    if not topic_info.empty:
        topics=topic_info[topic_info["Topic"]!=-1].copy()
        topics=topics.sort_values("Count",ascending=False)
        st.markdown("### Quy mô 39 chủ đề")
        fig=px.bar(topics.sort_values("Count"),x="Count",y="Name",orientation="h",
                   labels={"Count":"Số đánh giá","Name":"Chủ đề"})
        fig.update_layout(height=850)
        st.plotly_chart(fig,use_container_width=True)
        st.markdown("### Top 10 chủ đề")
        st.dataframe(topics.head(10)[["Topic","Count","Name","Representation"]],use_container_width=True,hide_index=True)
    st.caption("Số liệu cấu hình được lấy từ topic_structure_evaluation_FINAL(3).csv; bảng chủ đề lấy từ bertopic_final_topic_info.csv.")

elif page == pages[4]:
    st.subheader("05. Phân tích tích hợp")
    if not topic_sent.empty:
        st.markdown("### Chủ đề × Cảm xúc")
        t=topic_sent.copy()
        filt=st.selectbox("Lọc chủ đề",["Tất cả"]+t["topic_name"].astype(str).tolist())
        if filt!="Tất cả": t=t[t["topic_name"]==filt]
        cols=[c for c in ["Tiêu cực","Trung lập","Tích cực"] if c in t.columns]
        if len(t)>1:
            long=t.melt(id_vars=["topic_name"],value_vars=cols,var_name="Cảm xúc",value_name="Số đánh giá")
            fig=px.bar(long,x="topic_name",y="Số đánh giá",color="Cảm xúc",barmode="stack",
                       color_discrete_map={"Tích cực":"#16A34A","Tiêu cực":"#DC5252","Trung lập":"#E5A32A"})
            fig.update_layout(xaxis_tickangle=-55,height=650)
            st.plotly_chart(fig,use_container_width=True)
        st.dataframe(t,use_container_width=True,hide_index=True)
    col1,col2=st.columns(2)
    with col1:
        st.markdown("### Chủ đề × Danh mục")
        if not topic_cat.empty:
            cats=topic_cat.sort_values("Review_Count",ascending=False).head(30)
            fig=px.treemap(cats,path=["topic_name","category"],values="Review_Count",
                           color="Review_Count",color_continuous_scale="Blues")
            st.plotly_chart(fig,use_container_width=True)
    with col2:
        st.markdown("### Chủ đề × Sản phẩm")
        if not topic_prod.empty:
            prods=topic_prod.sort_values("Review_Count",ascending=False).head(25)
            fig=px.bar(prods.sort_values("Review_Count"),x="Review_Count",y="name",orientation="h",
                       color="topic_name",labels={"name":"Sản phẩm","Review_Count":"Số đánh giá"})
            fig.update_layout(height=650)
            st.plotly_chart(fig,use_container_width=True)
    st.markdown("### Thương hiệu × Chủ đề × Cảm xúc")
    if not brand.empty:
        brands=sorted(brand["brand"].dropna().astype(str).unique())
        bsel=st.selectbox("Chọn thương hiệu",["Tất cả"]+brands)
        bd=brand if bsel=="Tất cả" else brand[brand["brand"]==bsel]
        if bsel=="Tất cả":
            bd=bd.groupby("brand",as_index=False)[["Negative","Neutral","Positive","Total"]].sum().sort_values("Total",ascending=False).head(20)
        long=bd.melt(id_vars=["brand"],value_vars=["Negative","Neutral","Positive"],var_name="Sentiment",value_name="Reviews")
        fig=px.bar(long,x="brand",y="Reviews",color="Sentiment",barmode="stack")
        fig.update_layout(xaxis_tickangle=-45,height=520)
        st.plotly_chart(fig,use_container_width=True)

elif page == pages[5]:
    st.subheader("06. Thấu hiểu khách hàng")
    if not insights.empty:
        summary=insights.groupby("Insight_Type").agg(Topics=("topic_id","count"),Reviews=("Total","sum")).reset_index()
        a,b,c=st.columns(3)
        for col,kind in zip([a,b,c],["Customer Pain Point","Customer Strength","Mixed / Monitor"]):
            r=summary[summary["Insight_Type"]==kind]
            with col:
                if not r.empty: metric(kind,fmt(r.iloc[0]["Topics"])+" chủ đề",fmt(r.iloc[0]["Reviews"])+" đánh giá")
        fig=px.pie(summary,names="Insight_Type",values="Reviews",hole=.55,
                   color="Insight_Type",color_discrete_map={"Customer Pain Point":"#DC5252","Customer Strength":"#16A34A","Mixed / Monitor":"#E5A32A"})
        st.plotly_chart(fig,use_container_width=True)
        st.markdown("### Danh sách insight theo mức độ")
        order=["Customer Pain Point","Mixed / Monitor","Customer Strength"]
        sel=st.selectbox("Nhóm insight",order)
        subset=insights[insights["Insight_Type"]==sel].sort_values("Negative_Rate",ascending=False)
        st.dataframe(subset,use_container_width=True,hide_index=True)
        st.markdown("### Bản đồ tỷ lệ cảm xúc theo chủ đề")
        fig=px.scatter(insights,x="Negative_Rate",y="Positive_Rate",size="Total",color="Insight_Type",
                       hover_name="topic_name",hover_data=["Total","Negative","Neutral","Positive"],
                       color_discrete_map={"Customer Pain Point":"#DC5252","Customer Strength":"#16A34A","Mixed / Monitor":"#E5A32A"})
        fig.update_layout(xaxis_title="Tỷ lệ tiêu cực (%)",yaxis_title="Tỷ lệ tích cực (%)")
        st.plotly_chart(fig,use_container_width=True)

elif page == pages[6]:
    st.subheader("07. Hỗ trợ quyết định Marketing")
    if not marketing.empty:
        pain=marketing[marketing["Insight_Type"]=="Customer Pain Point"].sort_values("Negative_Rate",ascending=False)
        strength=marketing[marketing["Insight_Type"]=="Customer Strength"].sort_values("Positive_Rate",ascending=False)
        a,b=st.columns(2)
        with a:
            st.markdown("### Vấn đề cần ưu tiên xem xét")
            st.dataframe(pain[["topic_name","Total","Negative_Rate","Key_Product","Key_Brand","Marketing_Direction"]],use_container_width=True,hide_index=True)
        with b:
            st.markdown("### Điểm mạnh cần duy trì")
            st.dataframe(strength[["topic_name","Total","Positive_Rate","Key_Product","Key_Brand","Marketing_Direction"]].head(12),use_container_width=True,hide_index=True)
        st.markdown("### Bản đồ ưu tiên: quy mô và tỷ lệ tiêu cực")
        fig=px.scatter(marketing,x="Negative_Rate",y="Total",size="Total",color="Insight_Type",
                       hover_name="topic_name",hover_data=["Key_Product","Key_Brand","Marketing_Direction"],
                       color_discrete_map={"Customer Pain Point":"#DC5252","Customer Strength":"#16A34A","Mixed / Monitor":"#E5A32A"})
        fig.update_layout(xaxis_title="Tỷ lệ đánh giá tiêu cực (%)",yaxis_title="Số đánh giá")
        st.plotly_chart(fig,use_container_width=True)
        st.markdown("### Định hướng hành động theo chủ đề")
        st.dataframe(marketing[["topic_name","Insight_Type","Interpretation","Marketing_Direction","Decision_Status"]],use_container_width=True,hide_index=True)
        st.caption("Các định hướng là gợi ý cần được doanh nghiệp xác minh, không phải kết luận nhân quả.")
    else:
        st.warning("Chưa tìm thấy marketing_decision_support.csv.")

else:
    st.subheader("08. Kiểm tra nhất quán dữ liệu")
    st.warning("Có một số file export không đồng nhất. Dashboard giữ riêng số liệu theo nguồn để tránh trộn các lần chạy.")
    st.markdown("### Các số liệu cần đối chiếu")
    audit_rows=[
        ["BERT Accuracy","89,46%","BERT_Detailed_Evaluation.xlsx","Được dùng"],
        ["BERT Macro-F1","74,29%","BERT_Detailed_Evaluation.xlsx","Được dùng"],
        ["BERT CSV metrics","8,16% Accuracy / 5,06% Macro-F1","bert_test_evaluation_metrics.csv","Không dùng – không khớp workbook"],
        ["Outlier count","5.089 (27,45%)","final_dataset_with_topics(3).csv + bertopic_final_topic_info.csv","Theo file assignment"],
        ["Outlier count","5.240 (28,27%)","final_consistency_checks.txt","Cần xác minh lần export"],
        ["Customer Insights reviews","13.294","customer_insights_FINAL(8).csv / consistency check","Theo tổng 39 dòng insight"],
        ["Non-outlier theo assignments","13.445","final_dataset_with_topics(3).csv","Chênh 151 so với Customer Insights"],
        ["Cấu hình 40 – Coherence","0,485227","topic_structure_evaluation_FINAL(3).csv","Theo file cấu hình FINAL"],
        ["Cấu hình 40 – Topic Diversity","0,582051","topic_structure_evaluation_FINAL(3).csv","Theo file cấu hình FINAL"],
    ]
    st.dataframe(pd.DataFrame(audit_rows,columns=["Hạng mục","Giá trị","Nguồn","Ghi chú"]),use_container_width=True,hide_index=True)
    st.markdown("### Tải xuống dữ liệu kiểm tra")
    for f in ["DATA_AUDIT.txt","data/bert_classification_report.csv","data/bert_confusion_matrix.csv","data/bert_normalized_confusion_matrix.csv"]:
        p=Path(__file__).parent/f
        if p.exists():
            st.download_button(f"Tải {p.name}",p.read_bytes(),file_name=p.name)

st.markdown("---")
st.caption("Nguồn dữ liệu: các file kết quả nghiên cứu do người dùng cung cấp. Các tỷ lệ được giữ theo nguồn; không tự suy diễn hoặc gộp các phiên bản kết quả khác nhau.")
