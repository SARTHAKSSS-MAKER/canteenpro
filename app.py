from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_mysqldb import MySQL
from flask_cors import CORS
from logging import FileHandler,WARNING
import datetime

# Initialize Flask app
app = Flask(__name__)
file_handler = FileHandler('errorlog.txt')
file_handler.setLevel(WARNING)
app.secret_key = "your_secret_key"  # Change this to a strong secret key for security
CORS(app)

# Initialize Extensions
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

# Configure MySQL Connection
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "Sarthak1112"  # Change this to your MySQL password
app.config["MYSQL_DB"] = "foodordering"

mysql = MySQL(app)

# User Model
class User(UserMixin):
    def __init__(self, id, email, password):
        self.id = int(id)
        self.email = email
        self.password = password

# Load user for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user_data = cursor.fetchone()
    cursor.close()
    
    if user_data:
        return User(user_data[0], user_data[1], user_data[2])
    return None

# Signup Route
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({"error": "Email already exists! Try logging in."}), 400

        cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, hashed_password))
        mysql.connection.commit()
        cursor.close()

        return jsonify({"message": "Signup successful! Please log in."}), 201

    return render_template("signup.html")

# Login Route
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()

        if user and bcrypt.check_password_hash(user[2], password):
            user_obj = User(user[0], user[1], user[2])
            login_user(user_obj)
            return redirect(url_for("home"))
        else:
            return jsonify({"error": "Invalid credentials"}), 401

    return render_template("login.html")

# Home Route (Accessible after login)
@app.route("/", methods=["GET"])
@app.route("/home", methods=["GET"])
@login_required
def home():
    return render_template("index.html")


# Menu Route (Returns JSON)
@app.route("/menu", methods=["GET"])
def menu():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, name, category, price FROM menu_items")
    items = cursor.fetchall()
    cursor.close()

    if not items:
        print("No menu items found in database!")

    # Convert price from USD to INR (Assuming 1 USD = 83 INR)
    exchange_rate = 83
    menu_items = []
    for item in items:
        menu_items.append({
            "id": item[0],
            "name": item[1],
            "category": item[2],
            "price": round(float(item[3]) *
    exchange_rate, 2)                        
        })

    return render_template("menu.html", menu_items=menu_items)

# Cart Route
@app.route("/cart")
@login_required
def cart():
    cart_items = session.get("cart", [])
    return render_template("cart.html", cart=cart_items)

# Add to Cart
@app.route("/add_to_cart", methods=["POST"])
@login_required
def add_to_cart():
    data = request.json
    item_id = data.get("id")
    name = data.get("name")
    price = data.get("price")

    if not item_id or not name or not price:
        return jsonify({"error": "Invalid item data"}), 400

    cart = session.get("cart", [])
    for item in cart:
        if item["id"] == item_id:
            item["quantity"] += 1
            break
    else:
        cart.append({"id": item_id, "name": name, "price": price, "quantity": 1})

    session["cart"] = cart
    return jsonify({"message": f"{name} added to cart", "cart": cart})

# Remove from Cart
@app.route("/remove_from_cart", methods=["POST"])
@login_required
def remove_from_cart():
    data = request.json
    item_id = data.get("id")

    if not item_id:
        return jsonify({"error": "Invalid item ID"}), 400

    cart = session.get("cart", [])
    updated_cart = [item for item in cart if str(item["id"]) != str(item_id)]

    session["cart"] = updated_cart
    return jsonify({"message": "Item removed from cart", "cart": updated_cart})

# Update Cart Item Quantity
@app.route("/update_cart", methods=["POST"])
@login_required
def update_cart():
    data = request.json
    item_id = data.get("id")
    quantity = data.get("quantity")

    if not item_id or quantity is None or quantity < 1:
        return jsonify({"error": "Invalid item data"}), 400

    cart = session.get("cart", [])
    
    for item in cart:
        if str(item["id"]) == str(item_id):
            item["quantity"] = quantity
            break

    session["cart"] = cart
    return jsonify({"message": "Cart updated successfully", "cart": cart})

#load cart Route
@app.route("/get_cart", methods=["GET"])
@login_required
def get_cart():
    cart = session.get("cart", [])
    return jsonify({"cart": cart})

# Checkout Route
@app.route("/checkout")
@login_required
def checkout():
    return render_template("checkout.html")

# Place Order
@app.route("/place_order", methods=["POST"])
@login_required
def place_order():
    try:
        # Check if request is JSON
        data = request.get_json(silent=True)

        print("Received Data:", data)  # Debugging log
        
        # If JSON is missing, check for form data
        if not data:
            item_id = request.form.get("item_id")
            quantity = request.form.get("quantity")
            if not item_id or not quantity:
                return jsonify({"error": "Missing item ID or quantity"}), 400
            data = {"items": [{"id": item_id, "quantity": int(quantity)}]}  # Convert to JSON format

        print("Received Data:", data)  # Debugging log

        # Validate JSON
        if "items" not in data or not isinstance(data["items"], list):
            return jsonify({"error": "Invalid or missing JSON data"}), 400

        cursor = mysql.connection.cursor()
        for item in data["items"]:
            item_id = item.get("id")
            quantity = item.get("quantity")
            if item_id is None or quantity is None:
                return jsonify({"error": "Missing item ID or quantity"}), 400
            
            order_date = datetime.datetime.now()

            cursor.execute(
                "INSERT INTO orders (user_id, item_id, quantity,order_date) VALUES (%s, %s, %s,%s)",
                (current_user.id, item_id, quantity,order_date)
            )

        mysql.connection.commit()
        cursor.close()

        return jsonify({"message": "Order placed successfully!"}), 201

    except Exception as e:
        print("Error in place_order:", str(e))  # Print error to Flask terminal
        return jsonify({"error": str(e)}), 500


# Order History
@app.route("/order_history", methods=["GET"])
@login_required
def order_history():
    # Create a cursor to interact with the MySQL database
    cursor = mysql.connection.cursor()

    # Query to fetch orders for the current user (assuming user_id is stored in current_user.id)
    cursor.execute("SELECT * FROM orders WHERE user_id = %s", (current_user.id,))
    
    # Fetch all the orders
    orders = cursor.fetchall()

    # Close the cursor after fetching data
    cursor.close()

    # Return the rendered template with the order history data
    return render_template("order_history.html", orders=orders)

# Profile Route
@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user)

# Admin Dashboard
@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if current_user.email != "admin@example.com":
        return "Unauthorized Access", 403

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    cursor.close()
    return render_template("admin_dashboard.html", orders=orders)

# Support Route
@app.route("/support")
@login_required
def support():
    return render_template("support.html")

# Logout Route
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# Run Flask App
if __name__ == "__main__":
    app.run(debug=True)