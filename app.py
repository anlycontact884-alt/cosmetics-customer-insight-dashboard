import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Thấu hiểu khách hàng mỹ phẩm", page_icon="📊", layout="wide")
st.markdown("<style>h2 {font-size:21px !important;} h3 {font-size:18px !important;} .stCaption {font-size:14px !important;} </style>", unsafe_allow_html=True)

FILE = Path(__file__).parent / "PowerBI_Cosmetics_Customer_Insight_39Topics.xlsx"
NAVY = "#17365D"

st.markdown("""
<style>
.stApp {background:#F4F6F9;}
.block-container {padding-top:1.3rem; padding-bottom:2rem; max-width:1800px;}
.hero {background:#17365D;padding:24px 28px;border-radius:14px;color:white;margin-bottom:18px;}
.hero h1 {font-size:32px;margin:0 0 6px 0;color:white;}
.hero p {margin:0;color:#E7EDF5;font-size:16px;}
.kpi {background:white;border-radius:12px;padding:17px 18px;border:1px solid #E6EAF0;min-height:108px;}
.kpi-label {color:#657386;font-size:15px;}
.kpi-value {font-size:31px;font-weight:750;color:#17365D;margin-top:5px;}
.kpi-note {font-size:14px;color:#7A8797;margin-top:3px;}
.section {font-size:23px;font-weight:700;color:#17365D;margin:12px 0;}
.note {background:#EEF3F8;border-left:4px solid #53769B;padding:12px 14px;border-radius:7px;color:#35465A;font-size:13px;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    xls = pd.ExcelFile(FILE)
    return {s: pd.read_excel(FILE, sheet_name=s) for s in xls.sheet_names}

try:
    d = load_data()
except Exception as e:
    st.error(f"Không đọc được workbook: {e}")
    st.info("Đặt file PowerBI_Cosmetics_Customer_Insight_39Topics.xlsx cùng thư mục với app.py.")
    st.stop()

topic=d["Topic_Sentiment"].copy()
product=d["Topic_Product"].copy()
category=d["Topic_Category"].copy()
brand=d["Brand_Topic_Sentiment"].copy()
insights=d["Customer_Insights"].copy()
summary=d["Insight_Summary"].copy()

topic["topic_id"]=pd.to_numeric(topic["topic_id"],errors="coerce")
topic["Total"]=pd.to_numeric(topic["Total"],errors="coerce").fillna(0)
for c in ["Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"]:
    topic[c]=pd.to_numeric(topic[c],errors="coerce").fillna(0)
for c in ["Tiêu cực","Trung lập","Tích cực"]:
    topic[c]=pd.to_numeric(topic[c],errors="coerce").fillna(0)

st.markdown("""
<div class="hero">
<h1>BẢNG ĐIỀU HÀNH THẤU HIỂU KHÁCH HÀNG</h1>
<p>Phân tích đánh giá khách hàng ngành mỹ phẩm bằng BERT và BERTopic</p>
</div>
""",unsafe_allow_html=True)

page=st.sidebar.radio("ĐIỀU HƯỚNG",[
    "Tổng quan","Chủ đề × Cảm xúc","Chủ đề × Sản phẩm",
    "Chủ đề × Danh mục","Thương hiệu × Chủ đề × Cảm xúc","Customer Insights"
])
st.sidebar.markdown("---")
st.sidebar.caption("Dữ liệu phân tích: 18.534 văn bản đánh giá đã chuẩn hóa")

def kpi(label,value,note):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)

if page=="Tổng quan":
    st.markdown('<div class="section">Tổng quan dữ liệu và kết quả BERTopic</div>',unsafe_allow_html=True)
    cols=st.columns(4)
    vals=[("Văn bản đánh giá", "18.534","Văn bản đã chuẩn hóa duy nhất"),
          ("Được gán chủ đề","13.168","71,05% tổng văn bản"),
          ("Outliers","5.366","28,95% tổng văn bản"),
          ("Chủ đề có ý nghĩa","39","Kết quả BERTopic")]
    for col,(a,b,c) in zip(cols,vals):
        with col:kpi(a,b,c)

    st.markdown("")
    # Keep the requested 3-column x 2-row dashboard layout.
    c1,c2,c3=st.columns(3, gap="medium")

    sentiment=pd.DataFrame({
        "Cảm xúc":["Tích cực","Tiêu cực","Trung lập"],
        "Số đánh giá":[topic["Tích cực"].sum(),topic["Tiêu cực"].sum(),topic["Trung lập"].sum()]
    })
    with c1:
        st.subheader("Cơ cấu cảm xúc khách hàng")
        fig=px.pie(sentiment,names="Cảm xúc",values="Số đánh giá",hole=.48,
                   color="Cảm xúc",color_discrete_map={"Tích cực":"#4C9A78","Tiêu cực":"#D95D5D","Trung lập":"#E5B95C"})
        fig.update_traces(textposition="inside",textinfo="percent",textfont=dict(size=16))
        fig.update_layout(height=350,margin=dict(t=12,b=10,l=8,r=8),legend_title_text="",font=dict(size=14))
        st.plotly_chart(fig,use_container_width=True)

    with c2:
        st.subheader("10 chủ đề có số lượng đánh giá cao nhất")
        top=topic.nlargest(10,"Total").sort_values("Total")
        fig=px.bar(top,x="Total",y="topic_name",orientation="h",text="Total",color_discrete_sequence=["#174A7E"])
        fig.update_traces(texttemplate="%{text:,.0f}",textposition="outside",textfont=dict(size=13),cliponaxis=False)
        fig.update_layout(height=350,margin=dict(t=12,b=35,l=8,r=35),yaxis_title="",xaxis_title="Số văn bản",
                          font=dict(size=13),yaxis=dict(tickfont=dict(size=11)),xaxis=dict(tickfont=dict(size=11)))
        st.plotly_chart(fig,use_container_width=True)

    with c3:
        st.subheader("Cơ cấu nhóm Customer Insights")
        order=["Customer Strength","Mixed / Monitor","Customer Pain Point"]
        sm=summary.set_index("Phân loại").reindex(order).reset_index()
        sm["Nhãn"]=sm["Phân loại"].map({"Customer Strength":"Điểm mạnh","Mixed / Monitor":"Cần theo dõi","Customer Pain Point":"Điểm chưa hài lòng"})
        fig=px.bar(sm,x="Nhãn",y="So_danh_gia",text="So_danh_gia",color="Nhãn",
                   color_discrete_map={"Điểm mạnh":"#4C9A78","Cần theo dõi":"#E5B95C","Điểm chưa hài lòng":"#D95D5D"})
        fig.update_traces(texttemplate="%{text:,.0f}",textposition="outside",textfont=dict(size=14),cliponaxis=False)
        fig.update_layout(height=350,margin=dict(t=12,b=50,l=8,r=18),showlegend=False,xaxis_title="",yaxis_title="Số văn bản",
                          font=dict(size=13),xaxis=dict(tickfont=dict(size=12)),yaxis=dict(tickfont=dict(size=11)))
        st.plotly_chart(fig,use_container_width=True)

    d1,d2,d3=st.columns(3, gap="medium")
    pain=topic[topic["Phân loại"]=="Customer Pain Point"].sort_values("Tiêu cực_Rate",ascending=True)
    with d1:
        st.subheader("Điểm chưa hài lòng cần ưu tiên")
        if not pain.empty:
            fig=px.bar(pain,x="Tiêu cực_Rate",y="topic_name",orientation="h",text="Tiêu cực_Rate",
                       color_discrete_sequence=["#D95D5D"])
            fig.update_traces(texttemplate="%{text:.1f}%",textposition="outside",textfont=dict(size=13),cliponaxis=False)
            fig.update_layout(height=330,margin=dict(t=10,b=30,l=8,r=35),xaxis_title="Tỷ lệ tiêu cực (%)",yaxis_title="",
                              font=dict(size=13),xaxis=dict(range=[0,105],tickfont=dict(size=11)),yaxis=dict(tickfont=dict(size=11)))
            st.plotly_chart(fig,use_container_width=True)
        else:
            st.info("Không có chủ đề thỏa điều kiện điểm chưa hài lòng.")

    strength=topic[topic["Phân loại"]=="Customer Strength"].nlargest(5,"Tích cực_Rate").sort_values("Tích cực_Rate")
    with d2:
        st.subheader("Điểm mạnh nổi bật")
        fig=px.bar(strength,x="Tích cực_Rate",y="topic_name",orientation="h",text="Tích cực_Rate",
                   color_discrete_sequence=["#4C9A78"])
        fig.update_traces(texttemplate="%{text:.1f}%",textposition="outside",textfont=dict(size=13),cliponaxis=False)
        fig.update_layout(height=330,margin=dict(t=10,b=30,l=8,r=35),xaxis_title="Tỷ lệ tích cực (%)",yaxis_title="",
                          font=dict(size=13),xaxis=dict(range=[0,105],tickfont=dict(size=11)),yaxis=dict(tickfont=dict(size=11)))
        st.plotly_chart(fig,use_container_width=True)

    with d3:
        st.subheader("Cơ cấu cảm xúc trong từng chủ đề")
        top_topics=topic.nlargest(8,"Total").sort_values("Total")
        plot_df=top_topics.melt(id_vars=["topic_name"],value_vars=["Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"],
                               var_name="Cảm xúc",value_name="Tỷ lệ")
        plot_df["Cảm xúc"]=plot_df["Cảm xúc"].map({"Tiêu cực_Rate":"Tiêu cực","Trung lập_Rate":"Trung lập","Tích cực_Rate":"Tích cực"})
        fig=px.bar(plot_df,x="Tỷ lệ",y="topic_name",color="Cảm xúc",orientation="h",barmode="stack",
                   color_discrete_map={"Tiêu cực":"#D95D5D","Trung lập":"#E5B95C","Tích cực":"#4C9A78"})
        fig.update_layout(height=330,margin=dict(t=10,b=30,l=8,r=8),xaxis_title="Tỷ trọng cảm xúc (%)",yaxis_title="",
                          legend_title_text="",font=dict(size=12),xaxis=dict(range=[0,100],tickfont=dict(size=10)),
                          yaxis=dict(tickfont=dict(size=10)))
        st.plotly_chart(fig,use_container_width=True)

    st.markdown('<div class="note">Các chỉ số cảm xúc và Customer Insights được tính trên 13.168 văn bản đã được gán vào 39 chủ đề. 5.366 outliers không tham gia phân tích chủ đề. Sản phẩm và danh mục được phân tích theo lượt liên kết đánh giá-sản phẩm/danh mục.</div>',unsafe_allow_html=True)

elif page=="Chủ đề × Cảm xúc":
    st.markdown('<div class="section">Phân tích Chủ đề × Cảm xúc</div>',unsafe_allow_html=True)
    metric=st.selectbox("Sắp xếp chủ đề theo",["Tổng số đánh giá","Tỷ lệ tiêu cực","Tỷ lệ tích cực"])
    sortcol={"Tổng số đánh giá":"Total","Tỷ lệ tiêu cực":"Tiêu cực_Rate","Tỷ lệ tích cực":"Tích cực_Rate"}[metric]
    df=topic.sort_values(sortcol,ascending=False)
    fig=px.bar(df,x="topic_name",y=["Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"],barmode="stack",
               color_discrete_map={"Tiêu cực_Rate":"#D95D5D","Trung lập_Rate":"#E5B95C","Tích cực_Rate":"#4C9A78"})
    fig.update_layout(xaxis_title="Chủ đề",yaxis_title="Tỷ lệ (%)",legend_title="Cảm xúc",xaxis_tickangle=-65)
    st.plotly_chart(fig,use_container_width=True)
    st.dataframe(topic.sort_values("Total",ascending=False),use_container_width=True,hide_index=True)

elif page=="Chủ đề × Sản phẩm":
    st.markdown('<div class="section">Phân tích Chủ đề × Sản phẩm</div>',unsafe_allow_html=True)
    tids=sorted(product["topic_id"].dropna().unique().tolist())
    tid=st.selectbox("Chọn chủ đề",tids,format_func=lambda x: f"Topic {int(x)}")
    df=product[product.topic_id==tid].sort_values(["Rank","Review_Count"],ascending=[True,False])
    st.caption("Sản phẩm được xếp theo số lượt liên kết đánh giá-sản phẩm, không phải theo tỷ lệ cảm xúc.")
    st.dataframe(df[["topic_name","name","Review_Count","Rank","Percentage"]],use_container_width=True,hide_index=True)
    fig=px.bar(df.head(15).sort_values("Review_Count"),x="Review_Count",y="name",orientation="h",text="Review_Count")
    fig.update_layout(yaxis_title="",xaxis_title="Số lượt liên kết")
    st.plotly_chart(fig,use_container_width=True)

elif page=="Chủ đề × Danh mục":
    st.markdown('<div class="section">Phân tích Chủ đề × Danh mục sản phẩm</div>',unsafe_allow_html=True)
    tids=sorted(category["topic_id"].dropna().unique().tolist())
    tid=st.selectbox("Chọn chủ đề",tids,format_func=lambda x: f"Topic {int(x)}")
    df=category[category.topic_id==tid].sort_values("Review_Count",ascending=False)
    st.caption("Số liệu thể hiện lượt liên kết đánh giá-danh mục trong dữ liệu.")
    st.dataframe(df[["topic_name","category","Review_Count","Rank","Percentage"]],use_container_width=True,hide_index=True)
    fig=px.bar(df.head(15).sort_values("Review_Count"),x="Review_Count",y="category",orientation="h",text="Review_Count")
    fig.update_layout(yaxis_title="",xaxis_title="Số lượt liên kết")
    st.plotly_chart(fig,use_container_width=True)

elif page=="Thương hiệu × Chủ đề × Cảm xúc":
    st.markdown('<div class="section">Phân tích Thương hiệu × Chủ đề × Cảm xúc</div>',unsafe_allow_html=True)
    brands=sorted(brand["brand"].dropna().unique().tolist())
    selected=st.multiselect("Lọc thương hiệu",brands,default=brands[:8])
    df=brand[brand.brand.isin(selected)].copy() if selected else brand.copy()
    df["Negative_Rate"]=df["Negative"]/df["Total"].replace(0,np.nan)*100
    df["Positive_Rate"]=df["Positive"]/df["Total"].replace(0,np.nan)*100
    view=st.radio("Chỉ số heatmap",["Tỷ lệ tiêu cực","Tỷ lệ tích cực"],horizontal=True)
    col="Negative_Rate" if view=="Tỷ lệ tiêu cực" else "Positive_Rate"
    pivot=df.pivot_table(index="brand",columns="topic_id",values=col,aggfunc="mean")
    fig=px.imshow(pivot,aspect="auto",color_continuous_scale="RdYlGn" if col=="Positive_Rate" else "Reds",
                  labels=dict(x="Topic ID",y="Thương hiệu",color="Tỷ lệ (%)"))
    st.plotly_chart(fig,use_container_width=True)
    st.subheader("Bảng số lượng và tỷ lệ cảm xúc")
    df["Tỷ lệ tiêu cực (%)"]=df["Negative_Rate"].round(2)
    df["Tỷ lệ trung lập (%)"]=(df["Neutral"]/df["Total"].replace(0,np.nan)*100).round(2)
    df["Tỷ lệ tích cực (%)"]=df["Positive_Rate"].round(2)
    st.dataframe(df[["brand","topic_id","topic_name","Negative","Neutral","Positive","Total","Tỷ lệ tiêu cực (%)","Tỷ lệ trung lập (%)","Tỷ lệ tích cực (%)"]].sort_values("Total",ascending=False),use_container_width=True,hide_index=True)

else:
    st.markdown('<div class="section">Phân loại Customer Insights theo 39 chủ đề</div>',unsafe_allow_html=True)
    labels={"Customer Strength":"Điểm mạnh","Mixed / Monitor":"Cần theo dõi","Customer Pain Point":"Điểm chưa hài lòng"}
    c1,c2,c3=st.columns(3)
    for col,cls in zip([c1,c2,c3],["Customer Pain Point","Customer Strength","Mixed / Monitor"]):
        row=summary[summary["Phân loại"]==cls]
        n=int(row["So_chu_de"].iloc[0]); r=int(row["So_danh_gia"].iloc[0])
        with col:kpi(labels[cls],f"{n} chủ đề",f"{r:,} văn bản".replace(",","." ))
    st.markdown('<div class="note">Quy tắc phân loại: Điểm chưa hài lòng khi số đánh giá tiêu cực ≥ 10 và tỷ lệ tiêu cực ≥ 50%; Điểm mạnh khi số đánh giá tích cực ≥ 10 và tỷ lệ tích cực ≥ 70%; các trường hợp còn lại thuộc nhóm Cần theo dõi.</div>',unsafe_allow_html=True)
    f=st.multiselect("Lọc nhóm insight",["Customer Pain Point","Customer Strength","Mixed / Monitor"],default=["Customer Pain Point","Customer Strength","Mixed / Monitor"],format_func=lambda x:labels[x])
    df=insights[insights["Phân loại"].isin(f)].copy()
    df["Nhóm insight"]=df["Phân loại"].map(labels)
    st.dataframe(df[["topic_id","topic_name","Nhóm insight","Tiêu cực","Trung lập","Tích cực","Total","Tiêu cực_Rate","Trung lập_Rate","Tích cực_Rate"]].sort_values(["Phân loại","Total"],ascending=[True,False]),use_container_width=True,hide_index=True)
    st.download_button("Tải bảng Customer Insights (CSV)",df.to_csv(index=False).encode("utf-8-sig"),"customer_insights_39_topics.csv","text/csv")

st.markdown("---")
st.caption("Nguồn: dữ liệu phân tích BERTopic và các bảng tổng hợp do người nghiên cứu cung cấp. Các tỷ lệ được tính trên số văn bản thuộc từng chủ đề.")
