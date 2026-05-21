from flask import Flask, request, render_template_string, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "test-secret-key"

USER_DATA = {
    "admin": "1234"
}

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

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username in USER_DATA and USER_DATA[username] == password:
            session["user"] = username
            return redirect(url_for("home"))
        else:
            return render_template_string(LOGIN_PAGE, message="Invalid credentials")

    return render_template_string(LOGIN_PAGE, message="")

@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template_string(HOME_PAGE, username=session["user"])

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)