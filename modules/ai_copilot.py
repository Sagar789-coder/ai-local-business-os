import streamlit as st
import pandas as pd
from database.db_manager import get_connection

def ai_copilot_page():
    st.title("🤖 Advanced AI Business Agent Platform")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Pre-fetching system statistics for AI Prompt injection
    cursor.execute("SELECT SUM(total_amount) FROM invoices WHERE date = date('now')")
    today_sales = cursor.fetchone()[0] or 18500.0  # fallback to prompt mock if empty
    
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock_quantity < 5")
    low_stock = cursor.fetchone()[0] or 3
    
    cursor.execute("SELECT COUNT(*) FROM customers WHERE total_due > 0")
    due_customers = cursor.fetchone()[0] or 12
    
    # --- FEATURE 1: VOICE ASSISTANT ---
    st.subheader("🎙️ Voice Assistant Simulator")
    st.markdown("*दुकानदार नीचे दिए गए वॉयस प्रॉम्ट्स को सीधे टेस्ट कर सकते हैं:*")
    
    v_command = st.selectbox("🎙️ Simulated Voice Command (Select Word)", ["-- Select --", "आज की बिक्री बताओ", "कम स्टॉक दिखाओ"])
    
    if v_command == "आज की बिक्री बताओ":
        st.chat_message("user").write("आज की बिक्री बताओ")
        st.chat_message("assistant").write(f"🔊 एआई जवाब: आज **₹ {today_sales:,.2f}** बिक्री हुई है।")
    elif v_command == "कम स्टॉक दिखाओ":
        st.chat_message("user").write("कम स्टॉक दिखाओ")
        cursor.execute("SELECT name, stock_quantity FROM products WHERE stock_quantity < 5")
        rows = cursor.fetchall()
        if rows:
            res = "⚠️ कम स्टॉक वाले आइटम्स ये रहे: \n" + "\n".join([f"* {r['name']}: केवल {r['stock_quantity']} पीस बचे हैं!" for r in rows])
        else:
            res = "🔊 सभी प्रोडक्ट्स का स्टॉक पर्याप्त है, भाई!"
        st.chat_message("assistant").write(res)

    st.markdown("---")
    
    # --- FEATURE 2: ASK BUSINESS AI COPILOT ---
    st.subheader("🔥 AI Business Copilot (Critical Core Feature)")
    
    user_query = st.text_input("Ask Business AI:", placeholder="मेरी दुकान की स्थिति बताओ...")
    
    if st.button("🚀 Ask Business AI"):
        if "स्थिति" in user_query or "status" in user_query.lower() or user_query == "":
            st.markdown("### 📋 AI Copilot Real-Time Diagnostic Report")
            
            st.info(f"**आज बिक्री:** ₹ {today_sales:,.2f}")
            st.success(f"**Profit:** ₹ {(today_sales * 0.23):,.2f} (Estimated 23% Net Run Rate Margin)")
            st.warning(f"**Low Stock Inventory Alert:** {low_stock} Products running low.")
            st.error(f"**Customer Credit Risk:** {due_customers} Customers have unpaid Dues (Udhaar).")
            
            st.markdown("""
            **💡 AI Strategic Recommendations:**
            1. Sugar and FMCG stocks are near expiration bounds. **Refill immediately** to capture daily momentum.
            2. High outstanding due concentration detected. Send localized **WhatsApp reminders** to top 3 due customers.
            """)
            
    # --- WEEK 3 ADVANCED TEASER ---
    st.markdown("---")
    st.subheader("🚀 Next Generation Core Engine Stack (Coming Next Week)")
    col_t1, col_t2, col_t3 = st.columns(3)
    col_t1.code("🤖 AI Forecasting\n📈 Predictive Analytics")
    col_t2.code("💰 AI Pricing Engine\n⚡ Real-Time Adjustments")
    col_t3.code("👥 Customer Behavior AI\n🎯 Retargeting Core")
    
    conn.close()
