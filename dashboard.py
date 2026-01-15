from flask import Flask, render_template, request, redirect, session
import sqlite3, bcrypt, requests
from admin_config import ADMIN_USERNAME, ADMIN_PASSWORD_HASH

app = Flask(__name__)
app.secret_key = "CHANGE_THIS_SECRET_KEY"

BOT_API_URL = "http://127.0.0.1:8080/broadcast"
ADMIN_API_KEY = "q7FJpK9R0b6xXcP4Yx2zK8mZrA1sVw9_"   # same as bot.py

def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USERNAME:
            password = request.form.get("password", "").encode()
            if bcrypt.checkpw(password, ADMIN_PASSWORD_HASH):
                session["admin"] = True
                return redirect("/")
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------- DASHBOARD ----------
@app.route("/")
def dashboard():
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db()
    db = conn.cursor()

    db.execute("SELECT COUNT(*) FROM users")
    total_users = db.fetchone()[0]

    db.execute("SELECT SUM(balance) FROM users")
    total_balance = db.fetchone()[0] or 0

    db.execute("SELECT user_id, amount FROM withdraw_requests")
    pending = db.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total_users=total_users,
        total_balance=total_balance,
        pending=pending
    )

# ---------- CHANGE PASSWORD ----------
@app.route("/change-password", methods=["GET", "POST"])
def change_password():
    if not session.get("admin"):
        return redirect("/login")

    global ADMIN_PASSWORD_HASH

    if request.method == "POST":
        old = request.form.get("old_password", "").encode()
        new = request.form.get("new_password", "").encode()

        if not bcrypt.checkpw(old, ADMIN_PASSWORD_HASH):
            return render_template("change_password.html", error="Old password incorrect")

        ADMIN_PASSWORD_HASH = bcrypt.hashpw(new, bcrypt.gensalt())
        return render_template("change_password.html", success="Password updated")

    return render_template("change_password.html")

# ---------- APPROVE ----------
@app.route("/approve/<int:uid>", methods=["POST"])
def approve(uid):
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db()
    db = conn.cursor()

    db.execute("SELECT amount FROM withdraw_requests WHERE user_id=?", (uid,))
    row = db.fetchone()

    if row:
        amt = row["amount"]
        db.execute("DELETE FROM withdraw_requests WHERE user_id=?", (uid,))
        db.execute(
            "INSERT INTO withdraw_history (user_id, amount, status) VALUES (?, ?, ?)",
            (uid, amt, "approved")
        )
        conn.commit()

    conn.close()
    return redirect("/")

# ---------- REJECT ----------
@app.route("/reject/<int:uid>", methods=["POST"])
def reject(uid):
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db()
    db = conn.cursor()

    db.execute("SELECT amount FROM withdraw_requests WHERE user_id=?", (uid,))
    row = db.fetchone()

    if row:
        amt = row["amount"]
        db.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (amt, uid))
        db.execute("DELETE FROM withdraw_requests WHERE user_id=?", (uid,))
        db.execute(
            "INSERT INTO withdraw_history (user_id, amount, status) VALUES (?, ?, ?)",
            (uid, amt, "rejected")
        )
        conn.commit()

    conn.close()
    return redirect("/")

# ---------- DASHBOARD BROADCAST ----------
@app.route("/broadcast", methods=["POST"])
def dashboard_broadcast():
    if not session.get("admin"):
        return redirect("/login")

    text = request.form.get("message", "").strip()
    if not text:
        return redirect("/")

    requests.post(
        BOT_API_URL,
        headers={"X-ADMIN-KEY": ADMIN_API_KEY},
        json={"message": text},
        timeout=5
    )

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
