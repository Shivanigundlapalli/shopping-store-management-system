from flask import Blueprint, request
import sqlite3

customer_bp = Blueprint("customer_bp", __name__)



@customer_bp.route("/add-customer", methods=["POST"])
def add_customer():

    data = request.json

    conn = sqlite3.connect("store.db")

    conn.execute(
        "INSERT INTO customers(name, phone) VALUES(?, ?)",
        (
            data["name"],
            data["phone"]
        )
    )

    conn.commit()
    conn.close()

    return {"message": "Customer Added Successfully"}


@customer_bp.route("/customers", methods=["GET"])
def get_customers():

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM customers")

    customers = cursor.fetchall()

    conn.close()

    return {"customers": customers}