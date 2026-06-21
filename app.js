// --- APP STATE INITIALIZATION (Local Storage) ---
function getStorage(key, defaultValue) {
  const data = localStorage.getItem(key);
  return data ? JSON.parse(data) : defaultValue;
}

function setStorage(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}

// Global databases
let customers = getStorage('customers', [
  { customer_id: "CUST-101", name: "Rajesh Kumar", phone: "9876543210", points: 45 },
  { customer_id: "CUST-102", name: "Anjali Sharma", phone: "9812345678", points: 20 },
  { customer_id: "CUST-103", name: "Amit Patel", phone: "9123456789", points: 60 }
]);

let products = getStorage('products', [
  { product_id: "PROD-101", name: "Fortune Oil", selling_price: 180, stock_quantity: 25 },
  { product_id: "PROD-102", name: "Parle-G", selling_price: 10, stock_quantity: 120 },
  { product_id: "PROD-103", name: "Amul Butter 100g", selling_price: 55, stock_quantity: 40 },
  { product_id: "PROD-104", name: "Aashirvaad Atta 5kg", selling_price: 260, stock_quantity: 15 },
  { product_id: "PROD-105", name: "Tata Salt 1kg", selling_price: 28, stock_quantity: 80 }
]);

let invoices = getStorage('invoices', [
  { invoice_id: "INV-1001", customer_name: "Rajesh Kumar", total_amount: 235.00, payment_mode: "UPI", date: "2026-06-21 10:15" },
  { invoice_id: "INV-1002", customer_name: "Walk-in Customer", total_amount: 110.00, payment_mode: "Cash", date: "2026-06-21 11:30" },
  { invoice_id: "INV-1003", customer_name: "Anjali Sharma", total_amount: 520.00, payment_mode: "Udhaar", date: "2026-06-21 13:02" }
]);

let invoice_items = getStorage('invoice_items', [
  { invoice_id: "INV-1001", product_name: "Amul Butter 100g", quantity: 1, subtotal: 55.00 },
  { invoice_id: "INV-1001", product_name: "Fortune Oil", quantity: 1, subtotal: 180.00 },
  { invoice_id: "INV-1002", product_name: "Amul Butter 100g", quantity: 2, subtotal: 110.00 },
  { invoice_id: "INV-1003", product_name: "Aashirvaad Atta 5kg", quantity: 2, subtotal: 520.00 }
]);

let expenses = getStorage('expenses', [
  { expense_id: "EXP-101", title: "Shop Electricity Bill", amount: 1450.00, category: "Electricity", date: "2026-06-20" },
  { expense_id: "EXP-102", title: "Distributor Soap Bulk Pay", amount: 2200.00, category: "Supplier Payment", date: "2026-06-19" },
  { expense_id: "EXP-103", title: "Monthly Shop Rent", amount: 8000.00, category: "Rent", date: "2026-06-01" }
]);

let cart = [];
let lastPunchedInvoice = null;
let chartInstance = null;

// Synchronize storage
function syncDatabase() {
  setStorage('customers', customers);
  setStorage('products', products);
  setStorage('invoices', invoices);
  setStorage('invoice_items', invoice_items);
  setStorage('expenses', expenses);
}

// --- VIEW NAVIGATION ROUTER ---
function switchPage(pageId) {
  // Toggle Active Links
  document.querySelectorAll('.nav-link').forEach(link => {
    link.classList.remove('active');
    if (link.getAttribute('onclick').includes(pageId)) {
      link.classList.add('active');
    }
  });

  // Toggle Sections with smooth transition classes
  document.querySelectorAll('.page-section').forEach(section => {
    section.classList.remove('active');
  });

  const activeSection = document.getElementById(pageId);
  if (activeSection) {
    activeSection.classList.add('active');
  }

  // Refresh page data
  refreshViewData(pageId);
}

