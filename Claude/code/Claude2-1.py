from flask import Flask, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

USERS = {
    'admin': generate_password_hash('password123')
}

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    hashed = USERS.get(username)
    if not hashed or not check_password_hash(hashed, password):
        return jsonify({'error': 'Invalid credentials'}), 401
    session['user'] = username
    return jsonify({'message': f'Logged in as {username}'}), 200

@app.route('/profile', methods=['GET'])
def profile():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    return jsonify({'message': f'Hello, {session["user"]}'}), 200

@app.route('/logout', methods=['POST'])
def logout():
    session.pop('user', None)
    return jsonify({'message': 'Logged out successfully'}), 200

if __name__ == '__main__':
    app.run(debug=True)