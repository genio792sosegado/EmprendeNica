from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from functools import wraps
from pathlib import Path
import psycopg

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "emprendenica.db"
DATABASE_URL = os.environ.get("DATABASE_URL")

app = Flask(__name__)
app.secret_key = "cambiar-esta-clave-en-produccion"


def get_db():
    if DATABASE_URL:
        conn = psycopg.connect(
            DATABASE_URL,
            row_factory=psycopg.rows.dict_row
        )
        return conn
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

def init_db():
    conn = get_db()
    schema = (BASE_DIR / "database" / "schema.sql").read_text(encoding="utf-8")
    conn.executescript(schema)

    # Usuarios de demostraciÃ³n
    users = [
        ("Administrador", "admin", "admin123", "Administrador"),
        ("Vendedor Demo", "vendedor", "123456", "Usuario"),
        ("Auditor Demo", "auditor", "123456", "Auditor"),
    ]
    for name, username, password, role in users:
        conn.execute(
            """INSERT OR IGNORE INTO users(name, username, password, role)
               VALUES (?, ?, ?, ?)""",
            (name, username, password, role)
        )
    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Debes iniciar sesiÃ³n.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def roles_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                flash("No tienes permisos para realizar esta acciÃ³n.", "danger")
                return redirect(url_for("dashboard"))
            return f(*args, **kwargs)
        return decorated
    return decorator


def audit(action):
    conn = get_db()
    conn.execute(
        "INSERT INTO audit_logs(user_id, action) VALUES (?, ?)",
        (session.get("user_id"), action)
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return redirect(url_for("dashboard")) if "user_id" in session else redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            audit(f"Inicio de sesiÃ³n: {username}")
            return redirect(url_for("dashboard"))

        flash("Usuario o contraseÃ±a incorrectos.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    if "user_id" in session:
        audit("Cierre de sesiÃ³n")
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    products = conn.execute("""
        SELECT p.*, u.name AS seller
        FROM products p
        JOIN users u ON u.id = p.user_id
        ORDER BY p.id DESC
    """).fetchall()
    conn.close()
    return render_template("dashboard.html", products=products)


@app.route("/products/new", methods=["GET", "POST"])
@roles_required("Administrador", "Usuario")
def new_product():
    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form["description"].strip()
        price = request.form["price"]
        stock = request.form["stock"]

        if not name or not price:
            flash("Nombre y precio son obligatorios.", "warning")
            return render_template("product_form.html")

        conn = get_db()
        conn.execute(
            """INSERT INTO products(name, description, price, stock, user_id)
               VALUES (?, ?, ?, ?, ?)""",
            (name, description, float(price), int(stock), session["user_id"])
        )
        conn.commit()
        conn.close()
        audit(f"CreaciÃ³n de producto: {name}")
        flash("Producto creado correctamente.", "success")
        return redirect(url_for("dashboard"))

    return render_template("product_form.html")


@app.route("/products/<int:product_id>/delete", methods=["POST"])
@roles_required("Administrador", "Usuario")
def delete_product(product_id):
    conn = get_db()
    product = conn.execute(
        "SELECT name, user_id FROM products WHERE id=?", (product_id,)
    ).fetchone()

    if not product:
        conn.close()
        flash("Producto no encontrado.", "warning")
        return redirect(url_for("dashboard"))

    if session["role"] != "Administrador" and product["user_id"] != session["user_id"]:
        conn.close()
        flash("Solo puedes eliminar tus propios productos.", "danger")
        return redirect(url_for("dashboard"))

    conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()
    audit(f"EliminaciÃ³n de producto: {product['name']}")
    flash("Producto eliminado.", "success")
    return redirect(url_for("dashboard"))

@app.route("/products/<int:product_id>")
@login_required
def product_detail(product_id):
    conn = get_db()

    product = conn.execute("""
        SELECT p.*, u.name AS seller
        FROM products p
        JOIN users u ON u.id = p.user_id
        WHERE p.id = ?
    """, (product_id,)).fetchone()

    conn.close()

    if not product:
        flash("Producto no encontrado.", "warning")
        return redirect(url_for("dashboard"))

    return render_template(
        "product_detail.html",
        product=product
    )
@app.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def cart_add(product_id):
    conn = get_db()

    product = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (product_id,)
    ).fetchone()

    conn.close()

    if not product:
        flash("Producto no encontrado.", "warning")
        return redirect(url_for("dashboard"))

    if product["stock"] <= 0:
        flash("Este producto está agotado.", "warning")
        return redirect(url_for("dashboard"))

    cart = session.get("cart", {})

    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    session["cart"] = cart

    flash("Producto agregado al carrito.", "success")

    return redirect(url_for("dashboard"))
@app.route("/cart/update/<int:product_id>/<action>", methods=["POST"])
@login_required
def cart_update(product_id, action):
    cart = session.get("cart", {})
    product_id = str(product_id)

    if product_id not in cart:
        flash("El producto no está en el carrito.", "warning")
        return redirect(url_for("cart"))

    if action == "increase":
        cart[product_id] += 1

    elif action == "decrease":
        cart[product_id] -= 1

        if cart[product_id] <= 0:
            del cart[product_id]

    session["cart"] = cart

    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
@login_required
def cart_remove(product_id):
    cart = session.get("cart", {})
    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]
        session["cart"] = cart
        flash("Producto eliminado del carrito.", "success")

    return redirect(url_for("cart"))
@app.route("/order-details")
@login_required
def order_details():
    return render_template("order_details.html")


@app.route("/checkout")
@login_required
def checkout():
    cart = session.get("cart", {})

    products = []
    total = 0

    conn = get_db()

    for product_id, quantity in cart.items():

        product = conn.execute("""
            SELECT p.*, u.name AS seller
            FROM products p
            JOIN users u ON u.id = p.user_id
            WHERE p.id = ?
        """, (product_id,)).fetchone()

        if product:
            subtotal = product["price"] * quantity
            total += subtotal

            products.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

    conn.close()

    if not products:
        flash("Tu carrito está vacío.", "warning")
        return redirect(url_for("cart"))

    return render_template(
        "checkout.html",
        products=products,
        total=total
    )
@app.route("/cart")
@login_required
def cart():
    cart = session.get("cart", {})

    products = []
    total = 0

    conn = get_db()

    for product_id, quantity in cart.items():

        product = conn.execute("""
            SELECT p.*, u.name AS seller
            FROM products p
            JOIN users u ON u.id = p.user_id
            WHERE p.id = ?
        """, (product_id,)).fetchone()

        if product:
            subtotal = product["price"] * quantity
            total += subtotal

            products.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

    conn.close()

    return render_template(
        "cart.html",
        products=products,
        total=total
    )

    


@app.route("/audit")
@roles_required("Administrador", "Auditor")
def audit_view():
    conn = get_db()
    logs = conn.execute("""
        SELECT a.created_at, a.action, COALESCE(u.username, 'sistema') AS username
        FROM audit_logs a
        LEFT JOIN users u ON u.id = a.user_id
        ORDER BY a.id DESC
    """).fetchall()
    conn.close()
    return render_template("audit.html", logs=logs)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)



