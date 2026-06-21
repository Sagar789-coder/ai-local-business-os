import sqlite3
import os

DB_PATH = os.path.join("database", "business.db")

def get_connection():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Existing Tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL UNIQUE,
            total_due REAL DEFAULT 0.0
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            selling_price REAL NOT NULL,
            stock_quantity INTEGER NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            total_amount REAL NOT NULL,
            payment_mode TEXT NOT NULL,
            amount_paid REAL NOT NULL,
            due_amount REAL DEFAULT 0.0,
            date TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER,
            product_name TEXT,
            quantity INTEGER,
            subtotal REAL,
            FOREIGN KEY(invoice_id) REFERENCES invoices(invoice_id)
        )
    """)
    
    # --- NEW TABLES ---
    # 5. Expenses Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL, -- Rent, Electricity, Salary, Fuel, Other Expense
            amount REAL NOT NULL,
            notes TEXT,
            date TEXT NOT NULL
        )
    """)
    
    # 6. Due Payments History Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS due_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            amount_paid REAL NOT NULL,
            date TEXT NOT NULL
        )
    """)
    
    # 7. Suppliers Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL UNIQUE,
            company_name TEXT,
            total_due REAL DEFAULT 0.0
        )
    """)

    # 8. Product-Supplier Link & Purchase Price
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_suppliers (
            link_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            supplier_id INTEGER,
            purchase_price REAL NOT NULL,
            FOREIGN KEY(product_id) REFERENCES products(product_id),
            FOREIGN KEY(supplier_id) REFERENCES suppliers(supplier_id)
        )
    """)

    # 9. Coupons/Offers Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS coupons (
            coupon_id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            discount_percent REAL NOT NULL,
            expiry_date TEXT
        )
    """)
    
    conn.commit()
    conn.close()
