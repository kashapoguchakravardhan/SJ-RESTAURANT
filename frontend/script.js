// For local development this points to Flask on your computer.
// After deploying the backend, replace this URL with your deployed API URL.
const API_BASE_URL = "http://127.0.0.1:5000/api";

const menuGrid = document.getElementById("menu-grid");
const cartPanel = document.getElementById("cart-panel");
const cartItemsEl = document.getElementById("cart-items");
const cartCountEl = document.getElementById("cart-count");
const cartTotalEl = document.getElementById("cart-total");
const cartMessage = document.getElementById("cart-message");

let menuItems = [];
let cart = [];
let activeCategory = "All";

document.getElementById("year").textContent = new Date().getFullYear();
 

  async function loadMenu() {
  try {
    const response = await fetch(`${API_BASE_URL}/menu`);

    if (!response.ok) {
      throw new Error("Could not load menu");
    }

    const data = await response.json();

    menuItems = data.items;
    renderMenu();

  } catch (error) {
    menuGrid.innerHTML =
      '<p class="loading">Unable to connect to restaurant server.</p>';

    console.error("Menu loading error:", error);
  }
}

function renderMenu() {
  const visibleItems = activeCategory === "All"
    ? menuItems
    : menuItems.filter(item => item.category === activeCategory);

  if (!visibleItems.length) {
    menuGrid.innerHTML = '<p class="loading">No items in this category yet.</p>';
    return;
  }

  menuGrid.innerHTML = visibleItems.map(item => `
    <article class="food-card">
      <img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.name)}" loading="lazy">
      <div class="food-info">
        <div class="food-meta"><h3>${escapeHtml(item.name)}</h3></div>
        <p class="food-category">${escapeHtml(item.category)}</p>
        <p class="food-description">${escapeHtml(item.description)}</p>
        <div class="food-bottom">
          <span class="food-price">${formatPrice(item.price)}</span>
          <button class="add-button" data-add="${item.id}">+ Add to cart</button>
        </div>
      </div>
    </article>`).join("");
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

function formatPrice(value) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(value);
}

document.getElementById("filters").addEventListener("click", event => {
  const button = event.target.closest("[data-category]");
  if (!button) return;
  activeCategory = button.dataset.category;
  document.querySelectorAll(".filter").forEach(el => el.classList.toggle("active", el === button));
  renderMenu();
});

menuGrid.addEventListener("click", event => {
  const button = event.target.closest("[data-add]");
  if (!button) return;
  const id = Number(button.dataset.add);
  const existing = cart.find(item => item.id === id);
  if (existing) existing.quantity += 1;
  else {
    const product = menuItems.find(item => item.id === id);
    if (product) cart.push({ ...product, quantity: 1 });
  }
  renderCart();
  openCart();
});

function renderCart() {
  const count = cart.reduce((sum, item) => sum + item.quantity, 0);
  const total = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
  cartCountEl.textContent = count;
  cartTotalEl.textContent = formatPrice(total);

  if (!cart.length) {
    cartItemsEl.innerHTML = '<p class="empty-cart">Your cart is empty. Add something delicious!</p>';
    return;
  }

  cartItemsEl.innerHTML = cart.map(item => `
    <div class="cart-item">
      <div><h4>${escapeHtml(item.name)}</h4><small>${formatPrice(item.price)} each · ${formatPrice(item.price * item.quantity)}</small></div>
      <div class="quantity-controls">
        <button data-change="${item.id}" data-delta="-1" aria-label="Decrease quantity">−</button>
        <span>${item.quantity}</span>
        <button data-change="${item.id}" data-delta="1" aria-label="Increase quantity">+</button>
      </div>
    </div>`).join("");
}

cartItemsEl.addEventListener("click", event => {
  const button = event.target.closest("[data-change]");
  if (!button) return;
  const item = cart.find(entry => entry.id === Number(button.dataset.change));
  if (!item) return;
  item.quantity += Number(button.dataset.delta);
  if (item.quantity <= 0) cart = cart.filter(entry => entry.id !== item.id);
  renderCart();
});

function openCart() {
  document.body.classList.add("cart-open");
  cartPanel.setAttribute("aria-hidden", "false");
}
function closeCart() {
  document.body.classList.remove("cart-open");
  cartPanel.setAttribute("aria-hidden", "true");
}
document.getElementById("cart-toggle").addEventListener("click", openCart);
document.getElementById("cart-close").addEventListener("click", closeCart);
document.getElementById("cart-backdrop").addEventListener("click", closeCart);


document.getElementById("order-form").addEventListener("submit", async event => {
  event.preventDefault();

  // Store the form reference before using await
  const orderForm = event.currentTarget;

  cartMessage.textContent = "";
  cartMessage.classList.remove("error");

  if (!cart.length) {
    cartMessage.textContent = "Please add at least one item.";
    cartMessage.classList.add("error");
    return;
  }

  const form = new FormData(orderForm);

  const order = {
    customer_name: form.get("customer_name").trim(),
    customer_phone: form.get("customer_phone").trim(),
    customer_address: form.get("customer_address").trim(),
    items: cart.map(item => ({
      menu_item_id: item.id,
      quantity: item.quantity
    }))
  };

  const submitButton = document.getElementById("place-order");
  submitButton.disabled = true;
  submitButton.textContent = "Placing order...";

  try {
    const response = await fetch(`${API_BASE_URL}/orders`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(order)
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || "Order could not be placed.");
    }

    cartMessage.textContent =
      `Order #${result.order_id} placed successfully! Total: ${formatPrice(result.total)}`;

    cart = [];
    renderCart();

    // Corrected form reset
    orderForm.reset();

  } catch (error) {
    cartMessage.textContent = error.message || "Server connection failed.";
    cartMessage.classList.add("error");

  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Place order <span>→</span>';
  }
});
//intialize the restaurant website
renderCart();
loadMenu();
