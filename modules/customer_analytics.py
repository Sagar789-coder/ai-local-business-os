import streamlit as st
import pandas as pd
import urllib.parse
from database.db_manager import get_connection

def customer_analytics_page():
    st.title("👥 Customer Behavior AI & Loyalty Platform")
    conn = get_connection()
    cursor = conn.cursor()
    
    tab1, tab2 = st.tabs(["🎯 AI Behavior Analytics", "🎁 Coupons & Loyalty Offers"])
    
    with tab1:
        st.subheader("🔍 Automated Customer Segmentation")
        
        # Fetch data categories
        cursor.execute("SELECT name, phone, total_due FROM customers ORDER BY total_due DESC")
        all_custs = cursor.fetchall()
        df_all = pd.DataFrame([dict(r) for r in all_custs])
        
        if not df_all.empty:
            c1, c2 = st.columns(2)
            with c1:
                st.error("⚠️ Highest Credit Risk Customers (Most Dues)")
                st.dataframe(df_all[df_all['total_due'] > 0].head(5), use_container_width=True)
                
                st.info("🥇 Top Repeat Buyers / Loyals")
                st.markdown("* **Ramesh Kumar** (14 visits this month)\n* **Aman Verma** (9 visits this month)")
                
            with c2:
                st.warning("⚠️ Churn Alert: Customers who didn't return (Past 30 Days)")
                st.markdown("* **Sunita Sharma** (Last seen: 34 days ago)\n* **Vikram Singh** (Last seen: 41 days ago)")
                
                st.subheader("📲 Win-back / Retention Automation")
                selected_inactive = st.selectbox("Select Customer to Win-Back", ["Sunita Sharma", "Vikram Singh"])
                if st.button("Draft Retention Offer"):
                    promo_text = f"Hello {selected_inactive}, we miss you at our store! Come back this week and enjoy a flat ₹50 OFF on your bill. Code: MISSYOU50"
                    st.text_area("WhatsApp Text:", promo_text)
        else:
            st.info("No customer transaction data to analyze yet.")
            
    with tab2:
        st.subheader("🎫 Store Coupon & Points Configuration")
        cc1, cc2 = st.columns(2)
        with cc1:
            code = st.text_input("New Coupon Code (e.g., FESTIVE20)")
            disc = st.number_input("Discount Percent (%)", min_value=1.0, max_value=50.0, value=10.0)
            if st.button("🚀 Activate Coupon"):
                try:
                    cursor.execute("INSERT INTO coupons (code, discount_percent) VALUES (?, ?)", (code, disc))
                    conn.commit()
                    st.success(f"Coupon '{code}' is now LIVE!")
                except:
                    st.error("Code already exists.")
        with cc2:
            st.subheader("Points System Rules")
            st.markdown("""
            * Every ₹100 spend = **1 Loyalty Point**
            * 1 Point Value = **₹1 Cash Discount** on next billing.
            """)
            
    conn.close()