function refreshViewData(pageId) {
  switch (pageId) {
    case 'dashboard':
      renderDashboard();
      break;
    case 'billing':
      renderPOSCounter();
      break;
    case 'inventory':
      renderInventoryTable();
      break;
    case 'crm':
      renderCRMTable();
      break;
    case 'expenses':
      renderExpensesTable();
      break;
    case 'ai':
      renderAISimulator();
      break;
  }
}

// --- 1. DASHBOARD PAGE LOGIC ---
function renderDashboard() {
  // Metrics calculation
  const totalSales = invoices.reduce((sum, inv) => sum + Number(inv.total_amount), 0);
  const totalCust = customers.length;
  const totalExp = expenses.reduce((sum, exp) => sum + Number(exp.amount), 0);
  const netProfit = totalSales - totalExp;

  document.getElementById('dashboard-sales').innerText = `Rs. ${totalSales.toFixed(2)}`;
  document.getElementById('dashboard-customers').innerText = totalCust;
  document.getElementById('dashboard-expenses').innerText = `Rs. ${totalExp.toFixed(2)}`;
  document.getElementById('dashboard-profit').innerText = `Rs. ${netProfit.toFixed(2)}`;

  // Populate recent invoices table
  const tbody = document.getElementById('recent-invoices-tbody');
  tbody.innerHTML = '';

  const reversedInvoices = [...invoices].reverse().slice(0, 5);
  if (reversedInvoices.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" style="text-align: center; color: var(--text-muted);">No sales recorded yet.</td></tr>`;
  } else {
    reversedInvoices.forEach(inv => {
      tbody.innerHTML += `
        <tr>
          <td><strong style="color: var(--cyan);">${inv.invoice_id}</strong></td>
          <td>${inv.customer_name}</td>
          <td>Rs. ${Number(inv.total_amount).toFixed(2)}</td>
        </tr>
      `;
    });
  }

  // Set Current Date
  const dateOptions = { year: 'numeric', month: 'long', day: 'numeric' };
  document.getElementById('current-date').innerText = new Date().toLocaleDateString('en-US', dateOptions);

  // Render/Update Chart.js graphs
  renderDashboardCharts(totalSales, totalExp);
}

function renderDashboardCharts(totalSales, totalExp) {
  const ctx = document.getElementById('salesExpensesChart').getContext('2d');

  if (chartInstance) {
    chartInstance.destroy();
  }

  // Pre-calculate sales/expense summaries for chart
  const categories = {};
  expenses.forEach(e => {
    categories[e.category] = (categories[e.category] || 0) + Number(e.amount);
  });

  const salesByPayment = { Cash: 0, UPI: 0, Udhaar: 0 };
  invoices.forEach(i => {
    salesByPayment[i.payment_mode] = (salesByPayment[i.payment_mode] || 0) + Number(i.total_amount);
  });

  chartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Overall Sales', 'Overall Expenses', 'Cash Sales', 'UPI Sales', 'Store Udhaar'],
      datasets: [{
        label: 'Financial Performance (Rs.)',
        data: [totalSales, totalExp, salesByPayment.Cash, salesByPayment.UPI, salesByPayment.Udhaar],
        backgroundColor: [
          'rgba(6, 182, 212, 0.75)',  // Cyan for total sales
          'rgba(239, 68, 68, 0.75)',  // Red for total expenses
          'rgba(16, 185, 129, 0.7)',  // Green for Cash Sales
          'rgba(99, 102, 241, 0.7)',  // Purple/Indigo for UPI
          'rgba(245, 158, 11, 0.7)'   // Amber for Udhaar
        ],
        borderColor: [
          'var(--cyan)',
          'var(--danger)',
          'var(--success)',
          'var(--accent-primary)',
          'var(--warning)'
        ],
        borderWidth: 1.5,
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false
        }
      },
      scales: {
        y: {
          grid: {
            color: 'rgba(255, 255, 255, 0.05)'
          },
          ticks: {
            color: '#94a3b8'
          }
        },
        x: {
          grid: {
            display: false
          },
          ticks: {
            color: '#94a3b8'
          }
        }
      }
    }
  });
}

