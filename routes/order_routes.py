from flask import Blueprint, request
import sqlite3

order_bp = Blueprint("order_bp", __name__)


# CREATE ORDER
@order_bp.route("/create-order", methods=["POST"])
def create_order():

    data = request.json

    customer_id = data["customer_id"]
    product_id = data["product_id"]
    quantity = data["quantity"]

    conn = sqlite3.connect("store.db")
    cursor = conn.cursor()

    # Get product price and stock
    cursor.execute(
        "SELECT price, stock FROM products WHERE id=?",
        (product_id,)
    )

    product = cursor.fetchone()

    if not product:
        conn.close()
        return {"error": "Product not found"}, 404

    price = product[0]
    stock = product[1]

    if quantity > stock:
        conn.close()
        return {"error": "Not enough stock"}, 400

    amount = price * quantity

    # Save order
    conn.execute(
        """
        INSERT INTO orders
        (customer_id, product_id, quantity, amount)
        VALUES (?, ?, ?, ?)
        """,
        (
            customer_id,
            product_id,
            quantity,
            amount
        )
    )

    # Reduce stock
    new_stock = stock - quantity

    conn.execute(
        "UPDATE products SET stock=? WHERE id=?",
        (
            new_stock,
            product_id
        )
    )

    conn.commit()
    conn.close()

    return {
        "message": "Order Created Successfully",
        "amount": amount
    }


# GET ALL ORDERS
@order_bp.route("/orders", methods=["GET"])
def get_orders():

    conn = sqlite3.connect("store.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM orders")

    orders = cursor.fetchall()

    conn.close()

    return {"orders": orders}


# ORDER DETAILS WITH JOIN
@order_bp.route("/order-details", methods=["GET"])
def order_details():

    conn = sqlite3.connect("store.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        customers.name,
        products.name,
        orders.quantity,
        orders.amount
    FROM orders
    JOIN customers
        ON orders.customer_id = customers.id
    JOIN products
        ON orders.product_id = products.id
    """)

    data = cursor.fetchall()

    conn.close()

    result = []

    for row in data:
        result.append({
            "customer": row[0],
            "product": row[1],
            "quantity": row[2],
            "amount": row[3]
        })

    return {"orders": result}


# DASHBOARD API
@order_bp.route("/dashboard", methods=["GET"])
def dashboard():

    conn = sqlite3.connect("store.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(amount) FROM orders")
    revenue = cursor.fetchone()[0]

    conn.close()

    return {
        "total_products": total_products,
        "total_customers": total_customers,
        "total_orders": total_orders,
        "total_revenue": revenue
    }