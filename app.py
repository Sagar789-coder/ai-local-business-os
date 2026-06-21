import streamlit as st
from database.db_manager import init_db
from modules.dashboard import dashboard_page
from modules.billing import billing_page
from modules.ai_copilot_pro import ai_copilot_pro_page
from modules.supplier_management import supplier_page
from modules.expenses import expenses_page
from modules.due_payments import due_payments_page
from modules.inventory import inventory_page
from modules.customers import customer_page
from modules.saas_vision_ceo import saas_vision_ceo_page

# 1. Global Page Setup
st.set_page_config(page_title="AI Business OS Pro", layout="wide", page_icon="🔥")

# Initialize Database
init_db()

# 2. THEME SWITCHER LOGIC (Sidebar Control)
st.sidebar.title("🎨 Theme Control")
theme_choice = st.sidebar.selectbox("Choose UI Theme:", ["Night Mode (Dark)", "Day Mode (Light)"])

# 3. Injecting Dynamic CSS based on User Selection
if theme_choice == "Night Mode (Dark)":
    st.markdown("""
    <style>
        .stApp {
            background-color: #121212 !important;
            color: #FFFFFF !important;
        }
        [data-testid="stSidebar"] {
            background-color: #1A1A1A !important;
            border-right: 1px solid #2D2D2D !important;
        }
        h1, h2, h3 {
            color: #00E676 !important; /* Neon Green */
        }
        .stButton>button {
            background-color: #2979FF !important; /* Electric Blue */
            color: #FFFFFF !important;
        }
        .stButton>button:hover {
            background-color: #00E676 !important;
            box-shadow: 0px 0px 15px rgba(0, 230, 118, 0.6) !important;
        }
        [data-testid="stDataFrame"] {
            background-color: #1E1E1E !important;
            border: 1px solid #2D2D2D !important;
        }
    </style>
    """, unsafe_allow_html=True)
else:
    # ☀️ Day Mode (Light Theme) Styles
    st.markdown("""
    <style>
        .stApp {
            background-color: #FAFAFA !important;
            color: #212121 !important;
        }
        [data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid #E0E0E0 !important;
        }
        /* Light mode headings in Corporate Deep Blue */
        h1, h2, h3 {
            color: #1A237E !important; 
            font-weight: 700 !important;
        }
        /* Buttons in Light Mode */
        .stButton>button {
            background-color: #1A237E !important;
            color: #FFFFFF !important;
            border-radius: 8px !important;
        }
        .stButton>button:hover {
            background-color: #2979FF !important;
            box-shadow: 0px 4px 10px rgba(41, 121, 255, 0.3) !important;
        }
        [data-testid="stDataFrame"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E0E0E0 !important;
        }
        /* Form inputs visibility fix for light mode */
        .stTextInput>div>div>input, .stSelectbox>div>div>div {
            color: #212121 !important;
            background-color: #F5F5F5 !important;
        }
    </style>
    """, unsafe_allow_html=True)

# 4. Main Core System Navigation
st.sidebar.markdown("---")
st.sidebar.title("🚀 Navigation Hub")

menu_selection = st.sidebar.radio("Go to System Module:", [
    "🏢 SaaS Enterprise & AI CEO",
    "📊 Smart POS Billing Counter",
    "🚀 AI Copilot Pro Core",
    "🚚 Supplier & Auto Ordering",
    "💸 Expense Ledger Matrix",
    "💳 Credit/Udhaar Balance Book",
    "📦 Product Inventory Master",
    "👥 Customer Database CRM"
])

# 5. Application Routing Protocols
if menu_selection == "🏢 SaaS Enterprise & AI CEO":
    saas_vision_ceo_page()
elif menu_selection == "📊 Smart POS Billing Counter":
    billing_page()
elif menu_selection == "🚀 AI Copilot Pro Core":
    ai_copilot_pro_page()
elif menu_selection == "🚚 Supplier & Auto Ordering":
    supplier_page()
elif menu_selection == "💸 Expense Ledger Matrix":
    expenses_page()
elif menu_selection == "💳 Credit/Udhaar Balance Book":
    due_payments_page()
elif menu_selection == "📦 Product Inventory Master":
    inventory_page()
elif menu_selection == "👥 Customer Database CRM":
    customer_page()