// --- 2. BILLING & CART PAGE LOGIC ---
function renderPOSCounter() {
  // Populate Customer Select Box
  const custSelect = document.getElementById('pos-customer-select');
  custSelect.innerHTML = `<option value="Walk-in Customer">Walk-in Customer</option>`;
  customers.forEach(c => {
    custSelect.innerHTML += `<option value="${c.name}">${c.name} (${c.phone})</option>`;
  });

  // Populate Product Select Box
  const prodSelect = document.getElementById('pos-product-select');
  prodSelect.innerHTML = '';
  if (products.length === 0) {
    prodSelect.innerHTML = `<option value="">No products in inventory</option>`;
  } else {
    products.forEach(p => {
      prodSelect.innerHTML += `<option value="${p.name}">${p.name}</option>`;
    });
  }

  updatePOSProductDetails();
  renderCartTable();
}

function updatePOSProductDetails() {
  const prodSelect = document.getElementById('pos-product-select');
  const detailsBox = document.getElementById('pos-product-details');
  const qtyInput = document.getElementById('pos-quantity-input');

  if (!prodSelect.value) {
    detailsBox.innerText = 'Price: Rs. 0.00 | Available Stock: 0';
    return;
  }

  const selectedProd = products.find(p => p.name === prodSelect.value);
  if (selectedProd) {
    detailsBox.innerHTML = `💵 Price: <strong>Rs. ${selectedProd.selling_price.toFixed(2)}</strong> | 📦 Available Stock: <strong>${selectedProd.stock_quantity}</strong>`;
    qtyInput.max = selectedProd.stock_quantity > 0 ? selectedProd.stock_quantity : 1;
    qtyInput.value = 1;
  }
}

function addItemToCart() {
  const prodSelect = document.getElementById('pos-product-select');
  const qtyInput = document.getElementById('pos-quantity-input');

  if (!prodSelect.value) return;

  const selectedProd = products.find(p => p.name === prodSelect.value);
  const qty = parseInt(qtyInput.value);

  if (!selectedProd) return;

  if (selectedProd.stock_quantity <= 0) {
    alert("This product is currently out of stock!");
    return;
  }

  if (qty > selectedProd.stock_quantity) {
    alert(`Insufficient Stock! Only ${selectedProd.stock_quantity} units available.`);
    return;
  }

  // Check if item already exists in cart
  const existingCartItem = cart.find(item => item.product_id === selectedProd.product_id);
  if (existingCartItem) {
    const totalQty = existingCartItem.qty + qty;
    if (totalQty > selectedProd.stock_quantity) {
      alert(`Cannot add that quantity. Total in cart (${totalQty}) exceeds stock (${selectedProd.stock_quantity}).`);
      return;
    }
    existingCartItem.qty = totalQty;
    existingCartItem.subtotal = existingCartItem.qty * existingCartItem.price;
  } else {
    cart.push({
      product_id: selectedProd.product_id,
      name: selectedProd.name,
      qty: qty,
      price: selectedProd.selling_price,
      subtotal: qty * selectedProd.selling_price
    });
  }

  renderCartTable();
  qtyInput.value = 1;
}

function removeCartItem(index) {
  cart.splice(index, 1);
  renderCartTable();
}

