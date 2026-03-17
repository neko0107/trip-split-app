import streamlit as st
import pandas as pd

st.title("✈️ 旅行分帳小幫手 (記帳本升級版)")
st.write("請逐筆輸入旅行中的開銷項目。系統會自動辨識不同名字來計算總人數！")
st.info("⚠️ **重要提醒**：如果有人整趟旅行完全沒有先墊錢，請務必新增一列輸入他的名字，並將金額填寫為「0」，這樣系統才會把他算進小組人數裡一起平分。")

# 預設的記帳本資料
if 'expense_ledger' not in st.session_state:
    st.session_state.expense_ledger = pd.DataFrame({
        "消費項目": ["第一天晚餐", "三天兩夜住宿", "包車費用", "沒有墊錢的人"],
        "付款人": ["Cat", "Cat", "朋友A", "朋友B"],
        "金額": [500.0, 1000.0, 300.0, 0.0]
    })

# 顯示可編輯的表格
edited_df = st.data_editor(st.session_state.expense_ledger, num_rows="dynamic")

if st.button("💰 計算分帳結果"):
    # 過濾掉沒有填寫名字的空白列
    valid_df = edited_df[edited_df["付款人"].str.strip() != ""]
    
    # 1. 辨識小組總人數 (找出所有不重複的名字)
    unique_members = valid_df["付款人"].unique()
    num_people = len(unique_members)
    
    if num_people == 0:
        st.warning("請在表格中輸入付款人名字！")
    else:
        # 2. 計算總花費與平均
        total = valid_df["金額"].sum()
        avg = total / num_people
        
        st.success(f"📊 **旅行總花費：** ${total:.2f} ｜ **小組人數：** {num_people} 人 ｜ **每人平均需負擔：** ${avg:.2f}")
        
        # 3. 加總每個人分別墊了多少錢
        paid_totals = valid_df.groupby("付款人")["金額"].sum().to_dict()
        
        # 4. 計算結餘 (已付總額 - 平均應付)
        balances = {person: amount - avg for person, amount in paid_totals.items()}
        
        # 5. 區分欠款人與收款人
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
                
                # 取兩人之中金額較小的一方進行結算
                settled = min(debt_amount, credit_amount)
                st.write(f"👉 **{debtor}** 需轉帳 **${settled:.2f}** 給 **{creditor}**")
                
                # 更新剩餘款項
                debtors[i][1] -= settled
                creditors[j][1] -= settled
                
                if debtors[i][1] < 0.01: i += 1
                if creditors[j][1] < 0.01: j += 1
