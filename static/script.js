// Run when the DOM is fully loaded
document.addEventListener("DOMContentLoaded", function () {
    if (document.getElementById("menuTableBody")) {
        loadMenu();
    }

    if (document.getElementById("order-history-container")) {
        loadOrderHistory();
    }

    updateCartDisplay();
});

// Convert prices from USD to INR
function convertPricesToINR() {
    document.querySelectorAll(".price").forEach(priceElement => {
        let priceText = priceElement.innerText.replace("$", "").trim();
        let price = parseFloat(priceText);

        if (!isNaN(price)) {
            let exchangeRate = 83; // 1 USD to INR
            let convertedPrice = (price * exchangeRate).toFixed(2);
           priceElement.innerText = "₹" +
           convertedPrice;
        }
    });
}

// Signup
const signupForm = document.getElementById("signup-form");
signupForm?.addEventListener("submit", function (e) {
    e.preventDefault();
    const email = document.getElementById("signup-email")?.value;
    const password = document.getElementById("signup-password")?.value;

    if (!email || !password) {
        alert("Email and password are required.");
        return;
    }

    fetch("/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message || data.error);
        if (data.message) window.location.href = "/login";
    })
    .catch(error => console.error("Error:", error));
});

// Login
const loginForm = document.getElementById("login-form");
loginForm?.addEventListener("submit", function (e) {
    e.preventDefault();
    const email = document.getElementById("login-email")?.value;
    const password = document.getElementById("login-password")?.value;

    if (!email || !password) {
        alert("Email and password are required.");
        return;
    }

    fetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message || data.error);
        if (data.message) window.location.href = "/home";
    })
    .catch(error => console.error("Error:", error));
});

// Load Menu
function loadMenu() {
    fetch("/menu")
    .then(response => response.json())
    .then(data => {
        const menuTable = document.getElementById("menuTableBody");
        menuTable.innerHTML = "";

        if (!data.menu || data.menu.length === 0) {
            menuTable.innerHTML = "<tr><td colspan='5'>No menu items available</td></tr>";
            return;
        }

        data.menu.forEach(item => {
            let price = parseFloat(item.price) || 0; // Ensure price is a valid number
            menuTable.innerHTML += `
                <tr>
                    <td>${item.id}</td>
                    <td>${item.name}</td>
                    <td>${item.category}</td>
                    <td class="price">₹ ${convertedPrice}</td>
                    <td><button class="add-to-cart" data-id="${item.id}" data-name="${item.name}" data-price="${convertedPrice}">Add to Cart</button></td>
                </tr>`;
        });

        document.querySelectorAll(".add-to-cart").forEach(button => {
            button.addEventListener("click", function () {
                addToCart(this.dataset.id, this.dataset.name, parseFloat(this.dataset.price));
            });
        });
    })
    .catch(error => console.error("Error fetching menu:", error));
}

// Add to Cart
function addToCart(id, name, price) {
    let cart = JSON.parse(localStorage.getItem("cart")) || [];
    const existingItemIndex = cart.findIndex(item => item.id === id);

    if (existingItemIndex >= 0) {
        cart[existingItemIndex].quantity += 1;
    } else {
        cart.push({ id, name, price, quantity: 1 });
    }

    localStorage.setItem("cart", JSON.stringify(cart));
    alert("${name} added to cart!");
    updateCartDisplay();
}

// Remove from Cart
function removeFromCart(index) {
    let cart = JSON.parse(localStorage.getItem("cart")) || [];
    cart.splice(index, 1);
    localStorage.setItem("cart", JSON.stringify(cart));
    alert("Item removed from cart!");
    updateCartDisplay();
}

// Update Cart Display
function updateCartDisplay() {
    const cartContainer = document.getElementById("cart-items");
    const totalPriceEl = document.getElementById("total-price");
    const emptyCartMessage = document.getElementById("empty-cart-message");
    const checkoutBtn = document.getElementById("checkout-btn");

    let cart = JSON.parse(localStorage.getItem("cart")) || [];
    cartContainer.innerHTML = "";
    let totalPrice = 0;

    if (cart.length === 0) {
        emptyCartMessage.style.display = "block";
        checkoutBtn.style.display = "none";
        return;
    }

    emptyCartMessage.style.display = "none";
    checkoutBtn.style.display = "block";

    cart.forEach((item, index) => {
        let price = parseFloat(item.price) || 0; // Ensure valid number
        totalPrice += price * item.quantity;

        cartContainer.innerHTML += `
            <tr>
                <td>${item.name}</td>
                <td>₹ ${price.toFixed(2)}</td>
                <td>${item.quantity}</td>
                <td><button onclick="removeFromCart(${index})">Remove</button></td>
            </tr>`;
    });

    if (totalPriceEl) {
        totalPriceEl.textContent = "₹ ${totalPrice.toFixed(2)}";
    }
}

// Checkout
const checkoutForm = document.getElementById("checkout-form");
checkoutForm?.addEventListener("submit", function (e) {
    e.preventDefault();
    let cartItems = JSON.parse(localStorage.getItem("cart")) || [];
    if (cartItems.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    fetch("/place_order", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ items: cartItems }),
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message || data.error);
        if (data.message) {
            localStorage.removeItem("cart");
            window.location.href = "/order_history";
        }
    })
    .catch(error => console.error("Error placing order:", error));
});