function renderCartTable() {
  const tbody = document.getElementById('cart-items-tbody');
  const emptyState = document.getElementById('cart-empty-state');
  tbody.innerHTML = '';

  if (cart.length === 0) {
    emptyState.style.display = 'flex';
  } else {
    emptyState.style.display = 'none';
    cart.forEach((item, index) => {
      tbody.innerHTML += `
        <tr>
          <td>${item.name}</td>
          <td>${item.qty}</td>
          <td>Rs. ${item.price.toFixed(2)}</td>
          <td><strong>Rs. ${item.subtotal.toFixed(2)}</strong></td>
          <td>
            <button class="btn btn-secondary" style="padding: 6px 10px; color: var(--danger);" onclick="removeCartItem(${index})">
              <i data-lucide="trash-2" style="width: 14px; height: 14px;"></i>
            </button>
          </td>
        </tr>
      `;
    });
  }

  const cartTotal = cart.reduce((sum, item) => sum + item.subtotal, 0);
  document.getElementById('cart-total-display').innerText = `Rs. ${cartTotal.toFixed(2)}`;
  lucide.createIcons();
}

function punchInvoice() {
  if (cart.length === 0) {
    alert("Cannot log an empty invoice. Add items to your cart first.");
    return;
  }

  const selectedCust = document.getElementById('pos-customer-select').value;
  const paymentMode = document.getElementById('pos-payment-mode').value;
  const totalAmt = cart.reduce((sum, item) => sum + item.subtotal, 0);
  const invId = `INV-${invoices.length + 1001}`;
  const punchDate = new Date().toLocaleString();

  // Deduct inventory counts & save item specifics
  cart.forEach(item => {
    const prod = products.find(p => p.product_id === item.product_id);
    if (prod) {
      prod.stock_quantity -= item.qty;
    }

    invoice_items.push({
      invoice_id: invId,
      product_name: item.name,
      quantity: item.qty,
      subtotal: item.subtotal
    });
  });

  // Credit loyalty points to registered CRM users
  if (selectedCust !== "Walk-in Customer") {
    const customer = customers.find(c => c.name === selectedCust);
    if (customer) {
      const addedPoints = Math.floor(totalAmt / 10);
      customer.points += addedPoints;
    }
  }

  // Create & push invoice
  const newInvoice = {
    invoice_id: invId,
    customer_name: selectedCust,
    total_amount: totalAmt,
    payment_mode: paymentMode,
    date: punchDate
  };
  invoices.push(newInvoice);

  // Sync state
  syncDatabase();

  // Setup Download Box
  lastPunchedInvoice = {
    id: invId,
    customer: selectedCust,
    items: [...cart],
    total: totalAmt,
    payment: paymentMode,
    date: punchDate
  };

  const dlAlert = document.getElementById('invoice-download-alert');
  document.getElementById('invoice-alert-msg').innerText = `Invoice ${invId} created successfully!`;
  dlAlert.style.display = 'flex';

  // Attach PDF download handler
  document.getElementById('btn-download-pdf').onclick = function () {
    triggerPDFDownload(lastPunchedInvoice);
  };

  // Trigger WhatsApp Simulator update
  updateWhatsAppSimulator(lastPunchedInvoice);

  // Clear Cart
  cart = [];
  renderCartTable();
  updatePOSProductDetails();

  // Highlight button micro-reaction
  const btn = document.getElementById('btn-punch-invoice');
  btn.classList.add('btn-success');
  btn.innerHTML = `<i data-lucide="check"></i> Checkout Successful!`;
  lucide.createIcons();

  setTimeout(() => {
    btn.innerHTML = `<i data-lucide="check-circle-2"></i> Generate & Punch Invoice`;
    lucide.createIcons();
  }, 2500);
}

