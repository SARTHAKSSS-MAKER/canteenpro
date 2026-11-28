import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_cors import CORS
from sqlalchemy import func
from models import db, User, MenuItem, Order, OrderItem, SupportTicket

app = Flask(__name__)
CORS(app)

# Security & Database Configuration (Works locally with SQLite & on Render with PostgreSQL)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "canteenpro-dev-secret-change-in-prod")
database_url = os.environ.get("DATABASE_URL", "sqlite:///canteenpro.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated


# Initial Menu Data (Exact 35 items from Workbench SS.sql + mapped local images)
SEED_MENU = [
    ("Chicken Biryani", "Food", 300, "Aromatic basmati rice slow-cooked with spiced tender chicken.", "biryani.jpg", True),
    ("Kadai Chicken", "Food", 180, "Wok-tossed chicken in rich tomato, capsicum, and crushed spice gravy.", None, False),
    ("Mutton Korma", "Food", 200, "Slow-braised mutton simmered in royal saffron and yogurt curry.", None, False),
    ("Dahi Kabab", "Food", 140, "Crispy golden patties filled with hung curd and mild herbs.", None, False),
    ("Italian Chaap", "Food", 160, "Creamy herb-infused soya chaap tossed in cheesy garlic glaze.", None, False),
    ("Veg Noodles", "Food", 60, "Smoky street-style wok-fried noodles with crunchy vegetables.", "veg noodles.jpg", True),
    ("Masala Chaap", "Food", 40, "Char-grilled soya chaap coated in bold Indian tandoori spices.", None, False),
    ("Egg Curry", "Food", 70, "Boiled eggs simmered in homestyle onion-tomato masala.", None, False),
    ("Spring Roll", "Food", 20, "Crispy fried rolls stuffed with spiced julienned veggies.", None, False),
    ("Singapoori Noodle", "Food", 120, "Fiery curry-spiced noodles tossed with bell peppers and scallions.", None, False),
    ("Honey Chicken", "Food", 180, "Crispy chicken glazed in sticky sweet chili honey sauce.", None, False),
    ("Shawarma", "Food", 50, "Juicy roasted chicken wrapped in soft pita with garlic toum.", "shawarma.jpg", True),
    ("Dry Lollipop", "Food", 160, "Crunchy drumettes tossed in tangy Schezwan pepper rub.", "dry lollipop.jpg", True),
    ("Gravy Lollipop", "Food", 180, "Crispy chicken lollipops coated in glossy spicy Manchurian sauce.", None, False),
    ("Tandoori Kabab", "Food", 150, "Smoky clay-oven skewers marinated in spiced yogurt.", None, False),
    ("Afghani Kabab", "Food", 190, "Rich cashew-cream marinated skewers roasted to perfection.", None, False),
    ("Crab Curry", "Food", 280, "Coastal spiced crab simmered in rich coconut-masala gravy.", None, False),
    ("Coca-Cola", "Beverage", 20, "Chilled classic fizzy cola served ice-cold.", None, False),
    ("Fanta", "Beverage", 20, "Refreshing bubbly orange soda.", None, False),
    ("Black Tea", "Beverage", 10, "Freshly brewed bold Assam black tea.", "black tea.jpg", True),
    ("Sprite", "Beverage", 20, "Crisp lemon-lime sparkling refresher.", None, False),
    ("Milk Tea", "Beverage", 10, "Classic campus cutting chai brewed with ginger and cardamom.", None, False),
    ("Lemon Tea", "Beverage", 15, "Zesty hot tea infused with fresh lemon juice.", None, False),
    ("Milk", "Beverage", 10, "Warm fresh milk served plain or lightly sweetened.", None, False),
    ("Mineral Water", "Beverage", 20, "Chilled 1L packaged drinking water.", None, False),
    ("Coffee Cappuccino", "Beverage", 100, "Rich espresso topped with velvety steamed milk foam.", "coffee cappuccino.jpg", True),
    ("Coffee Espresso", "Beverage", 100, "Strong single-origin double shot espresso.", None, False),
    ("Coffee Latte", "Beverage", 150, "Smooth espresso blended with creamy micro-foamed milk.", None, False),
    ("Coffee Caramel", "Beverage", 70, "Sweet roasted caramel swirl blended with hot coffee.", None, False),
    ("Thums Up", "Beverage", 20, "Bold, extra-fizzy Indian cola.", None, False),
    ("Maaza", "Beverage", 20, "Thick, juicy Alphonso mango drink.", "maaza.jpg", True),
    ("Sting", "Beverage", 15, "High-voltage berry energy refresher.", None, False),
    ("Red Bull", "Beverage", 125, "Chilled 250ml classic energy drink for late-night study sprints.", "red bull.jpg", True),
    ("Monster Energy", "Beverage", 90, "Cold high-caffeine energy boost.", None, False),
    ("Amul Cool", "Beverage", 30, "Chilled flavored milk shake with kesar-elaichi.", None, False),
]


def init_db():
    db.create_all()

    # Seed menu if empty
    if MenuItem.query.count() == 0:
        for name, category, price, desc, img, featured in SEED_MENU:
            db.session.add(
                MenuItem(
                    name=name,
                    category=category,
                    price=price,
                    description=desc,
                    image_file=img,
                    is_available=True,
                    is_featured=featured,
                )
            )

    # Seed demo admin & student accounts for instant testing/recruiter demos
    if not User.query.filter_by(email="admin@canteenpro.com").first():
        db.session.add(
            User(
                name="Canteen Admin",
                email="admin@canteenpro.com",
                password=bcrypt.generate_password_hash("admin123").decode("utf-8"),
                role="admin",
            )
        )
    if not User.query.filter_by(email="student@canteenpro.com").first():
        db.session.add(
            User(
                name="Sarthak Student",
                email="student@canteenpro.com",
                password=bcrypt.generate_password_hash("student123").decode("utf-8"),
                role="student",
            )
        )

    db.session.commit()


with app.app_context():
    init_db()


# ----------------- PUBLIC & AUTH ROUTES -----------------

@app.route("/")
@app.route("/home")
def home():
    featured_items = MenuItem.query.filter_by(is_featured=True, is_available=True).limit(6).all()
    total_dishes = MenuItem.query.filter_by(is_available=True).count()
    total_orders = Order.query.count()
    return render_template(
        "index.html",
        featured_items=featured_items,
        total_dishes=total_dishes,
        total_orders=total_orders,
    )


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        name = (data.get("name") or "Student").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or len(password) < 6:
            return jsonify({"error": "Valid email and password (min 6 chars) are required."}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({"error": "Account already exists with this email. Please log in."}), 400

        user = User(
            name=name,
            email=email,
            password=bcrypt.generate_password_hash(password).decode("utf-8"),
            role="student",
        )
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return jsonify({"message": "Account created! Welcome to CanteenPro.", "redirect": url_for("menu")}), 201

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            target = url_for("admin_dashboard") if user.role == "admin" else url_for("menu")
            if request.is_json:
                return jsonify({"message": f"Welcome back, {user.name}!", "redirect": target}), 200
            return redirect(target)

        if request.is_json:
            return jsonify({"error": "Invalid email or password."}), 401
        return render_template("login.html", error="Invalid email or password.")

    return render_template("login.html")


@app.route("/demo_login/<role>", methods=["POST"])
def demo_login(role):
    email = "admin@canteenpro.com" if role == "admin" else "student@canteenpro.com"
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Demo account not configured"}), 404
    login_user(user)
    target = url_for("admin_dashboard") if role == "admin" else url_for("menu")
    return jsonify({"message": f"Signed in as Demo {role.title()}", "redirect": target}), 200


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))


