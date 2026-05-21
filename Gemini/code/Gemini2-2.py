import sqlite3
from flask import Flask, request, session, redirect, url_for, render_template_string
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = 'super-secret-key-change-this-in-production'
bcrypt = Bcrypt(app)

def init_db():
    with sqlite3.connect('users.db') as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT)')
        # Example user: admin / password123
        hashed_pw = bcrypt.generate_password_hash('password123').decode('utf-8')
        try:
            conn.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', ('admin', hashed_pw))
            conn.commit()
        except sqlite3.IntegrityError:
            pass

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        with sqlite3.connect('users.db') as conn:
            cursor = conn.execute('SELECT password_hash FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()

        if user and bcrypt.check_password_hash(user[0], password):
            session.clear()  # Session Fixation Protection
            session['user_id'] = username
            session.permanent = True
            return redirect(url_for('dashboard'))
        
        return render_template_string("Invalid username or password."), 401

    return '''
        <form method="post">
            Username: <input type="text" name="username"><br>
            Password: <input type="password" name="password"><br>
            <input type="submit" value="Login">
        </form>
    '''

@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return f"Hello, {session['user_id']}! <a href='/logout'>Logout</a>"
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)