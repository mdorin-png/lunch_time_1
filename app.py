from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DATABASE = "lunch.db"

LUNCH_TIMES = [
    "11:30", "11:45", "12:00", "12:15", "12:30",
    "12:45", "13:00", "13:15", "13:30", "13:45",
    "14:00", "14:15", "14:30"
]

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lunch_bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            lunch_date TEXT NOT NULL,
            lunch_time TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(lunch_date, lunch_time)
        )
    """)
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    selected_date = (
        request.form.get("lunch_date")
        or request.args.get("lunch_date")
        or date.today().isoformat()
    )

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        lunch_time = request.form.get("lunch_time", "").strip()

        if not name:
            flash("Please enter your name.", "error")
        elif selected_date < date.today().isoformat():
            flash("Please choose today or a future date.", "error")
        elif lunch_time not in LUNCH_TIMES:
            flash("Please choose a valid lunch time.", "error")
        else:
            conn = get_db()
            try:
                conn.execute(
                    "INSERT INTO lunch_bookings (name, lunch_date, lunch_time) VALUES (?, ?, ?)",
                    (name, selected_date, lunch_time),
                )
                conn.commit()
                flash(f"Lunch reserved for {name} at {lunch_time}.", "success")
                return redirect(url_for("index", lunch_date=selected_date))
            except sqlite3.IntegrityError:
                flash("That lunch time is already taken. Please choose another time.", "error")
            finally:
                conn.close()

    conn = get_db()
    rows = conn.execute(
        "SELECT lunch_time, name FROM lunch_bookings WHERE lunch_date = ? ORDER BY lunch_time",
        (selected_date,),
    ).fetchall()
    conn.close()

    booked = {row["lunch_time"]: row["name"] for row in rows}
    return render_template(
        "index.html",
        lunch_date=selected_date,
        lunch_times=LUNCH_TIMES,
        booked=booked,
    )

@app.route("/bookings")
def bookings():
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT id, name, lunch_date, lunch_time, created_at
            FROM lunch_bookings
            ORDER BY lunch_date DESC, lunch_time ASC
        """).fetchall()
    finally:
        conn.close()

    return render_template("bookings.html", bookings=rows)

@app.route("/cancel/<int:booking_id>", methods=["POST"])
def cancel(booking_id):
    conn = get_db()
    try:
        conn.execute("DELETE FROM lunch_bookings WHERE id = ?", (booking_id,))
        conn.commit()
    finally:
        conn.close()

    flash("Lunch booking cancelled.", "success")
    return redirect(url_for("bookings"))

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
