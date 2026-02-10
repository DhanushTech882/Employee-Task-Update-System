from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "key123"

def db():
    return sqlite3.connect("data.db")

def setup():
    con = db()
    c = con.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS employees(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS work(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_name TEXT,
        task TEXT,
        percent INTEGER,
        time_spent TEXT,
        date TEXT,
        time TEXT
    )
    """)

    con.commit()
    con.close()

setup()

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

    
        if u == "HRADMIN" and p == "admin123":
            session["role"] = "admin"
            return redirect("/admin")

        
        con = db()
        c = con.cursor()
        c.execute(
            "SELECT * FROM employees WHERE username=? AND password=?",
            (u, p)
        )
        user = c.fetchone()
        con.close()

        if user:
            session["role"] = "employee"
            session["name"] = user[1]
            return redirect("/employee")

    return render_template("login.html")


@app.route("/admin")
def admin_dashboard():
    con = db()
    c = con.cursor()

    total = c.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
    completed = c.execute(
        "SELECT COUNT(*) FROM work WHERE percent = 100"
    ).fetchone()[0]

    con.close()
    return render_template(
        "admin_dashboard.html",
        total=total,
        completed=completed
    )


@app.route("/employee")
def employee_dashboard():
    return render_template("employee_dashboard.html")


@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        con = db()
        c = con.cursor()

        c.execute(
            "INSERT INTO employees(name, username, password) VALUES (?,?,?)",
            (
                request.form["name"],
                request.form["username"],
                request.form["password"]
            )
        )

        con.commit()
        con.close()
        return redirect("/admin")

    return render_template("add_employee.html")


@app.route("/update_work", methods=["GET", "POST"])
def update_work():
    if request.method == "POST":
        now = datetime.now()

        con = db()
        c = con.cursor()

        c.execute("""
        INSERT INTO work(emp_name, task, percent, time_spent, date, time)
        VALUES (?,?,?,?,?,?)
        """, (
            session["name"],
            request.form["task"],
            request.form["percent"],
            request.form["time"],
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M")
        ))

        con.commit()
        con.close()
        return redirect("/employee")

    return render_template("update_work.html")


@app.route("/reports")
def reports():
    con = db()
    c = con.cursor()

    data = c.execute("SELECT * FROM work").fetchall()
    con.close()

    return render_template("reports.html", data=data)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