// --- PDF INVOICE EXPORT COMPONENT (jsPDF) ---
function triggerPDFDownload(invoiceObj) {
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'letter'
  });

  // Theme styling (Dark grey colors, professional look)
  doc.setFont("helvetica", "bold");
  doc.setFontSize(20);
  doc.setTextColor(15, 23, 42); // slate-900
  doc.text("AI LOCAL BUSINESS MANAGER", 20, 25);

  doc.setFontSize(10);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(100, 116, 139); // slate-500
  doc.text("Premium Digital Billing Invoice System", 20, 30);
  doc.line(20, 33, 195, 33);

  // Info details
  doc.setFont("helvetica", "bold");
  doc.setTextColor(51, 65, 85);
  doc.text("Invoice Code:", 20, 42);
  doc.text("Customer Profile:", 20, 48);
  doc.text("Punch Date:", 20, 54);
  doc.text("Payment Mode:", 20, 60);

  doc.setFont("helvetica", "normal");
  doc.text(invoiceObj.id, 60, 42);
  doc.text(invoiceObj.customer, 60, 48);
  doc.text(invoiceObj.date, 60, 54);
  doc.text(invoiceObj.payment, 60, 60);

  // Table Headers
  doc.setFillColor(15, 23, 42);
  doc.rect(20, 70, 175, 8, 'F');
  doc.setTextColor(255, 255, 255);
  doc.setFont("helvetica", "bold");
  doc.text("Product Details", 25, 75);
  doc.text("Qty", 125, 75);
  doc.text("Rate (Rs.)", 145, 75);
  doc.text("Total Sub", 170, 75);

  // Table content
  doc.setTextColor(51, 65, 85);
  doc.setFont("helvetica", "normal");
  let yOffset = 84;

  invoiceObj.items.forEach(item => {
    doc.text(item.name, 25, yOffset);
    doc.text(String(item.qty), 125, yOffset);
    doc.text(Number(item.price).toFixed(2), 145, yOffset);
    doc.text(Number(item.subtotal).toFixed(2), 170, yOffset);
    doc.line(20, yOffset + 2, 195, yOffset + 2);
    yOffset += 10;
  });

  // Grand Total Box
  doc.setFont("helvetica", "bold");
  doc.setFontSize(12);
  doc.text("Total Paid:", 125, yOffset + 8);
  doc.setTextColor(16, 185, 129); // Success Green
  doc.text(`Rs. ${invoiceObj.total.toFixed(2)}`, 170, yOffset + 8);

  // Footer note
  doc.setFont("helvetica", "normal");
  doc.setFontSize(9);
  doc.setTextColor(148, 163, 184); // Slate-400
  doc.text("Thank you for choosing our store. This invoice was verified by AI Retail Automation.", 20, 250);

  doc.save(`${invoiceObj.id}.pdf`);
}

// --- 3. PRODUCTS (INVENTORY) LOGIC ---
function renderInventoryTable() {
  const tbody = document.getElementById('inventory-tbody');
  const searchVal = document.getElementById('inventory-search').value.toLowerCase();
  tbody.innerHTML = '';

  const filtered = products.filter(p => p.name.toLowerCase().includes(searchVal));

  if (filtered.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted);">No products found.</td></tr>`;
    return;
  }

  filtered.forEach(p => {
    let badgeClass = 'badge-in-stock';
    let statusText = 'In Stock';
    if (p.stock_quantity <= 0) {
      badgeClass = 'badge-out-of-stock';
      statusText = 'Out of Stock';
    } else if (p.stock_quantity < 10) {
      badgeClass = 'badge-low-stock';
      statusText = 'Low Stock';
    }

    tbody.innerHTML += `
      <tr>
        <td><strong style="color: var(--accent-primary);">${p.product_id}</strong></td>
        <td>${p.name}</td>
        <td>Rs. ${Number(p.selling_price).toFixed(2)}</td>
        <td>${p.stock_quantity}</td>
        <td><span class="badge ${badgeClass}">${statusText}</span></td>
      </tr>
    `;
  });
}

function saveProduct(event) {
  event.preventDefault();
  const name = document.getElementById('inv-name').value.trim();
  const price = parseFloat(document.getElementById('inv-price').value);
  const stock = parseInt(document.getElementById('inv-stock').value);

  if (!name) return;

  const id = `PROD-${products.length + 101}`;
  products.push({
    product_id: id,
    name: name,
    selling_price: price,
    stock_quantity: stock
  });

  syncDatabase();
  renderInventoryTable();

  // Clear form
  document.getElementById('add-product-form').reset();
  alert(`Product "${name}" added successfully!`);
}

