from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "123"

# ---------- BANCO ----------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        item TEXT,
        price REAL
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- CARDÁPIO ----------
menu_items = [
    {"name": "Pizza", "price": 35, "img": "pizza.jpg"},
    {"name": "Hambúrguer", "price": 20, "img": "burger.jpg"},
    {"name": "Batata Frita", "price": 15, "img": "fries.jpg"},
]

# ---------- HOME ----------
@app.route("/")
def home():
    return redirect("/login")

# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form["user"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (user, password) VALUES (?,?)", (user, password))
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["user"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE user=? AND password=?", (user, password))
        result = c.fetchone()
        conn.close()

        if result:
            session["user"] = user
            session["cart"] = []
            return redirect("/menu")

        return "Login inválido"

    return render_template("login.html")

# ---------- MENU ----------
@app.route("/menu")
def menu():
    if "user" not in session:
        return redirect("/login")
    return render_template("menu.html", items=menu_items)

# ---------- ADD CART ----------
@app.route("/add/<name>/<int:price>")
def add(name, price):
    if "cart" not in session:
        session["cart"] = []

    session["cart"].append({"name": name, "price": price})
    session.modified = True
    return redirect("/menu")

# ---------- CART ----------
@app.route("/cart")
def cart():
    total = sum(i["price"] for i in session.get("cart", []))
    return render_template("cart.html", cart=session.get("cart", []), total=total)

# ---------- FINALIZAR ----------
@app.route("/checkout")
def checkout():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    for i in session.get("cart", []):
        c.execute("INSERT INTO orders (user, item, price) VALUES (?,?,?)",
                  (session["user"], i["name"], i["price"]))

    conn.commit()
    conn.close()

    session["cart"] = []
    return render_template("success.html")

# ---------- ADMIN ----------
@app.route("/admin")
def admin():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM orders")
    orders = c.fetchall()
    conn.close()

    return render_template("admin.html", orders=orders)

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)