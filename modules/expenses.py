import streamlit as st
import pandas as pd
from datetime import datetime
from database.db_manager import get_connection

def expenses_page():
    st.title("💸 Expense Ledger Matrix")
    conn = get_connection()
    cursor = conn.cursor()
    
    category = st.selectbox("Category", ["Rent", "Electricity", "Salary", "Fuel", "Other Expense"])
    amount = st.number_input("Amount (Rs.)", min_value=0.0)
    notes = st.text_area("Notes")
    
    if st.button("💾 Record Expense"):
        if amount > 0:
            date_str = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("INSERT INTO expenses (category, amount, notes, date) VALUES (?, ?, ?, ?)", (category, amount, notes, date_str))
            conn.commit()
            st.success("Expense Recorded!")
            st.rerun()
            
    cursor.execute("SELECT * FROM expenses ORDER BY expense_id DESC")
    st.dataframe(pd.DataFrame([dict(row) for row in cursor.fetchall()]), use_container_width=True)
    conn.close()
