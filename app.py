
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard nghiên cứu mỹ phẩm", page_icon="📊", layout="wide")
st.title("Phân tích cảm xúc và thấu hiểu khách hàng trong ngành mỹ phẩm")
st.caption("Bộ dữ liệu Sephora Skincare Reviews & Sentiment | Nguồn: Nhóm tác giả")

# =========================================================
# CHỈNH SỬA SỐ LIỆU TẠI CÁC BẢNG DƯỚI ĐÂY
# =========================================================
PREPROCESSING = pd.DataFrame([
["Dữ liệu đánh giá ban đầu",40324,100.00],
["Loại bỏ bản ghi trùng lặp hoàn toàn",40294,99.93],
["Loại bỏ bản ghi trùng review_id và text",18806,46.64],
["Loại bỏ đánh giá không hợp lệ và trùng lặp",18754,46.51],
["Bản ghi bị loại trong quá trình làm sạch",21570,53.49],
["Bản ghi ánh xạ được sản phẩm",18734,46.46],
["Bản ghi chưa ánh xạ được sản phẩm",20,0.05],
["Loại bỏ nội dung trùng lặp sau chuẩn hóa",220,0.55],
["Số mẫu cuối cùng phục vụ phân tích",18534,45.96],
],columns=["Các bước xử lý","Số lượng","Tỷ lệ (%)"])

SENTIMENT = pd.DataFrame([
["Tích cực",12861,69.39],["Tiêu cực",4168,22.49],["Trung lập",1505,8.12]
],columns=["Cảm xúc","Số lượng","Tỷ lệ (%)"])

MODELS = pd.DataFrame([
["Naive Bayes","TF-IDF",.7382,.5604,.3988,.3894,.6580],
["SVM","TF-IDF",.8659,.7038,.6340,.6413,.8447],
["Random Forest","TF-IDF",.8001,.5507,.4958,.5030,.7524],
["BERT","Contextual Language Representation",.8946,.7401,.7586,.7429,.8939],
],columns=["Mô hình","Biểu diễn văn bản","Accuracy","Macro-Precision","Macro-Recall","Macro-F1","Weighted-F1"])

SEEDS = pd.DataFrame([
[10,100,63.03,36.97,.4801,.5720,.4775,.7793,.8821,.9550],
[21,93,68.68,31.32,.4757,.5817,.5501,.8023,.9140,.9625],
[42,90,73.70,26.30,.4773,.5578,.5480,.7973,.9274,.9636],
[100,86,75.53,24.47,.4810,.5465,.5518,.8033,.9286,.9640],
[2026,89,72.83,27.17,.4691,.5663,.5395,.7967,.9280,.9623],
],columns=["Seed","Số chủ đề có ý nghĩa","Tỷ lệ dữ liệu được phân nhóm (%)","Tỷ lệ Outlier (%)",
"Coherence (C_V)","Topic Diversity","Mean ARI – All Documents","Mean NMI – All Documents",
"Mean ARI – Common Assigned","Mean NMI – Common Assigned"])

CONFIGS = pd.DataFrame([
[30,29,6625,11,40,.4738,.5828],
[40,39,4366,11,36,.4979,.6026],
[50,49,4143,11,40,.4906,.5939],
],columns=["Cấu hình mục tiêu","Số chủ đề thực tế","Quy mô chủ đề lớn nhất",
"Quy mô chủ đề nhỏ nhất","Quy mô chủ đề trung vị","Coherence (C_V)","Topic Diversity"])

TOPICS = pd.DataFrame([
["Chăm sóc da và trải nghiệm sử dụng",4366,"Tích cực 75,9%; Tiêu cực 18,6%; Trung lập 5,5%",
"Superkind Bio-Barrier Serum; Superkind Foaming Softening Cleanser","Serum dưỡng da; Kem dưỡng da",
"Tata Harper (93,7% tích cực); Dermalogica (73,0% tích cực)"],
["Trải nghiệm sản phẩm, mùi hương và môi",3321,"Tích cực 67,6%; Tiêu cực 21,9%; Trung lập 10,4%",
"Cheirosa 68 Beija Flor Hair & Body Perfume Mist","Dưỡng thể; Dưỡng môi",
"Sol de Janeiro (74,7% tích cực); Josie Maran (61,4% tích cực)"],
["Trải nghiệm và hiệu quả sản phẩm",1402,"Tích cực 45,1%; Tiêu cực 44,0%; Trung lập 10,8%",
"DRx SpectraLite LED EyeCare Max Pro; LUNA Mini 3","Serum dưỡng da; Kem dưỡng da",
"The Ordinary (76,7% tích cực); Dr. Dennis Gross Skincare (32,7% tích cực)"],
["Da mụn và da dễ nổi mụn",1105,"Tích cực 73,1%; Tiêu cực 21,6%; Trung lập 5,2%",
"Salicylic Acid Acne Treatment Serum; Acne Phage System","Serum dưỡng da; Kem dưỡng da",
"The Ordinary (69,3% tích cực); Peace Out (88,3% tích cực)"],
["Chống nắng và bảo vệ da",781,"Tích cực 73,8%; Tiêu cực 18,2%; Trung lập 8,1%",
"Daily Brightening Mineral Face Sunscreen SPF 50+","Kem chống nắng; Sản phẩm làm rám da",
"Supergoop! (65,4% tích cực); St. Tropez (72,5% tích cực)"],
],columns=["Chủ đề","Số đánh giá","Phân bố cảm xúc","Sản phẩm nổi bật","Danh mục sản phẩm","Thương hiệu và cảm xúc"])

