
from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
from database import get_db_connection, initialize_database

app = Flask(
    __name__,
    static_folder="../frontend",
    static_url_path=""
)

# Initialize database
initialize_database()


def validate_product(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object."

    name = data.get("name")
    category = data.get("category")
    price = data.get("price")
    quantity = data.get("quantity")

    if not isinstance(name, str) or not name.strip():
        return "Product name is required."

    if len(name.strip()) > 100:
        return "Product name must be under 100 characters."

    if not isinstance(category, str) or not category.strip():
        return "Category is required."

    try:
        price = float(price)
        quantity = int(quantity)
    except (ValueError, TypeError):
        return "Price and quantity must be valid numbers."

    if price < 0 or quantity < 0:
        return "Price and quantity cannot be negative."

    if isinstance(quantity, bool) or price != price:
        return "Invalid numeric values."

    return None


@app.route("/")
def home():
    return send_from_directory(app.static_folder, "index.html")


# Get all products
@app.route("/api/products", methods=["GET"])
def get_products():
    search = request.args.get("search", "").strip()

    with get_db_connection() as conn:
        products = conn.execute("""
            SELECT * FROM products
            WHERE name LIKE ? OR category LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%")).fetchall()

    return jsonify({
        "success": True,
        "count": len(products),
        "data": [dict(product) for product in products]
    })


# Dashboard statistics
@app.route("/api/dashboard", methods=["GET"])
def dashboard():
    with get_db_connection() as conn:
        stats = conn.execute("""
            SELECT
                COUNT(*) AS total_products,
                COALESCE(SUM(quantity), 0) AS total_stock,
                COALESCE(SUM(price * quantity), 0) AS inventory_value,
                COALESCE(SUM(CASE WHEN quantity <= 5 THEN 1 ELSE 0 END), 0)
                    AS low_stock
            FROM products
        """).fetchone()

    return jsonify({
        "success": True,
        "data": dict(stats)
    })


# Add product
@app.route("/api/products", methods=["POST"])
def add_product():
    data = request.get_json(silent=True)
    error = validate_product(data)

    if error:
        return jsonify({"success": False, "message": error}), 400

    with get_db_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO products (name, category, price, quantity)
            VALUES (?, ?, ?, ?)
        """, (
            data["name"].strip(),
            data["category"].strip(),
            float(data["price"]),
            int(data["quantity"])
        ))

        product_id = cursor.lastrowid
        product = conn.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

    return jsonify({
        "success": True,
        "message": "Product added successfully!",
        "data": dict(product)
    }), 201


# Update product
@app.route("/api/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.get_json(silent=True)
    error = validate_product(data)

    if error:
        return jsonify({"success": False, "message": error}), 400

    with get_db_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

        if existing is None:
            return jsonify({
                "success": False,
                "message": "Product not found."
            }), 404

        conn.execute("""
            UPDATE products
            SET name = ?, category = ?, price = ?, quantity = ?
            WHERE id = ?
        """, (
            data["name"].strip(),
            data["category"].strip(),
            float(data["price"]),
            int(data["quantity"]),
            product_id
        ))

        product = conn.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

    return jsonify({
        "success": True,
        "message": "Product updated successfully!",
        "data": dict(product)
    })


# Delete product
@app.route("/api/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    with get_db_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )

        if cursor.rowcount == 0:
            return jsonify({
                "success": False,
                "message": "Product not found."
            }), 404

    return jsonify({
        "success": True,
        "message": "Product deleted successfully!"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "message": "InventoryHub API is running!"
    })


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "message": "Resource not found."
    }), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "success": False,
        "message": "Internal server error."
    }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
