import streamlit as st
import pandas as pd
from datetime import datetime
from database.db_manager import get_connection

def due_payments_page():
    st.title("💳 Due Payment System (Udhaar Book)")
    conn = get_connection()
    cursor = conn.cursor()
    
    st.subheader("⚠️ Outstanding Customer Credit (Due Customer List)")
    cursor.execute("SELECT name, phone, total_due FROM customers WHERE total_due > 0")
    due_df = pd.DataFrame([dict(row) for row in cursor.fetchall()])
    
    if not due_df.empty:
        st.dataframe(due_df, use_container_width=True)
        selected_due_cust = st.selectbox("Select Customer to Clear Due", due_df['name'].tolist())
        current_due = due_df[due_df['name'] == selected_due_cust].iloc[0]['total_due']
        
        st.warning(f"Total Outstanding Balance for {selected_due_cust}: Rs. {current_due}")
        amount_to_clear = st.number_input("Amount Being Paid Now", min_value=0.0, max_value=float(current_due))
        
        if st.button("✅ Confirm Payment Settle"):
            date_str = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("UPDATE customers SET total_due = total_due - ? WHERE name = ?", (amount_to_clear, selected_due_cust))
            cursor.execute("INSERT INTO due_history (customer_name, amount_paid, date) VALUES (?, ?, ?)", (selected_due_cust, amount_to_clear, date_str))
            conn.commit()
            st.success("Payment Settle Done!")
            st.rerun()
    else: st.info("Perfect! No customer has any outstanding dues.")
    conn.close()
