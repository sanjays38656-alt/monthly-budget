from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from datetime import date
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = Path(__file__).with_name("budget.db")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            category TEXT NOT NULL,
            kind TEXT NOT NULL CHECK(kind IN ('Income','Expense')),
            txn_date TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL CHECK(amount >= 0)
        )""")

@app.route("/")
def index():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    with db() as con:
        rows = con.execute("SELECT * FROM transactions WHERE substr(txn_date,1,7)=? ORDER BY txn_date DESC, id DESC", (month,)).fetchall()
        income = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='Income' AND substr(txn_date,1,7)=?", (month,)).fetchone()[0]
        expense = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='Expense' AND substr(txn_date,1,7)=?", (month,)).fetchone()[0]
        budget_row = con.execute("SELECT amount FROM budgets WHERE month=?", (month,)).fetchone()
        budget = budget_row["amount"] if budget_row else 0
        categories = con.execute("""SELECT category, SUM(amount) total FROM transactions
            WHERE kind='Expense' AND substr(txn_date,1,7)=? GROUP BY category ORDER BY total DESC""", (month,)).fetchall()
    return render_template("index.html", rows=rows, month=month, income=income,
                           expense=expense, balance=income-expense, budget=budget, categories=categories)

@app.post("/transaction/add")
def add_transaction():
    title = request.form.get("title","").strip()
    category = request.form.get("category","").strip()
    kind = request.form.get("kind","Expense")
    txn_date = request.form.get("txn_date","")
    try:
        amount = float(request.form.get("amount","0"))
        if not title or not category or amount <= 0 or kind not in ("Income","Expense") or not txn_date:
            raise ValueError()
        with db() as con:
            con.execute("INSERT INTO transactions(title,amount,category,kind,txn_date) VALUES(?,?,?,?,?)",
                        (title, amount, category, kind, txn_date))
        flash("Transaction added successfully.", "success")
    except ValueError:
        flash("Please enter valid transaction details. Amount must be greater than zero.", "error")
    return redirect(url_for("index", month=txn_date[:7] if txn_date else date.today().strftime("%Y-%m")))

@app.post("/transaction/delete/<int:transaction_id>")
def delete_transaction(transaction_id):
    month = request.form.get("month", date.today().strftime("%Y-%m"))
    with db() as con:
        con.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
    flash("Transaction deleted.", "success")
    return redirect(url_for("index", month=month))

@app.post("/budget")
def set_budget():
    month = request.form.get("month", date.today().strftime("%Y-%m"))
    try:
        amount = float(request.form.get("amount","0"))
        if amount < 0: raise ValueError()
        with db() as con:
            con.execute("""INSERT INTO budgets(month,amount) VALUES(?,?)
                ON CONFLICT(month) DO UPDATE SET amount=excluded.amount""", (month, amount))
        flash("Monthly budget saved.", "success")
    except ValueError:
        flash("Enter a valid budget amount.", "error")
    return redirect(url_for("index", month=month))

@app.route("/api/summary")
def api_summary():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    with db() as con:
        income = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='Income' AND substr(txn_date,1,7)=?",(month,)).fetchone()[0]
        expense = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='Expense' AND substr(txn_date,1,7)=?",(month,)).fetchone()[0]
    return jsonify(month=month, income=income, expense=expense, balance=income-expense)

# Initialize database when the application starts
init_db()

if __name__ == "__main__":
    app.run(debug=False)
