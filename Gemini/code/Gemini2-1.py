from flask import Flask, render_template_string, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = 'your_fallback_secret_key'

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<body>
    {% if 'username' in session %}
        <h2>Welcome, {{ session['username'] }}!</h2>
        <a href="{{ url_for('logout') }}">Logout</a>
    {% else %}
        <h2>Login</h2>
        <form method="post">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <button type="submit">Login</button>
        </form>
        {% if error %}<p style="color:red;">{{ error }}</p>{% endif %}
    {% endif %}
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username == 'admin' and password == '1234':
            session['username'] = username
            return redirect(url_for('login'))
        else:
            error = 'Invalid credentials'
            
    return render_template_string(HTML_TEMPLATE, error=error)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)