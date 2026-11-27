from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from pathlib import Path

app = Flask(__name__)
CORS(app)  # For a student project. In production, restrict this to your frontend domain.

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "restaurant.db"

MENU = [
    (1, "Crispy Veg Bites", "Starters", 149, "Crunchy vegetable bites with a house dip.", "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=80"),
    (2, "Paneer Tikka", "Starters", 219, "Smoky paneer cubes with herbs and spices.", "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?auto=format&fit=crop&w=900&q=80"),
    (3, "Classic Veg Thali", "Main Course", 249, "A comforting selection of Indian favourites.", "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=80"),
    (4, "Butter Paneer", "Main Course", 269, "Paneer in a rich, creamy tomato gravy.", "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=900&q=80"),
    (5, "Margherita Pizza", "Pizza", 299, "Classic cheese, tomato and fresh basil.", "https://images.unsplash.com/photo-1579751626657-72bc17010498?auto=format&fit=crop&w=900&q=80"),
    (6, "Farmhouse Pizza", "Pizza", 349, "Loaded with colourful vegetables and cheese.", "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=900&q=80"),
    (7, "Fresh Lime Soda", "Drinks", 79, "Refreshing lime soda, sweet or salted.", "https://images.unsplash.com/photo-1513558161293-c1972a5b7a8a?auto=format&fit=crop&w=900&q=80"),
    (8, "Cold Coffee", "Drinks", 129, "Chilled coffee blended until smooth.", "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?auto=format&fit=crop&w=900&q=80"),
]
SET = set()

def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                customer_address TEXT NOT NULL,
                total REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                menu_item_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id)
            )
        """)
        count = connection.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]
        if count == 0:
            connection.executemany(
                "INSERT INTO menu_items (id, name, category, price, description, image_url) VALUES (?, ?, ?, ?, ?, ?)",
                MENU
            )

@app.get("/")
def home():
    return jsonify({
        "message": "Welcome to SJ Restaurant API",
        "status": "running",
        "endpoints": ["/api/health", "/api/menu", "/api/orders"]
    })

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "message": "SJ Restaurant API is working"})

@app.get("/api/menu")
def get_menu():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, name, category, price, description, image_url FROM menu_items ORDER BY id"
        ).fetchall()
    return jsonify({"items": [dict(row) for row in rows]})

@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    name = str(data.get("customer_name", "")).strip()
    phone = str(data.get("customer_phone", "")).strip()
    address = str(data.get("customer_address", "")).strip()
    items = data.get("items")

    if not name or not phone or not address:
        return jsonify({"error": "Name, phone number and delivery address are required."}), 400
    if len(name) > 80 or len(phone) > 20 or len(address) > 300:
        return jsonify({"error": "One or more fields are too long."}), 400
    if not isinstance(items, list) or not items:
        return jsonify({"error": "Please add at least one menu item."}), 400

    quantities = {}
    try:
        for item in items:
            item_id = int(item["menu_item_id"])
            quantity = int(item["quantity"])
            if quantity < 1 or quantity > 20:
                raise ValueError
            quantities[item_id] = quantities.get(item_id, 0) + quantity
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid item or quantity."}), 400

    with get_connection() as connection:
        placeholders = ",".join("?" for _ in quantities)
        rows = connection.execute(
            f"SELECT id, name, price FROM menu_items WHERE id IN ({placeholders})",
            list(quantities.keys())
        ).fetchall()
        products = {row["id"]: row for row in rows}
        if len(products) != len(quantities):
            return jsonify({"error": "One or more selected menu items do not exist."}), 400

        total = sum(products[item_id]["price"] * qty for item_id, qty in quantities.items())
        cursor = connection.execute(
            "INSERT INTO orders (customer_name, customer_phone, customer_address, total) VALUES (?, ?, ?, ?)",
            (name, phone, address, total)
        )
        order_id = cursor.lastrowid

        for item_id, qty in quantities.items():
            product = products[item_id]
            connection.execute(
                """INSERT INTO order_items
                   (order_id, menu_item_id, item_name, quantity, unit_price)
                   VALUES (?, ?, ?, ?, ?)""",
                (order_id, item_id, product["name"], qty, product["price"])
            )

    return jsonify({
        "message": "Order placed successfully",
        "order_id": order_id,
        "total": total
    }), 201

@app.get("/api/orders/<int:order_id>")
def get_order(order_id):
    with get_connection() as connection:
        order = connection.execute(
            "SELECT id, customer_name, customer_phone, customer_address, total, created_at FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()
        if order is None:
            return jsonify({"error": "Order not found"}), 404
        items = connection.execute(
            "SELECT item_name, quantity, unit_price FROM order_items WHERE order_id = ?",
            (order_id,)
        ).fetchall()
    result = dict(order)
    result["items"] = [dict(item) for item in items]
    return jsonify(result)

initialize_database()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
