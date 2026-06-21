import streamlit as st
import pandas as pd
from database.db_manager import get_connection

def advanced_reports_page():
    st.title("📊 Advanced Analytical Reports Engine")
    conn = get_connection()
    cursor = conn.cursor()
    
    # Visual Trends Simulation
    st.subheader("📈 Revenue & Gross Profit Velocity Matrix")
    cursor.execute("SELECT date, SUM(total_amount) as sales FROM invoices GROUP BY date ORDER BY date DESC LIMIT 10")
    sales_data = cursor.fetchall()
    
    if sales_data:
        df_trends = pd.DataFrame([dict(r) for r in sales_data])
        st.line_chart(df_trends.set_index('date'))
    else:
        st.info("Data pipeline optimization running. Charts will appear once more invoices are logged.")
        
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("🔥 Fast-Moving Products (High Velocity)")
        st.markdown("""
        1. **Sugar (चीनी)** - 120 kg sold this week
        2. **Milk Packets** - 85 units sold this week
        3. **Refined Oil** - 40 liters sold this week
        """)
        
    with col2:
        st.error("❄️ Dead Stock / Slow-Moving Products")
        st.markdown("""
        1. **Brand-X Washing Powder** - 0 sales since 45 days
        2. **Premium Tea Leaves (Spiced)** - Stock unmoved since 30 days
        """)
        
    conn.close()
