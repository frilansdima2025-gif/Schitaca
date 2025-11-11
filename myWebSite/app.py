from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date

DB_NAME = "unibudget.db"

app = Flask(__name__)


def init_db():
    """Створює таблицю, якщо її ще немає."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()


def get_db_connection():
    """Повертає підключення до бази з рядками у вигляді dict-подібних об'єктів."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn





@app.route("/", methods=["GET"])
def index():
    """Головна сторінка: форма + список витрат."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses ORDER BY id DESC")
    expenses = cursor.fetchall()

    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0]
    conn.close()

    if total is None:
        total = 0

    return render_template("index.html", expenses=expenses, total=total)


@app.route("/add", methods=["POST"])
def add_expense():
    """Приймає дані з форми та записує нову витрату в базу."""
    category = request.form.get("category", "").strip()
    amount = request.form.get("amount", "").strip()
    description = request.form.get("description", "").strip()

    if not category or not amount:
        # Якщо не заповнили категорію або суму – просто повертаємось на головну
        return redirect(url_for("index"))

    try:
        amount_value = float(amount)
    except ValueError:
        # Якщо сума некоректна (букви замість цифр) – теж повертаємось
        return redirect(url_for("index"))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
        (date.today().isoformat(), category, amount_value, description)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    """Видаляє витрату по id."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Створюємо таблицю одразу при старті програми
    with app.app_context():
        init_db()

    app.run(debug=True)