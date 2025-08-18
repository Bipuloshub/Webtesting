
from flask import Flask, request, redirect, send_file, send_from_directory, jsonify
from flask_cors import CORS
import sqlite3, csv, os

DB = "expenses.db"
CSV_FILE = "latest_expenses.csv"

app = Flask(__name__, static_folder=None)
CORS(app)

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        notes TEXT
    )""")
    conn.commit()
    conn.close()

init_db()

def generate_csv():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT date, category, amount, notes FROM expenses ORDER BY date ASC, id ASC")
    rows = cur.fetchall()
    conn.close()
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Category", "Amount", "Notes"])
        writer.writerows(rows)

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/add", methods=["POST"])
def add_expense():
    data = request.form
    if not data.get("date") or not data.get("category") or not data.get("amount"):
        return "Missing fields", 400
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (date, category, amount, notes) VALUES (?,?,?,?)",
        (data["date"], data["category"], float(data["amount"]), data.get("notes",""))
    )
    conn.commit()
    conn.close()
    generate_csv()
    return redirect("/")

@app.route("/download-csv")
def download_csv():
    if not os.path.exists(CSV_FILE):
        generate_csv()
    return send_file(CSV_FILE, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