// --- 4. CUSTOMER CRM PAGE LOGIC ---
function renderCRMTable() {
  const tbody = document.getElementById('customers-tbody');
  tbody.innerHTML = '';

  if (customers.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" style="text-align: center; color: var(--text-muted);">No registered CRM users yet.</td></tr>`;
    return;
  }

  customers.forEach(c => {
    tbody.innerHTML += `
      <tr>
        <td><strong style="color: var(--cyan);">${c.customer_id}</strong></td>
        <td>${c.name}</td>
        <td>${c.phone}</td>
        <td>
          <span style="font-weight: 700; color: var(--warning);"><i data-lucide="star" style="width:12px; height:12px; fill:var(--warning); display:inline-block; margin-right:4px;"></i>${c.points} pts</span>
        </td>
      </tr>
    `;
  });
  lucide.createIcons();
}

function saveCustomer(event) {
  event.preventDefault();
  const name = document.getElementById('cust-name').value.trim();
  const phone = document.getElementById('cust-phone').value.trim();

  if (!name || !phone) return;

  const id = `CUST-${customers.length + 101}`;
  customers.push({
    customer_id: id,
    name: name,
    phone: phone,
    points: 10 // welcome points
  });

  syncDatabase();
  renderCRMTable();

  document.getElementById('add-customer-form').reset();
  alert(`Customer "${name}" registered with 10 Welcome points!`);
}

// --- 5. EXPENSE TRACKER PAGE LOGIC ---
function renderExpensesTable() {
  const tbody = document.getElementById('expenses-tbody');
  tbody.innerHTML = '';

  if (expenses.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted);">No expenses recorded.</td></tr>`;
    return;
  }

  // Render list descending (latest first)
  const reversedExpenses = [...expenses].reverse();
  reversedExpenses.forEach(e => {
    tbody.innerHTML += `
      <tr>
        <td><strong style="color: var(--danger);">${e.expense_id}</strong></td>
        <td>${e.title}</td>
        <td><span class="badge" style="background-color: rgba(255,255,255,0.05); color: var(--text-secondary); border: 1px solid var(--card-border);">${e.category}</span></td>
        <td>Rs. ${Number(e.amount).toFixed(2)}</td>
        <td>${e.date}</td>
      </tr>
    `;
  });
}

function saveExpense(event) {
  event.preventDefault();
  const title = document.getElementById('exp-title').value.trim();
  const amount = parseFloat(document.getElementById('exp-amount').value);
  const category = document.getElementById('exp-category').value;

  if (!title || amount <= 0) return;

  const id = `EXP-${expenses.length + 101}`;
  const dateStr = new Date().toISOString().split('T')[0];

  expenses.push({
    expense_id: id,
    title: title,
    amount: amount,
    category: category,
    date: dateStr
  });

  syncDatabase();
  renderExpensesTable();

  document.getElementById('add-expense-form').reset();
  alert(`Expense of Rs. ${amount.toFixed(2)} logged successfully.`);
}

