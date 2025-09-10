const API_BASE = "http://127.0.0.1:5000";

const state = {
  menu: [],
  cartItems: new Map(), // itemId -> { item, quantity }
};

// ============================
// Helper: Money Format
// ============================
function money(n) {
  return `₹${(Math.round(n * 100) / 100).toFixed(2)}`;
}

// ============================
// Toast Notifications
// ============================
function showToast(message, type = "success") {
  const toastContainer = document.querySelector(".toast-container");
  if (!toastContainer) return;

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;

  toastContainer.appendChild(toast);

  // Trigger animation
  setTimeout(() => toast.classList.add("show"), 100);

  // Auto remove after 3 seconds
  setTimeout(() => {
    toast.classList.remove("show");
    setTimeout(() => toast.remove(), 400); // match CSS transition
  }, 3000);
}


// ============================
// Fetch Menu
// ============================
async function fetchMenu() {
  try {
    const res = await fetch(`${API_BASE}/api/menu`);
    if (!res.ok) throw new Error("Failed to fetch menu");
    state.menu = await res.json();
    renderMenu();
  } catch (err) {
    console.error(err);
    document.getElementById("menu-list").innerHTML =
      "<p>❌ Failed to load menu. Is the server running?</p>";
  }
}

// ============================
// Cart Operations
// ============================
function addToCart(item) {
  const existing = state.cartItems.get(item.id) || { item, quantity: 0 };

  // Prevent exceeding stock
  if (existing.quantity >= item.stock) {
    showToast(`⚠️ Only ${item.stock} left in stock!`, "error");
    return;
  }

  existing.quantity += 1;
  state.cartItems.set(item.id, existing);
  renderCart();
  renderMenu(); // Update buttons dynamically
}

function updateQuantity(itemId, qty) {
  const entry = state.cartItems.get(itemId);
  if (!entry) return;

  if (qty <= 0) state.cartItems.delete(itemId);
  else if (qty > entry.item.stock) {
    showToast(`⚠️ Max stock available: ${entry.item.stock}`, "error");
    entry.quantity = entry.item.stock;
  } else {
    entry.quantity = qty;
  }

  renderCart();
  renderMenu();
}

function cartTotal() {
  let total = 0;
  for (const { item, quantity } of state.cartItems.values())
    total += item.price * quantity;
  return total;
}

// ============================
// Render Menu
// ============================
function renderMenu() {
  const root = document.getElementById("menu-list");
  root.innerHTML = "";

  state.menu.forEach((item) => {
    const inCartQty = state.cartItems.get(item.id)?.quantity || 0;

    const card = document.createElement("div");
    card.className = "card";

    const imgUrl = item.imageUrl
      ? `${API_BASE}/${item.imageUrl}`
      : "https://via.placeholder.com/600x400?text=No+Image";

    card.innerHTML = `
      <img src="${imgUrl}" alt="${item.name}" loading="lazy" />
      <h3>${item.name}</h3>
      <div class="row">
        <span>${money(item.price)}</span>
        <small>Stock: <strong>${item.stock - inCartQty}</strong></small>
      </div>
      <button ${item.stock - inCartQty <= 0 ? "disabled" : ""}>
        ${item.stock - inCartQty <= 0 ? "Out of Stock" : "Add to Cart"}
      </button>
    `;

    card.querySelector("button").addEventListener("click", () => addToCart(item));

    root.appendChild(card);
  });
}

// ============================
// Render Cart
// ============================
function renderCart() {
  const root = document.getElementById("cart-list");
  root.innerHTML = "";

  if (state.cartItems.size === 0) {
    root.innerHTML = "<p class='empty'>🛒 Your cart is empty.</p>";
  } else {
    const table = document.createElement("table");
    table.className = "cart-table";
    table.innerHTML = `
      <thead>
        <tr>
          <th>Item</th>
          <th>Price</th>
          <th>Qty</th>
          <th>Subtotal</th>
          <th></th>
        </tr>
      </thead>
      <tbody></tbody>
    `;

    const tbody = table.querySelector("tbody");

    for (const [itemId, { item, quantity }] of state.cartItems.entries()) {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td>${item.name}</td>
        <td>${money(item.price)}</td>
        <td><input type="number" min="0" max="${item.stock}" value="${quantity}" /></td>
        <td>${money(item.price * quantity)}</td>
        <td><button class="danger">✖</button></td>
      `;

      row.querySelector("input").addEventListener("input", (e) =>
        updateQuantity(itemId, parseInt(e.target.value || "0", 10))
      );

      row.querySelector("button").addEventListener("click", () => {
        state.cartItems.delete(itemId);
        renderCart();
        renderMenu();
      });

      tbody.appendChild(row);
    }

    root.appendChild(table);
  }

  document.getElementById("cart-total").textContent = money(cartTotal());
}

// ============================
// Place Order
// ============================
async function placeOrder() {
  const name = document.getElementById("customer-name").value.trim();

  if (!name) {
    showToast("⚠️ Please enter your name!", "error");
    return;
  }
  if (state.cartItems.size === 0) {
    showToast("🛒 Your cart is empty!", "error");
    return;
  }

  const items = Array.from(state.cartItems.values()).map(
    ({ item, quantity }) => ({ itemId: item.id, quantity })
  );

  try {
    const res = await fetch(`${API_BASE}/api/orders`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ customerName: name, items }),
    });

    if (!res.ok) throw new Error("Order failed");

    const data = await res.json();

    showToast(`✅ Order placed successfully! ID: ${data.orderId}`, "success");

    // Clear cart + reset name field
    state.cartItems.clear();
    renderCart();
    document.getElementById("customer-name").value = "";

    // Refresh menu stock counts
    await fetchMenu();
  } catch (err) {
    console.error(err);
    showToast("❌ Failed to place order. Try again.", "error");
  }
}

// ============================
// Admin Link
// ============================
document.getElementById("admin-link").addEventListener("click", (e) => {
  e.preventDefault();
  const token = localStorage.getItem("adminToken");
  if (token) window.location.href = "./admin.html";
  else window.location.href = "./admin-login.html";
});

// ============================
// Init
// ============================
document.getElementById("place-order").addEventListener("click", placeOrder);
fetchMenu();