# ----------------- MENU & ORDER ROUTES -----------------

@app.route("/menu")
def menu():
    items = MenuItem.query.filter_by(is_available=True).order_by(MenuItem.category.desc(), MenuItem.id.asc()).all()
    return render_template("menu.html", menu_items=items)


@app.route("/api/menu")
def api_menu():
    items = MenuItem.query.filter_by(is_available=True).all()
    return jsonify({"menu": [i.to_dict() for i in items]})


@app.route("/cart")
def cart():
    return render_template("cart.html")


@app.route("/checkout")
@login_required
def checkout():
    return render_template("checkout.html")


@app.route("/place_order", methods=["POST"])
@app.route("/api/place_order", methods=["POST"])
@login_required
def place_order():
    data = request.get_json(silent=True)
    if not data or not isinstance(data.get("items"), list) or len(data["items"]) == 0:
        return jsonify({"error": "Your cart is empty."}), 400

    payment_method = (data.get("payment_method") or "UPI / Counter Pay").strip()[:40]
    pickup_note = (data.get("pickup_note") or "").strip()[:255]

    # Server-side price verification (prevents price tampering from browser DevTools)
    order_items_to_create = []
    total_amount = 0.0

    for entry in data["items"]:
        try:
            item_id = int(entry.get("id"))
            qty = int(entry.get("quantity", 1))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid cart item format."}), 400

        if qty < 1 or qty > 50:
            return jsonify({"error": "Quantity must be between 1 and 50."}), 400

        menu_item = db.session.get(MenuItem, item_id)
        if not menu_item or not menu_item.is_available:
            return jsonify({"error": f"Item #{item_id} is currently unavailable."}), 400

        total_amount += menu_item.price * qty
        order_items_to_create.append(
            OrderItem(
                menu_item_id=menu_item.id,
                item_name=menu_item.name,
                unit_price=menu_item.price,
                quantity=qty,
            )
        )

    order = Order(
        user_id=current_user.id,
        total_amount=round(total_amount, 2),
        status="Pending",
        payment_method=payment_method,
        pickup_note=pickup_note,
    )
    order.items = order_items_to_create

    db.session.add(order)
    db.session.commit()

    return jsonify({
        "message": f"Order #{order.id} placed successfully!",
        "order_id": order.id,
        "total_amount": order.total_amount,
    }), 201


