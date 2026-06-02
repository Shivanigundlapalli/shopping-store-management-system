from flask import Flask, render_template
from database.db import create_tables

from routes.product_routes import product_bp
from routes.customer_routes import customer_bp
from routes.order_routes import order_bp

import sqlite3

app = Flask(__name__)

create_tables()

app.register_blueprint(product_bp)
app.register_blueprint(customer_bp)
app.register_blueprint(order_bp)


@app.route("/")
def home():
    return "Shopping Store Bot Running"


@app.route("/admin")
def admin_dashboard():

    conn = sqlite3.connect("store.db")
    cursor = conn.cursor()

    # Dashboard Stats

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(amount) FROM orders")
    revenue = cursor.fetchone()[0]

    if revenue is None:
        revenue = 0

    # Products

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    # Low Stock Products

    cursor.execute(
        "SELECT * FROM products WHERE stock <= 5"
    )

    low_stock_products = cursor.fetchall()

    # Customers

    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()

    # Orders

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

    orders = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_customers=total_customers,
        total_orders=total_orders,
        total_revenue=revenue,
        products=products,
        customers=customers,
        orders=orders,
        low_stock_products=low_stock_products
    )


if __name__ == "__main__":
    app.run(debug=True)