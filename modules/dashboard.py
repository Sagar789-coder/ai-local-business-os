import streamlit as st
import pandas as pd
from datetime import datetime
from database.db_manager import get_connection

def dashboard_page():
    st.title("📊 Smart Business Operating Dashboard")
    conn = get_connection()
    cursor = conn.cursor()
    
    current_date = datetime.now().strftime("%Y-%m-%d")
    current_month = datetime.now().strftime("%Y-%m")
    current_year = datetime.now().strftime("%Y")
    
    # Financial Logic
    cursor.execute("SELECT SUM(total_amount) as s FROM invoices WHERE date = ?", (current_date,))
    today_sales = cursor.fetchone()['s'] or 0.0
    cursor.execute("SELECT SUM(total_amount) as s FROM invoices WHERE date LIKE ?", (f"{current_month}%",))
    monthly_sales = cursor.fetchone()['s'] or 0.0
    cursor.execute("SELECT SUM(total_amount) as s FROM invoices WHERE date LIKE ?", (f"{current_year}%",))
    yearly_sales = cursor.fetchone()['s'] or 0.0
    
    cursor.execute("SELECT SUM(amount) as e FROM expenses WHERE date = ?", (current_date,))
    today_exp = cursor.fetchone()['e'] or 0.0
    cursor.execute("SELECT SUM(amount) as e FROM expenses WHERE date LIKE ?", (f"{current_month}%",))
    monthly_exp = cursor.fetchone()['e'] or 0.0
    cursor.execute("SELECT SUM(amount) as e FROM expenses WHERE date LIKE ?", (f"{current_year}%",))
    yearly_exp = cursor.fetchone()['e'] or 0.0
    
    today_profit = today_sales - today_exp
    monthly_profit = monthly_sales - monthly_exp
    yearly_profit = yearly_sales - yearly_exp
    
    st.subheader("💰 Real-Time Profit & Loss Financial Matrix")
    c1, c2, c3 = st.columns(3)
    c1.metric("Today Sales", f"₹ {today_sales:,.2f}")
    c2.metric("Today Expense", f"₹ {today_exp:,.2f}")
    c3.metric("Daily Profit", f"₹ {today_profit:,.2f}")
    
    st.markdown("---")
    st.subheader("🗓️ Calendar Performance Overview")
    cx, cy, cz = st.columns(3)
    cx.metric("Monthly Expense", f"₹ {monthly_exp:,.2f}")
    cy.metric("Monthly Profit", f"₹ {monthly_profit:,.2f}")
    cz.metric("Yearly Profit", f"₹ {yearly_profit:,.2f}")
    
    st.markdown("---")
    st.subheader("💡 AI Core Business Health")
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock_quantity < 5")
    low_stock_count = cursor.fetchone()[0]
    
    base_score = 75
    if monthly_sales > monthly_exp and monthly_sales > 0:
        base_score += 10
    if low_stock_count == 0:
        base_score += 5
    else:
        base_score -= min(10, low_stock_count * 2)
        
    st.metric(label="Business Health Score", value=f"{max(10, min(100, base_score))} / 100")
    conn.close()
