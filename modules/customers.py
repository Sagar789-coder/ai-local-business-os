import streamlit as st
import pandas as pd
from database.db_manager import get_connection

def customer_page():
    st.title("👥 Customer Management")
    conn = get_connection()
    cursor = conn.cursor()
    
    tab1, tab2, tab3 = st.tabs(["➕ Add / Edit Customer", "🔍 Search & View", "🗑️ Delete Customer"])
    
    with tab1:
        st.subheader("Add or Edit Customer Details")
        c_name = st.text_input("Customer Name", key="c_add_name")
        c_phone = st.text_input("Phone Number", key="c_add_phone")
        
        if st.button("💾 Save Customer"):
            if c_name and c_phone:
                try:
                    cursor.execute("INSERT INTO customers (name, phone) VALUES (?, ?)", (c_name, c_phone))
                    conn.commit()
                    st.success(f"Customer '{c_name}' added successfully!")
                    st.rerun()
                except:
                    # Update if already exists
                    cursor.execute("UPDATE customers SET name=? WHERE phone=?", (c_name, c_phone))
                    conn.commit()
                    st.success(f"Customer with phone {c_phone} updated successfully!")
                    st.rerun()
            else:
                st.error("Please fill all fields.")
                
    with tab2:
        st.subheader("Search Customer")
        search_q = st.text_input("Enter Name or Phone to Search")
        cursor.execute("SELECT * FROM customers")
        df = pd.DataFrame([dict(row) for row in cursor.fetchall()])
        
        if not df.empty:
            if search_q:
                df = df[df['name'].str.contains(search_q, case=False) | df['phone'].str.contains(search_q)]
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No customers found.")
            
    with tab3:
        st.subheader("Remove Customer")
        if not df.empty:
            to_delete = st.selectbox("Select Customer to Delete", df['name'].tolist())
            if st.button("❌ Delete Now"):
                cursor.execute("DELETE FROM customers WHERE name=?", (to_delete,))
                conn.commit()
                st.error(f"Customer '{to_delete}' removed.")
                st.rerun()
                
    conn.close()
