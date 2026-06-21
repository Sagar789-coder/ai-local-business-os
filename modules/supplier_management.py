import streamlit as st
import pandas as pd
import urllib.parse
from database.db_manager import get_connection

def supplier_page():
    st.title("🚚 Supplier & Auto Ordering System")
    conn = get_connection()
    cursor = conn.cursor()
    
    tab1, tab2, tab3 = st.tabs(["👥 Manage Suppliers", "🤖 Auto Ordering Engine", "💳 Supplier Dues"])
    
    with tab1:
        st.subheader("Add / Edit Supplier")
        s_name = st.text_input("Supplier Name")
        s_phone = st.text_input("WhatsApp Number")
        if st.button("💾 Save Supplier"):
            if s_name and s_phone:
                try:
                    cursor.execute("INSERT INTO suppliers (name, phone, total_due) VALUES (?, ?, 0.0)", (s_name, s_phone))
                    conn.commit()
                    st.success(f"Supplier '{s_name}' added!")
                except: st.error("Supplier already exists.")
                
    with tab2:
        st.subheader("🤖 Low Stock Auto-Detection Engine")
        cursor.execute("SELECT * FROM products WHERE stock_quantity < 10")
        low_stock_prods = cursor.fetchall()
        
        if low_stock_prods:
            df_low = pd.DataFrame([dict(r) for r in low_stock_prods])
            st.dataframe(df_low[["name", "stock_quantity"]], use_container_width=True)
            target_prod = st.selectbox("Choose Low Stock Product", [r['name'] for r in low_stock_prods])
            
            cursor.execute("SELECT name, phone FROM suppliers")
            all_sups = cursor.fetchall()
            if all_sups:
                target_sup = st.selectbox("Select Target Supplier", [s['name'] for s in all_sups])
                sup_phone = [s['phone'] for s in all_sups if s['name'] == target_sup][0]
                if st.button("📦 Order बनाओ"):
                    po_msg = f"Purchase Order Draft:\nDear {target_sup},\nPlease supply ' {target_prod} ' as soon as possible."
                    st.link_button("💬 Send via WhatsApp", f"https://wa.me/{sup_phone}?text={urllib.parse.quote(po_msg)}")
        else: st.success("✅ All stock profiles are optimal.")

    with tab3:
        st.subheader("Supplier Outstandings")
        cursor.execute("SELECT name, total_due FROM suppliers")
        st.dataframe(pd.DataFrame([dict(r) for r in cursor.fetchall()]), use_container_width=True)
    conn.close()
