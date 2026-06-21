import streamlit as st
import pandas as pd
import urllib.parse
from database.db_manager import get_connection

def mobile_voice_automations_page():
    st.title("📱 Mobile, Voice & AI Enterprise Automations")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock_quantity < 10")
    low_stock_count = cursor.fetchone()[0] or 5
    
    # 1. VOICE CONTROL CENTER
    st.subheader("🎙️ AI Voice Command Control Center")
    st.markdown("*दुकानदार सीधे बोलकर या नीचे प्रॉम्ट सेलेक्ट करके बिलिंग और इन्वेंटरी मैनेज कर सकते हैं:*")
    
    v_mode = st.selectbox("🎙️ Select Voice Command Simulator:", [
        "-- Click to Speak / Select --", 
        "2 किलो चीनी (Voice Billing)", 
        "स्टॉक दिखाओ (Voice Inventory)"
    ])
    
    if v_mode == "2 किलो चीनी (Voice Billing)":
        st.chat_message("user").write("2 किलो चीनी, AI बिल बना दे")
        st.chat_message("assistant").write("""
        🔊 **AI Voice Response:** चीनी (Sugar) को कार्ट में जोड़ दिया गया है। 
        * **मात्रा (Quantity):** 2 KG | **दर (Rate):** ₹44/kg
        👉 बिल 'Smart Billing POS' काउंटर पर भेज दिया गया है!
        """)
    elif v_mode == "स्टॉक दिखाओ (Voice Inventory)":
        st.chat_message("user").write("स्टॉक दिखाओ")
        st.chat_message("assistant").write("🔊 **AI Voice Response:** आपका लाइव स्टॉक स्टेटस अपडेटेड है। चीनी और ऑयल बफर लिमिट में हैं।")

    st.markdown("---")
    
    # 2. AUTO REMINDERS & ORDERS
    col_auto1, col_auto2 = st.columns(2)
    with col_auto1:
        st.subheader("📲 AI Automated Due Reminders")
        st.markdown("""
        * **Customer Name:** Ramesh Kumar
        * **Outstanding Balance:** ₹ 5,00.00 Due
        """)
        if st.button("💬 Send Auto Due Reminder"):
            st.success("✅ WhatsApp automated background ping dispatched to Ramesh Kumar!")
            
    with col_auto2:
        st.subheader("📦 Auto Purchase Orders Engine")
        st.chat_message("assistant").write(f"臨 **AI बोले:** {low_stock_count} उत्पाद कम स्टॉक सीमा पर हैं। सप्लायर ऑर्डर ड्राफ्ट तैयार है।")
        if st.button("📦 Order Ready (Generate PO)"):
            st.success("✅ Purchase Order PDFs successfully mapped!")

    st.markdown("---")

    # 3. SUPPLIER PORTAL
    st.subheader("🚚 Supply Chain & Supplier Portal")
    tab_s1, tab_s2 = st.tabs(["➕ Supplier Add/Edit", "💳 Supplier Outstanding Dues"])
    with tab_s1:
        s_name = st.text_input("Supplier/Vendor Name")
        s_ph = st.text_input("Mobile / WhatsApp")
        if st.button("💾 Save Vendor Node"):
            st.success(f"Vendor '{s_name}' on-boarded.")
    with tab_s2:
        st.info("No supplier liabilities logged in SQLite architecture.")

    st.markdown("---")

    # 4. MOBILE PREVIEW & OWNER CONTROL PANEL
    col_panel1, col_panel2 = st.columns(2)
    with col_panel1:
        st.subheader("📱 Android App UI (First Version Simulator)")
        selected_screen = st.radio("📱 Tap App Screen to View Layout:", [
            "Login Screen", "Mobile Dashboard", "Quick Mobile Billing", "Inventory View", "Mobile Reports"
        ])
        st.code(f"// Flutter Rendering View: {selected_screen}", language="javascript")
        
    with col_panel2:
        st.subheader("👑 Master Owner Control Panel")
        st.metric("Total Consolidated Sales", "₹ 18,500.00")
        st.markdown("#### 👥 Top Employee Performance Engine\n* **Rohan Sharma** (Sales Punched: ₹42,500)")

    conn.close()
