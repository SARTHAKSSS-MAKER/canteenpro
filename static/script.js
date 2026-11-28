const CART_KEY = "canteenpro_cart_v2";

function getCart() {
  try {
    return JSON.parse(localStorage.getItem(CART_KEY)) || [];
  } catch {
    return [];
  }
}

function saveCart(cart) {
  localStorage.setItem(CART_KEY, JSON.stringify(cart));
  syncCartUI();
}

function showToast(message, type = "success") {
  const container = document.getElementById("toastContainer");
  if (!container) return;
  const el = document.createElement("div");
  el.className = `toast ${type === "error" ? "error" : ""}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    setTimeout(() => el.remove(), 250);
  }, 2800);
}

function addToCart(id, name, price) {
  const cart = getCart();
  const numId = Number(id);
  const existing = cart.find((item) => item.id === numId);
  if (existing) {
    existing.quantity += 1;
  } else {
    cart.push({ id: numId, name, price: Number(price), quantity: 1 });
  }
  saveCart(cart);
  showToast(`Added ${name} to your tray`);
}

function changeItemQty(id, delta) {
  const cart = getCart();
  const numId = Number(id);
  const idx = cart.findIndex((item) => item.id === numId);
  if (idx === -1) return;
  cart[idx].quantity += delta;
  if (cart[idx].quantity <= 0) {
    cart.splice(idx, 1);
  }
  saveCart(cart);
}

function removeFromCart(id) {
  const cart = getCart().filter((item) => item.id !== Number(id));
  saveCart(cart);
  showToast("Item removed from tray");
}

function clearCart() {
  saveCart([]);
}

function syncCartUI() {
  const cart = getCart();
  const totalQty = cart.reduce((sum, i) => sum + i.quantity, 0);
  const totalAmount = cart.reduce((sum, i) => sum + i.price * i.quantity, 0);

  const badge = document.getElementById("navCartCount");
  if (badge) badge.textContent = totalQty;

  // Update Slide-Over Drawer
  const drawerBody = document.getElementById("drawerCartItems");
  const drawerTotal = document.getElementById("drawerTotalPrice");
  if (drawerBody && drawerTotal) {
    drawerTotal.textContent = `₹${totalAmount.toFixed(2)}`;
    if (cart.length === 0) {
      drawerBody.innerHTML = `<p style="color:var(--muted);text-align:center;margin-top:40px;">Your tray is empty. Explore the menu to add fresh food!</p>`;
    } else {
      drawerBody.innerHTML = cart
        .map(
          (item) => `
          <div class="drawer-item">
            <div>
              <div style="font-weight:600;font-size:0.94rem;">${item.name}</div>
              <div style="color:var(--accent-2);font-size:0.84rem;">₹${(item.price * item.quantity).toFixed(0)}</div>
            </div>
            <div class="qty-stepper">
              <button class="qty-btn" onclick="changeItemQty(${item.id}, -1)">-</button>
              <span style="min-width:18px;text-align:center;font-size:0.88rem;">${item.quantity}</span>
              <button class="qty-btn" onclick="changeItemQty(${item.id}, 1)">+</button>
            </div>
          </div>`
        )
        .join("");
    }
  }

  // Update Full Cart Page if present
  const cartPageList = document.getElementById("cartPageList");
  const cartPageTotal = document.getElementById("cartPageTotal");
  const cartPageSubtotal = document.getElementById("cartPageSubtotal");
  if (cartPageList && cartPageTotal) {
    if (cart.length === 0) {
      cartPageList.innerHTML = `<div class="glass-panel" style="text-align:center;"><h3>Your tray is empty</h3><p style="color:var(--muted);margin:10px 0 20px;">Add dishes from our 3D menu to get started.</p><a href="/menu" class="btn btn-primary">Browse Menu</a></div>`;
    } else {
      cartPageList.innerHTML = cart
        .map(
          (item) => `
          <div class="drawer-item" style="padding:16px;">
            <div>
              <h4 style="font-size:1.05rem;">${item.name}</h4>
              <span style="color:var(--muted);font-size:0.86rem;">₹${item.price.toFixed(0)} each</span>
            </div>
            <div style="display:flex;align-items:center;gap:14px;">
              <div class="qty-stepper">
                <button class="qty-btn" onclick="changeItemQty(${item.id}, -1)">-</button>
                <span style="min-width:22px;text-align:center;">${item.quantity}</span>
                <button class="qty-btn" onclick="changeItemQty(${item.id}, 1)">+</button>
              </div>
              <strong style="min-width:68px;text-align:right;color:var(--accent-2);">₹${(item.price * item.quantity).toFixed(0)}</strong>
              <button class="btn btn-danger btn-sm" onclick="removeFromCart(${item.id})">&times;</button>
            </div>
          </div>`
        )
        .join("");
    }
    cartPageTotal.textContent = `₹${totalAmount.toFixed(2)}`;
    if (cartPageSubtotal) cartPageSubtotal.textContent = `₹${totalAmount.toFixed(2)}`;
  }

  // Update Checkout Summary if present
  const checkoutList = document.getElementById("checkoutSummaryList");
  const checkoutTotal = document.getElementById("checkoutTotalAmount");
  if (checkoutList && checkoutTotal) {
    if (cart.length === 0) {
      checkoutList.innerHTML = `<p style="color:var(--muted);">No items in tray. <a href="/menu" style="color:var(--accent-2);">Go to menu</a></p>`;
    } else {
      checkoutList.innerHTML = cart
        .map(
          (item) => `
          <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border);font-size:0.94rem;">
            <span>${item.name} <strong style="color:var(--muted);">× ${item.quantity}</strong></span>
            <span>₹${(item.price * item.quantity).toFixed(0)}</span>
          </div>`
        )
        .join("");
    }
    checkoutTotal.textContent = `₹${totalAmount.toFixed(2)}`;
  }
}

// 3D Perspective Tilt Engine for Dish Cards
function init3DTiltCards() {
  document.querySelectorAll("[data-tilt-3d]").forEach((card) => {
    const glare = card.querySelector(".card-glare");
    card.addEventListener("mousemove", (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const rotateY = ((x / rect.width) - 0.5) * 14;
      const rotateX = ((0.5 - (y / rect.height))) * 14;
      card.style.transform = `rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-4px)`;
      if (glare) {
        glare.style.opacity = "1";
        glare.style.background = `radial-gradient(circle at ${x}px ${y}px, rgba(255,255,255,0.16), transparent 60%)`;
      }
    });
    card.addEventListener("mouseleave", () => {
      card.style.transform = "rotateX(0deg) rotateY(0deg) translateY(0)";
      if (glare) glare.style.opacity = "0";
    });
  });
}

// Menu Live Search & Category Filter
function initMenuFilters() {
  const searchInput = document.getElementById("menuSearchInput");
  const pills = document.querySelectorAll(".filter-pills .pill-btn");
  const cards = document.querySelectorAll("#menuGrid .dish-card");
  if (!searchInput || cards.length === 0) return;

  let activeCat = "All";

  function applyFilters() {
    const q = searchInput.value.trim().toLowerCase();
    cards.forEach((card) => {
      const name = card.dataset.name.toLowerCase();
      const cat = card.dataset.category;
      const matchesCat = activeCat === "All" || cat === activeCat;
      const matchesQuery = name.includes(q);
      card.style.display = matchesCat && matchesQuery ? "flex" : "none";
    });
  }

  searchInput.addEventListener("input", applyFilters);
  pills.forEach((btn) => {
    btn.addEventListener("click", () => {
      pills.forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      activeCat = btn.dataset.filter;
      applyFilters();
    });
  });
}

// Global Event Setup
document.addEventListener("DOMContentLoaded", () => {
  syncCartUI();
  init3DTiltCards();
  initMenuFilters();

  // Slide-over Cart Drawer controls
  const drawer = document.getElementById("cartDrawer");
  const backdrop = document.getElementById("cartBackdrop");
  const openBtn = document.getElementById("openCartDrawer");
  const closeBtn = document.getElementById("closeCartDrawer");

  const toggleDrawer = (open) => {
    drawer?.classList.toggle("open", open);
    backdrop?.classList.toggle("open", open);
  };
  openBtn?.addEventListener("click", () => toggleDrawer(true));
  closeBtn?.addEventListener("click", () => toggleDrawer(false));
  backdrop?.addEventListener("click", () => toggleDrawer(false));

  // Add-to-cart buttons
  document.querySelectorAll(".js-add-cart").forEach((btn) => {
    btn.addEventListener("click", () => {
      addToCart(btn.dataset.id, btn.dataset.name, btn.dataset.price);
    });
  });
});

// Helper for Demo Login Buttons
async function demoLogin(role) {
  const res = await fetch(`/demo_login/${role}`, { method: "POST" });
  const data = await res.json();
  if (res.ok) {
    showToast(data.message);
    setTimeout(() => (window.location.href = data.redirect), 500);
  } else {
    showToast(data.error || "Demo login failed", "error");
  }
}