// --- 6. AI INSIGHTS & UTILITIES ---
function renderAISimulator() {
  const totalSales = invoices.reduce((sum, inv) => sum + Number(inv.total_amount), 0);
  const totalExp = expenses.reduce((sum, exp) => sum + Number(exp.amount), 0);

  // Health calculation score
  let score = 50;
  if (totalSales > 0) {
    score = Math.min(100, Math.max(10, Math.round(((totalSales - totalExp) / totalSales) * 100)));
    if (totalSales < totalExp) score = 20; // negative cash flow alert
  }

  // Update SVG Circle Offset (dasharray = 377)
  const offset = 377 - (377 * score) / 100;
  const fillCircle = document.getElementById('health-score-circle');
  fillCircle.style.strokeDashoffset = offset;

  // Set health score text
  document.getElementById('health-score-text').innerText = score;

  // Change health status color and title dynamically
  const statusTitle = document.getElementById('health-status-title');
  const statusSubtext = document.getElementById('health-status-subtext');
  const insightBox = document.getElementById('ai-insight-text');

  if (score >= 80) {
    statusTitle.innerText = "Excellent Shop Health";
    statusTitle.style.color = "var(--success)";
    statusSubtext.innerText = "Your cash flow is robust and profits are healthy today.";
    fillCircle.style.stroke = "var(--success)";
  } else if (score >= 50) {
    statusTitle.innerText = "Fair Business Health";
    statusTitle.style.color = "var(--cyan)";
    statusSubtext.innerText = "Expenses are well adjusted against incoming cash.";
    fillCircle.style.stroke = "var(--cyan)";
  } else {
    statusTitle.innerText = "Critical Cash Deficit";
    statusTitle.style.color = "var(--danger)";
    statusSubtext.innerText = "Warning: Expenses exceed incoming daily revenue.";
    fillCircle.style.stroke = "var(--danger)";
  }

  // Render analytic recommendations dynamically
  const lowStockProds = products.filter(p => p.stock_quantity < 10);
  let restockWarning = "";
  if (lowStockProds.length > 0) {
    restockWarning = ` Also, consider restocking low items: <b>${lowStockProds.slice(0, 2).map(p => p.name).join(', ')}</b>.`;
  }

  if (score > 60) {
    insightBox.innerHTML = `💡 <b>AI Agent Recommendation:</b> Daily cash flow looks positive.${restockWarning} Capitalize on traffic to cross-sell fast moving goods.`;
  } else {
    insightBox.innerHTML = `💡 <b>AI Agent Recommendation:</b> Keep strict limits on operating overheads. Store costs are heavy relative to invoices punched.`;
  }

  // Setup/Reload WhatsApp Preview
  if (lastPunchedInvoice) {
    updateWhatsAppSimulator(lastPunchedInvoice);
  }
}

