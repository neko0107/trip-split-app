import streamlit as st
import pandas as pd

st.title("✈️ 旅行分帳小幫手 (存檔升級版)")
st.write("現在你可以將記帳資料下載保存，下次只要上傳檔案就能繼續記帳！")

# 1. 提供上傳檔案的功能
uploaded_file = st.file_uploader("📂 讀取舊紀錄：上傳之前的記帳檔案 (CSV)", type=["csv"])

# 根據是否上傳了檔案來決定表格的初始資料
if uploaded_file is not None:
    # 讀取使用者上傳的檔案
    st.session_state.expense_ledger = pd.read_csv(uploaded_file)
elif 'expense_ledger' not in st.session_state:
    # 如果沒有上傳檔案，就顯示預設表格
    st.session_state.expense_ledger = pd.DataFrame({
        "消費項目": ["第一天晚餐", "三天兩夜住宿", "包車費用", "沒有墊錢的人"],
        "付款人": ["Cat", "Cat", "朋友A", "朋友B"],
        "金額": [500.0, 1000.0, 300.0, 0.0]
    })

# 顯示可編輯的表格
edited_df = st.data_editor(st.session_state.expense_ledger, num_rows="dynamic")

# 2. 提供下載檔案的功能 (使用 utf-8-sig 確保 Excel 打開中文不會亂碼)
csv_data = edited_df.to_csv(index=False).encode('utf-8-sig')
st.download_button(
    label="💾 儲存進度：下載最新記帳紀錄 (CSV)",
    data=csv_data,
    file_name="旅行記帳紀錄.csv",
    mime="text/csv",
)

st.divider() # 分隔線

# 接下來是計算分帳的邏輯 (與上次相同)
if st.button("💰 計算分帳結果"):
    valid_df = edited_df[edited_df["付款人"].str.strip() != ""]
    unique_members = valid_df["付款人"].unique()
    num_people = len(unique_members)
    
    if num_people == 0:
        st.warning("請在表格中輸入付款人名字！")
    else:
        total = valid_df["金額"].sum()
        avg = total / num_people
        
        st.success(f"📊 **旅行總花費：** ${total:.2f} ｜ **小組人數：** {num_people} 人 ｜ **每人平均需負擔：** ${avg:.2f}")
        
        paid_totals = valid_df.groupby("付款人")["金額"].sum().to_dict()
        balances = {person: amount - avg for person, amount in paid_totals.items()}
        
        debtors = [[p, -b] for p, b in balances.items() if b < -0.01]
        creditors = [[p, b] for p, b in balances.items() if b > 0.01]
        
        debtors.sort(key=lambda x: x[1], reverse=True)
        creditors.sort(key=lambda x: x[1], reverse=True)
        
        st.subheader("💸 最終轉帳建議")
        if not debtors and not creditors:
            st.info("大家付的錢剛剛好一樣，不需要互相轉帳！")
        else:
            i, j = 0, 0
            while i < len(debtors) and j < len(creditors):
                debtor, debt_amount = debtors[i]
                creditor, credit_amount = creditors[j]
                
                settled = min(debt_amount, credit_amount)
                st.write(f"👉 **{debtor}** 需轉帳 **${settled:.2f}** 給 **{creditor}**")
                
                debtors[i][1] -= settled
                creditors[j][1] -= settled
                
                if debtors[i][1] < 0.01: i += 1
                if creditors[j][1] < 0.01: j += 1

