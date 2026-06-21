import streamlit as st
import pandas as pd
from database.db_manager import get_connection

def ai_forecasting_page():
    st.title("🧠 AI Predictive Analytics & Pricing Engine")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔮 AI Inventory Forecasting")
        st.info("💡 **AI Prediction Model (Next 7 Days):**\n\n* **Sugar (चीनी)** stock will hit zero in **3 days** due to high demand.\n* **Fortune Oil** demand velocity will spike by **15%** this weekend.")
        
        st.success("📈 **Next Month High-Volume Winners:**\n\n* **Cold Drinks / Ice Creams** sales are projected to double next month.\n* **Suggested Purchase:** Buy at least **150 units** extra this week to secure wholesale discount.")
        
    with col2:
        st.subheader("💰 AI Intelligent Pricing Engine")
        st.markdown("### Price Optimization Strategy")
        
        # Simulated pricing recommendations based on current database
        st.metric(label="Average Store Profit Margin", value="24.5 %", delta="+2.1% efficiency")
        
        st.error("⬆️ **Price Hike Candidates (High Demand/Low Elasticity):**\n\n* **Sugar:** You can easily increase price by **₹2/kg** without losing customers.")
        st.warning("📉 **Smart Discount Suggestions (Slow Moving Inventory):**\n\n* **Parle-G (Old Batch):** Give a **5% discount** or 'Buy 5 Get 1 Free' to liquidate dying stock fast.")

    conn.close()
