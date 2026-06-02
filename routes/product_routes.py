from flask import Blueprint, request
import sqlite3

product_bp = Blueprint("product_bp", __name__)


@product_bp.route("/add-product", methods=["POST"])
def add_product():

    data = request.json

    conn = sqlite3.connect("store.db")

    conn.execute(
        "INSERT INTO products(name, price, stock) VALUES(?,?,?)",
        (data["name"], data["price"], data["stock"])
    )

    conn.commit()
    conn.close()

    return {"message": "Product Added Successfully"}


@product_bp.route("/products", methods=["GET"])
def get_products():

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    conn.close()

    return {"products": products}


@product_bp.route("/update-product/<int:id>", methods=["PUT"])
def update_product(id):

    data = request.json

    conn = sqlite3.connect("store.db")

    conn.execute(
        "UPDATE products SET price=?, stock=? WHERE id=?",
        (data["price"], data["stock"], id)
    )

    conn.commit()
    conn.close()

    return {"message": "Product Updated Successfully"}


@product_bp.route("/delete-product/<int:id>", methods=["DELETE"])
def delete_product(id):

    conn = sqlite3.connect("store.db")

    conn.execute(
        "DELETE FROM products WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return {"message": "Product Deleted Successfully"}