INSIGHTS = pd.DataFrame([
["Vấn đề khách hàng chưa hài lòng",4,100],
["Điểm mạnh được khách hàng ghi nhận",26,8067],
["Chủ đề hỗn hợp / Cần tiếp tục theo dõi",9,5127],
],columns=["Nhóm kết quả","Số chủ đề","Tổng số đánh giá"])

# =========================================================
# ĐIỀU HƯỚNG
# =========================================================
page=st.sidebar.radio("Nội dung",[
"Tổng quan","4.1 – Chuẩn bị dữ liệu","4.2 – Phân loại cảm xúc",
"4.3 – Mô hình hóa chủ đề","4.4 – Phân tích tích hợp",
"4.5 – Thấu hiểu khách hàng","Tải bảng CSV"])

if page=="Tổng quan":
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Dữ liệu ban đầu","40.324")
    c2.metric("Mẫu phân tích cuối","18.534")
    c3.metric("Accuracy BERT","89,46%")
    c4.metric("Chủ đề thực tế BERTopic","39")
    l,r=st.columns(2)
    with l:
        st.subheader("Phân bố cảm xúc")
        st.plotly_chart(px.pie(SENTIMENT,names="Cảm xúc",values="Số lượng",hole=.45),use_container_width=True)
    with r:
        st.subheader("Top 5 chủ đề")
        st.plotly_chart(px.bar(TOPICS,x="Số đánh giá",y="Chủ đề",orientation="h"),use_container_width=True)
    st.info("Cấu hình được chọn: BERT cho phân loại cảm xúc; BERTopic Seed 100, cấu hình mục tiêu 40 chủ đề (39 chủ đề thực tế).")

elif page=="4.1 – Chuẩn bị dữ liệu":
    st.subheader("4.1. Mô tả dữ liệu và chuẩn bị dữ liệu")
    st.markdown("**Bảng 5. Tổng hợp quá trình chuẩn bị dữ liệu**")
    st.dataframe(PREPROCESSING,use_container_width=True,hide_index=True)
    st.markdown("**Bảng 6. Phân bố nhãn cảm xúc**")
    st.dataframe(SENTIMENT,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(SENTIMENT,x="Cảm xúc",y="Số lượng",text="Tỷ lệ (%)"),use_container_width=True)

elif page=="4.2 – Phân loại cảm xúc":
    st.subheader("4.2. Kết quả phân loại cảm xúc")
    st.dataframe(MODELS.style.format({c:"{:.4f}" for c in MODELS.columns[2:]}),use_container_width=True)
    st.plotly_chart(px.bar(MODELS,x="Mô hình",y=["Accuracy","Macro-F1","Weighted-F1"],barmode="group"),use_container_width=True)
    st.markdown("**Confusion Matrix – các số liệu được nêu trong phần mô tả**")
    st.write("- Tích cực dự đoán đúng: 1.868/1.930 đánh giá.")
    st.write("- 79 đánh giá Tiêu cực bị dự đoán thành Trung lập.")
    st.write("- 73 đánh giá Trung lập bị dự đoán thành Tiêu cực.")
    st.warning("Lưu ý: Bảng 7 ghi Macro-F1 = 0,7429 (74,29%), trong khi phần nhận xét ghi 75,86%. Cần xác minh và thống nhất trước khi công bố.")

elif page=="4.3 – Mô hình hóa chủ đề":
    st.subheader("4.3. Kết quả mô hình hóa chủ đề với BERTopic")
    st.markdown("**Bảng 8. So sánh Random Seed**")
    st.dataframe(SEEDS,use_container_width=True,hide_index=True)
    st.markdown("**Bảng 9. So sánh cấu hình BERTopic – Seed 100**")
    st.dataframe(CONFIGS,use_container_width=True,hide_index=True)
    st.info("Lựa chọn Seed 100 và cấu hình mục tiêu 40 chủ đề, tương ứng 39 chủ đề thực tế. Coherence = 0,4979; Topic Diversity = 0,6026.")

elif page=="4.4 – Phân tích tích hợp":
    st.subheader("4.4. Kết quả phân tích tích hợp")
    st.dataframe(TOPICS,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(TOPICS,x="Số đánh giá",y="Chủ đề",orientation="h"),use_container_width=True)

elif page=="4.5 – Thấu hiểu khách hàng":
    st.subheader("4.5. Kết quả thấu hiểu khách hàng")
    st.dataframe(INSIGHTS,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(INSIGHTS,x="Nhóm kết quả",y="Tổng số đánh giá"),use_container_width=True)

else:
    st.subheader("Tải các bảng nghiên cứu")
    tables={"Bang_5_Chuan_bi_du_lieu.csv":PREPROCESSING,"Bang_6_Phan_bo_cam_xuc.csv":SENTIMENT,
    "Bang_7_So_sanh_mo_hinh.csv":MODELS,"Bang_8_Random_Seed.csv":SEEDS,
    "Bang_9_Cau_hinh_BERTopic.csv":CONFIGS,"Bang_10_Phan_tich_tich_hop.csv":TOPICS,
    "Bang_11_Thau_hieu_khach_hang.csv":INSIGHTS}
    for name,df in tables.items():
        st.download_button("Tải "+name,df.to_csv(index=False).encode("utf-8-sig"),name,"text/csv")

st.divider()
st.caption("Nguồn: Nhóm tác giả. Số liệu hiển thị được nhập theo các kết quả nghiên cứu đã cung cấp.")
