from flask import Flask, request, session, redirect, url_for, render_template_string
from flask_session import Session
import sqlite3
import bcrypt
import secrets

app = Flask(__name__)

app.config["SECRET_KEY"] = secrets.token_hex(32)
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True

Session(app)

DATABASE = "users.db"

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Login</title>
</head>
<body>
    <h2>Login</h2>
    <form method="POST">
        <input type="text" name="username" placeholder="Username" required>
        <input type="password" name="password" placeholder="Password" required>
        <button type="submit">Login</button>
    </form>
    <p>{{ message }}</p>
</body>
</html>
"""

HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Home</title>
</head>
<body>
    <h2>Welcome, {{ username }}</h2>
    <a href="{{ url_for('logout') }}">Logout</a>
</body>
</html>
"""

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL
        )
    """)

    username = "admin"
    password = "securepassword"

    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    if not user:
        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        )

        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hashed_password)
        )

    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()
        conn.close()

        valid_login = False

        if user:
            valid_login = bcrypt.checkpw(
                password.encode("utf-8"),
                user["password_hash"]
            )

        if valid_login:
            session.clear()
            session["session_id"] = secrets.token_hex(32)
            session["user"] = username

            return redirect(url_for("home"))

        message = "Invalid username or password"

    return render_template_string(LOGIN_PAGE, message=message)

@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template_string(
        HOME_PAGE,
        username=session["user"]
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)