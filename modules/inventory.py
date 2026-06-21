import streamlit as st
import pandas as pd
from database.db_manager import get_connection

def inventory_page():
    st.title("📦 Product & Inventory Master")
    conn = get_connection()
    cursor = conn.cursor()
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Add / Update Product")
        p_name = st.text_input("Product Name")
        p_price = st.number_input("Selling Price (₹)", min_value=0.0)
        p_stock = st.number_input("Stock Quantity", min_value=0)
        
        if st.button("📦 Save Product"):
            if p_name:
                try:
                    cursor.execute("INSERT INTO products (name, selling_price, stock_quantity) VALUES (?, ?, ?)", (p_name, p_price, p_stock))
                    conn.commit()
                    st.success("Product Saved!")
                    st.rerun()
                except:
                    cursor.execute("UPDATE products SET selling_price=?, stock_quantity=? WHERE name=?", (p_price, p_stock, p_name))
                    conn.commit()
                    st.success("Product Inventory Updated!")
                    st.rerun()
                    
    with col2:
        st.subheader("Current Stock List")
        cursor.execute("SELECT * FROM products")
        st.dataframe(pd.DataFrame([dict(row) for row in cursor.fetchall()]), use_container_width=True)
    conn.close()
