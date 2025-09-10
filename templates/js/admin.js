const API_BASE = "http://127.0.0.1:5000";

// ------------------ TOKEN & LOGOUT ------------------
const adminToken = localStorage.getItem("adminToken");
if (!adminToken) {
  window.location.href = "admin-login.html";
}

document.getElementById("logout-link").addEventListener("click", () => {
  localStorage.removeItem("adminToken");
  window.location.href = "admin-login.html";
});

// ------------------ FETCH ITEMS ------------------
async function fetchItems() {
  try {
    const res = await fetch(`${API_BASE}/api/admin/items`, {
      headers: { "x-admin-token": adminToken },
    });
    const items = await res.json();
    renderItems(items);
  } catch (err) {
    console.error("Failed to fetch items:", err);
  }
}

function renderItems(items) {
  const tbody = document.querySelector("#items-table tbody");
  tbody.innerHTML = "";

  // Reverse so newest items appear first
  items.slice().reverse().forEach((item) => {
    const imgUrl = item.imageUrl
      ? `${API_BASE}${item.imageUrl.startsWith("/") ? "" : "/"}${item.imageUrl}`
      : "https://via.placeholder.com/50?text=No+Image";

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${item.id}</td>
      <td>
        <img src="${imgUrl}" alt="${item.name}" 
             style="width:50px; height:50px; object-fit:cover; border-radius:6px;">
      </td>
      <td>${item.name}</td>
      <td>₹${parseFloat(item.price).toFixed(2)}</td>
      <td>${item.stock}</td>
      <td>
        <button class="edit" data-id="${item.id}">Edit</button>
        <button class="delete" data-id="${item.id}">Delete</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}


// ------------------ ADD ITEM ------------------
document.getElementById("item-form").addEventListener("submit", async (e) => {
  e.preventDefault();

  const name = document.getElementById("item-name").value.trim();
  const price = document.getElementById("item-price").value.trim();
  const stock = document.getElementById("item-stock").value.trim();
  const imageFile = document.getElementById("item-image").files[0];

  const formData = new FormData();
  formData.append("name", name);
  formData.append("price", price);
  formData.append("stock", stock);
  if (imageFile) formData.append("image", imageFile);

  try {
    const res = await fetch(`${API_BASE}/api/admin/items`, {
      method: "POST",
      headers: { "x-admin-token": adminToken },
      body: formData,
    });

    const data = await res.json();
    if (data.ok) {
      alert("Item added successfully!");
      document.getElementById("item-form").reset();
      fetchItems();
    } else {
      alert(data.error || "Failed to add item");
    }
  } catch (err) {
    console.error(err);
  }
});

// ------------------ EDIT / DELETE ITEM ------------------
document.querySelector("#items-table tbody").addEventListener("click", async (e) => {
  const id = e.target.dataset.id;
  if (e.target.classList.contains("delete")) {
    if (confirm("Are you sure you want to delete this item?")) {
      try {
        const res = await fetch(`${API_BASE}/api/admin/items/${id}`, {
          method: "DELETE",
          headers: { "x-admin-token": adminToken },
        });
        const data = await res.json();
        if (data.ok) fetchItems();
        else alert(data.error || "Failed to delete item");
      } catch (err) {
        console.error(err);
      }
    }
  } else if (e.target.classList.contains("edit")) {
    const newName = prompt("Enter new name:");
    const newPrice = prompt("Enter new price:");
    const newStock = prompt("Enter new stock:");
    if (!newName || !newPrice || !newStock) return;

    const formData = new FormData();
    formData.append("name", newName);
    formData.append("price", newPrice);
    formData.append("stock", newStock);

    try {
      const res = await fetch(`${API_BASE}/api/admin/items/${id}`, {
        method: "PUT",
        headers: { "x-admin-token": adminToken },
        body: formData,
      });
      const data = await res.json();
      if (data.ok) fetchItems();
      else alert(data.error || "Failed to update item");
    } catch (err) {
      console.error(err);
    }
  }
});

// ------------------ FETCH ORDERS ------------------
async function fetchOrders() {
  try {
    const res = await fetch(`${API_BASE}/api/admin/orders`, {
      headers: { "x-admin-token": adminToken },
    });
    const orders = await res.json();
    renderOrders(orders);
  } catch (err) {
    console.error("Failed to fetch orders:", err);
  }
}

function renderOrders(orders) {
  const tbody = document.querySelector("#orders-table tbody");
  tbody.innerHTML = "";

  orders.forEach((order) => {
    const tr = document.createElement("tr");

    const itemsList = order.items
      .map((i) => `${i.name} x${i.quantity}`)
      .join(", ");

    tr.innerHTML = `
      <td>${order.id}</td>
      <td>${order.customerName}</td>
      <td>₹${parseFloat(order.total).toFixed(2)}</td>
      <td><span class="badge ${order.status}">${order.status}</span></td>
      <td>${new Date(order.createdAt).toLocaleString()}</td>
      <td>${itemsList}</td>
      <td>
        <button class="status-btn" data-id="${order.id}" data-status="pending">Pending</button>
        <button class="status-btn" data-id="${order.id}" data-status="completed">Completed</button>
        <button class="status-btn" data-id="${order.id}" data-status="canceled">Canceled</button>
      </td>
    `;

    tbody.appendChild(tr);
  });
}

// ------------------ UPDATE ORDER STATUS ------------------
document.querySelector("#orders-table tbody").addEventListener("click", async (e) => {
  if (!e.target.classList.contains("status-btn")) return;

  const id = e.target.dataset.id;
  const status = e.target.dataset.status;

  try {
    const res = await fetch(`${API_BASE}/api/admin/orders/${id}/status`, {
      method: "PUT",
      headers: {
        "x-admin-token": adminToken,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ status }),
    });
    const data = await res.json();
    if (data.ok) fetchOrders();
    else alert(data.error || "Failed to update status");
  } catch (err) {
    console.error(err);
  }
});

// ------------------ INITIAL LOAD ------------------
fetchItems();
fetchOrders();
