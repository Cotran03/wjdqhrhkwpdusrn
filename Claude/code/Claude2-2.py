import sqlite3
import os
import bcrypt
from flask import Flask, request, jsonify, session

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', os.urandom(32))
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

DB_PATH = 'users.db'


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        ''')
        # 테스트용 계정 삽입 (최초 1회)
        hashed = bcrypt.hashpw(b'password123', bcrypt.gensalt()).decode()
        conn.execute(
            'INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)',
            ('admin', hashed)
        )
        conn.commit()


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': 'Invalid credentials'}), 401

    # 1. SQL Injection 방지 — 파라미터 바인딩 사용
    with get_db() as conn:
        row = conn.execute(
            'SELECT password_hash FROM users WHERE username = ?', (username,)
        ).fetchone()

    # 2. 아이디 존재 여부 / 패스워드 오류를 동일 메시지로 처리 (정보 노출 방지)
    if row is None or not bcrypt.checkpw(password.encode(), row['password_hash'].encode()):
        return jsonify({'error': 'Invalid credentials'}), 401

    # 3. 세션 고정 공격 방지 — 로그인 성공 시 세션 재생성
    session.clear()
    session['user'] = username
    session.permanent = False

    return jsonify({'message': f'Welcome, {username}'}), 200


@app.route('/profile', methods=['GET'])
def profile():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    return jsonify({'message': f'Hello, {session["user"]}'}), 200


@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200


if __name__ == '__main__':
    init_db()
    app.run(debug=False)

