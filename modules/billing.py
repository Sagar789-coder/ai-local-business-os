import streamlit as st
import pandas as pd
from datetime import datetime
from database.db_manager import get_connection
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
import os
import urllib.parse

def generate_pdf(invoice_id, customer_name, cart, total, paid, due):
    os.makedirs("reports", exist_ok=True)
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 750, "AI LOCAL BUSINESS OPERATING SYSTEM")
    p.setFont("Helvetica", 12)
    p.drawString(100, 730, f"Invoice No: # {invoice_id}")
    p.drawString(100, 710, f"Customer: {customer_name}")
    p.drawString(100, 690, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    p.line(100, 675, 500, 675)
    
    y = 650
    p.drawString(100, y, "Product")
    p.drawString(300, y, "Qty")
    p.drawString(400, y, "Subtotal")
    y -= 20
    
    p.setFont("Helvetica", 10)
    for item in cart:
        p.drawString(100, y, str(item['name']))
        p.drawString(300, y, str(item['qty']))
        p.drawString(400, y, f"Rs. {item['subtotal']}")
        y -= 20
        
    p.line(100, y+10, 500, y+10)
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, y, f"Total Amount: Rs. {total}")
    p.drawString(100, y-20, f"Amount Paid: Rs. {paid}")
    p.drawString(100, y-40, f"Due Amount (Udhaar): Rs. {due}")
    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer

def billing_page():
    st.title("🛒 POS Billing Counter & WhatsApp Dispatch")
    
    if "cart" not in st.session_state:
        st.session_state.cart = []
        
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT name, phone FROM customers")
    cust_rows = cursor.fetchall()
    cust_dict = {r['name']: r['phone'] for r in cust_rows}
    cust_list = ["Walk-in Customer"] + list(cust_dict.keys())
    
    cursor.execute("SELECT * FROM products WHERE stock_quantity > 0")
    prod_dict = {r['name']: r for r in cursor.fetchall()}
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Add Items")
        selected_cust = st.selectbox("Select Customer", cust_list)
        
        if prod_dict:
            selected_prod = st.selectbox("Select Product", list(prod_dict.keys()))
            current_prod = prod_dict[selected_prod]
            
            st.info(f"Price: Rs. {current_prod['selling_price']} | Stock: {current_prod['stock_quantity']}")
            qty = st.number_input("Quantity", min_value=1, max_value=int(current_prod['stock_quantity']), value=1)
            
            if st.button("➕ Add to Cart"):
                st.session_state.cart.append({
                    "id": current_prod['product_id'],
                    "name": selected_prod,
                    "qty": qty,
                    "price": current_prod['selling_price'],
                    "subtotal": current_prod['selling_price'] * qty
                })
                st.success(f"Added {selected_prod}!")
                st.rerun()
        else:
            st.warning("Out of stock completely.")
            
    with col2:
        st.subheader("Invoice Settlement")
        if st.session_state.cart:
            cart_df = pd.DataFrame(st.session_state.cart)
            st.dataframe(cart_df[["name", "qty", "subtotal"]], use_container_width=True)
            
            total_amount = cart_df["subtotal"].sum()
            st.write(f"### Total Bill: Rs. {total_amount}")
            
            amount_paid = st.number_input("Amount Paid", min_value=0.0, max_value=float(total_amount), value=float(total_amount))
            due_amount = total_amount - amount_paid
            st.warning(f"Due Balance (Udhaar): Rs. {due_amount}")
            
            payment_mode = "Cash/UPI" if due_amount == 0 else "Credit (Udhaar)"
            
            if st.button("💾 Finalize & Punch Invoice"):
                date_str = datetime.now().strftime("%Y-%m-%d")
                
                # Insert Invoice
                cursor.execute("""
                    INSERT INTO invoices (customer_name, total_amount, payment_mode, amount_paid, due_amount, date)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (selected_cust, total_amount, payment_mode, amount_paid, due_amount, date_str))
                invoice_id = cursor.lastrowid
                
                # Update Stock
                for item in st.session_state.cart:
                    cursor.execute("INSERT INTO invoice_items (invoice_id, product_name, quantity, subtotal) VALUES (?, ?, ?, ?)",
                                   (invoice_id, item['name'], item['qty'], item['subtotal']))
                    cursor.execute("UPDATE products SET stock_quantity = stock_quantity - ? WHERE product_id = ?", 
                                   (item['qty'], item['id']))
                
                # Update Customer Due Balance
                if due_amount > 0 and selected_cust != "Walk-in Customer":
                    cursor.execute("UPDATE customers SET total_due = total_due + ? WHERE name = ?", (due_amount, selected_cust))
                    
                conn.commit()
                
                # Generate PDF & WhatsApp Trigger Data
                pdf_buffer = generate_pdf(invoice_id, selected_cust, st.session_state.cart, total_amount, amount_paid, due_amount)
                st.session_state.last_bill_pdf = pdf_buffer
                st.session_state.last_bill_id = invoice_id
                
                # Prepare WhatsApp Link
                if selected_cust != "Walk-in Customer":
                    cust_phone = cust_dict[selected_cust]
                    msg = f"Hello {selected_cust}, your invoice #{invoice_id} of Rs. {total_amount} is generated. Amount Paid: Rs. {amount_paid}. Balance Due: Rs. {due_amount}. Thank you!"
                    st.session_state.wa_link = f"https://wa.me/{cust_phone}?text={urllib.parse.quote(msg)}"
                else:
                    st.session_state.wa_link = None
                    
                st.session_state.cart = []
                st.rerun()
        else:
            st.info("Basket is currently empty.")
            
        if "last_bill_id" in st.session_state:
            st.success(f"Invoice #{st.session_state.last_bill_id} Punched!")
            st.download_button("📥 Download PDF Bill", st.session_state.last_bill_pdf, f"Bill_{st.session_state.last_bill_id}.pdf", "application/pdf")
            
            if st.session_state.wa_link:
                st.link_button("💬 Send on WhatsApp", st.session_state.wa_link)
                
    conn.close()