function updateWhatsAppSimulator(inv) {
  const container = document.getElementById('whatsapp-content');
  const timeBox = document.getElementById('whatsapp-time');

  if (!inv) return;

  const timeStr = new Date(inv.date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  timeBox.innerText = timeStr;

  container.innerHTML = `
    🤖 <b>[Sending via WhatsApp API to customer...]</b><br><br>
    Hello <b>${inv.customer}</b>, thank you for shopping with <b>AI Local Business Manager</b>!<br>
    💳 Your invoice <b>${inv.id}</b> is ready:<br>
    -------------------------<br>
    • Total Amount: <b>Rs. ${inv.total.toFixed(2)}</b><br>
    • Mode: <b>${inv.payment}</b><br>
    -------------------------<br>
    🎟️ Welcome reward point balances are updated. Check your profile!
  `;
}

// --- AI COMMAND INTERPRETER CLI CONSOLE ---
function handleConsoleSubmit(event) {
  if (event.key === 'Enter') {
    executeConsoleCommand();
  }
}

function executeConsoleCommand() {
  const inputEl = document.getElementById('console-cmd-input');
  const logBox = document.getElementById('console-logs');
  const cmd = inputEl.value.trim();

  if (!cmd) return;

  // Append user command line
  logBox.innerHTML += `<div class="console-line input">${cmd}</div>`;
  inputEl.value = '';

  const cleanCmd = cmd.toLowerCase();

  // Syntax parser
  try {
    if (cleanCmd === 'help') {
      logBox.innerHTML += `
        <div class="console-line system">
          Available Commands:<br>
          • <b>add product [name] price [num] stock [num]</b><br>
          • <b>add customer [name] phone [number]</b><br>
          • <b>log expense [reason] category [category] amount [num]</b><br>
          • <b>view [inventory|sales|crm|expenses]</b><br>
          • <b>clear</b>
        </div>
      `;
    }
    else if (cleanCmd === 'clear') {
      logBox.innerHTML = `<div class="console-line system">Console cleared.</div>`;
    }
    // Command: add product [name] price [num] stock [num]
    else if (cleanCmd.startsWith('add product ')) {
      const regex = /add product\s+(.+?)\s+price\s+(\d+(?:\.\d+)?)\s+stock\s+(\d+)/i;
      const match = cmd.match(regex);
      if (match) {
        const name = match[1].trim();
        const price = parseFloat(match[2]);
        const stock = parseInt(match[3]);

        const id = `PROD-${products.length + 101}`;
        products.push({
          product_id: id,
          name: name,
          selling_price: price,
          stock_quantity: stock
        });
        syncDatabase();
        logBox.innerHTML += `<div class="console-line success">Success: Added product "${name}" (ID: ${id})!</div>`;
      } else {
        throw new Error("Invalid command parameters. Try: add product Bread price 30 stock 20");
      }
    }
    // Command: add customer [name] phone [number]
    else if (cleanCmd.startsWith('add customer ')) {
      const regex = /add customer\s+(.+?)\s+phone\s+(\w+)/i;
      const match = cmd.match(regex);
      if (match) {
        const name = match[1].trim();
        const phone = match[2].trim();

        const id = `CUST-${customers.length + 101}`;
        customers.push({
          customer_id: id,
          name: name,
          phone: phone,
          points: 10
        });
        syncDatabase();
        logBox.innerHTML += `<div class="console-line success">Success: Registered customer "${name}" (ID: ${id}) with 10 pts!</div>`;
      } else {
        throw new Error("Invalid command parameters. Try: add customer Amit Patel phone 9876543210");
      }
    }
    // Command: log expense [reason] category [category] amount [num]
    else if (cleanCmd.startsWith('log expense ')) {
      const regex = /log expense\s+(.+?)\s+category\s+(.+?)\s+amount\s+(\d+(?:\.\d+)?)/i;
      const match = cmd.match(regex);
      if (match) {
        const title = match[1].trim();
        const category = match[2].trim();
        const amount = parseFloat(match[3]);

        const id = `EXP-${expenses.length + 101}`;
        expenses.push({
          expense_id: id,
          title: title,
          amount: amount,
          category: category,
          date: new Date().toISOString().split('T')[0]
        });
        syncDatabase();
        logBox.innerHTML += `<div class="console-line success">Success: Logged expense "${title}" of Rs. ${amount.toFixed(2)} under ${category}!</div>`;
      } else {
        throw new Error("Invalid parameters. Try: log expense Rent category Rent amount 8000");
      }
    }
    // Command: view [view_id]
    else if (cleanCmd.startsWith('view ')) {
      const view = cleanCmd.substring(5).trim();
      if (view === 'inventory') {
        switchPage('inventory');
        logBox.innerHTML += `<div class="console-line success">Viewing Products Inventory page.</div>`;
      } else if (view === 'sales' || view === 'billing') {
        switchPage('billing');
        logBox.innerHTML += `<div class="console-line success">Viewing POS Billing Counter page.</div>`;
      } else if (view === 'crm' || view === 'customers') {
        switchPage('crm');
        logBox.innerHTML += `<div class="console-line success">Viewing Customers CRM page.</div>`;
      } else if (view === 'expenses') {
        switchPage('expenses');
        logBox.innerHTML += `<div class="console-line success">Viewing Expense Tracker page.</div>`;
      } else {
        throw new Error("Target page view not found. Try: view inventory / view crm");
      }
    }
    else {
      logBox.innerHTML += `<div class="console-line error">AI Command error: Query command syntax unrecognized. Type 'help' for instructions.</div>`;
    }
  } catch (e) {
    logBox.innerHTML += `<div class="console-line error">AI Command failed: ${e.message}</div>`;
  }

  // Auto-scroll logs
  logBox.scrollTop = logBox.scrollHeight;
}

// --- INIT TRIGGERS ---
window.onload = function () {
  lucide.createIcons();
  switchPage('dashboard');
};