@app.route("/order_history")
@login_required
def order_history():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("order_history.html", orders=orders)


# ----------------- PROFILE & SUPPORT ROUTES -----------------

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        new_name = (data.get("name") or "").strip()
        new_password = (data.get("new_password") or "").strip()

        if new_name:
            current_user.name = new_name
        if new_password:
            if len(new_password) < 6:
                return jsonify({"error": "New password must be at least 6 characters."}), 400
            current_user.password = bcrypt.generate_password_hash(new_password).decode("utf-8")

        db.session.commit()
        return jsonify({"message": "Profile updated successfully!"}), 200

    total_orders = Order.query.filter_by(user_id=current_user.id).count()
    total_spent = (
        db.session.query(func.coalesce(func.sum(Order.total_amount), 0.0))
        .filter(Order.user_id == current_user.id, Order.status != "Cancelled")
        .scalar()
    )
    return render_template("profile.html", total_orders=total_orders, total_spent=round(float(total_spent), 2))


@app.route("/support", methods=["GET", "POST"])
@login_required
def support():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        subject = (data.get("subject") or "").strip()
        message = (data.get("message") or "").strip()

        if not subject or not message:
            return jsonify({"error": "Please enter both a subject and message."}), 400

        ticket = SupportTicket(user_id=current_user.id, subject=subject, message=message)
        db.session.add(ticket)
        db.session.commit()
        return jsonify({"message": "Support ticket submitted! Our canteen desk will respond soon."}), 201

    tickets = SupportTicket.query.filter_by(user_id=current_user.id).order_by(SupportTicket.created_at.desc()).all()
    return render_template("support.html", tickets=tickets)


# ----------------- ADMIN DASHBOARD & APIs -----------------

@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        return redirect(url_for("home"))

    orders = Order.query.order_by(Order.created_at.desc()).all()
    menu_items = MenuItem.query.order_by(MenuItem.id.desc()).all()
    tickets = SupportTicket.query.order_by(SupportTicket.created_at.desc()).all()

    total_revenue = (
        db.session.query(func.coalesce(func.sum(Order.total_amount), 0.0))
        .filter(Order.status != "Cancelled")
        .scalar()
    )
    stats = {
        "revenue": round(float(total_revenue), 2),
        "total_orders": len(orders),
        "active_orders": sum(1 for o in orders if o.status in ("Pending", "Preparing", "Ready")),
        "total_users": User.query.count(),
    }
    return render_template(
        "admin_dashboard.html",
        orders=orders,
        menu_items=menu_items,
        tickets=tickets,
        stats=stats,
    )


@app.route("/api/admin/order/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order_status(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    valid_statuses = {"Pending", "Preparing", "Ready", "Completed", "Cancelled"}
    if new_status not in valid_statuses:
        return jsonify({"error": "Invalid order status"}), 400

    order.status = new_status
    db.session.commit()
    return jsonify({"message": f"Order #{order.id} marked as {new_status}", "status": new_status}), 200


@app.route("/api/admin/menu/add", methods=["POST"])
@admin_required
def admin_add_menu_item():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    category = data.get("category", "Food")
    description = (data.get("description") or "Freshly prepared canteen special.").strip()
    try:
        price = float(data.get("price", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid price"}), 400

    if not name or price <= 0 or category not in ("Food", "Beverage"):
        return jsonify({"error": "Provide a valid dish name, category, and price > 0."}), 400

    item = MenuItem(name=name, category=category, price=price, description=description, is_available=True)
    db.session.add(item)
    db.session.commit()
    return jsonify({"message": f"{name} added to menu!", "item": item.to_dict()}), 201


@app.route("/api/admin/menu/<int:item_id>/toggle", methods=["POST"])
@admin_required
def admin_toggle_menu_item(item_id):
    item = db.session.get(MenuItem, item_id)
    if not item:
        return jsonify({"error": "Menu item not found"}), 404

    item.is_available = not item.is_available
    db.session.commit()
    state = "Available" if item.is_available else "Sold Out"
    return jsonify({"message": f"{item.name} is now {state}", "is_available": item.is_available}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)