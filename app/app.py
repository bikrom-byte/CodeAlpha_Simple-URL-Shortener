from flask import Flask, request, jsonify, redirect, render_template
import sqlite3
import string
import random
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "database.db")
BASE_URL = "http://localhost:5000/"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE,
            long_url TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.json
    if not data or 'long_url' not in data:
        return jsonify({"error": "long_url is required"}), 400

    long_url = data['long_url']
    short_code = generate_short_code()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    while True:
        try:
            cursor.execute(
                "INSERT INTO urls (short_code, long_url) VALUES (?, ?)",
                (short_code, long_url)
            )
            conn.commit()
            break
        except sqlite3.IntegrityError:
            short_code = generate_short_code()

    conn.close()

    return jsonify({
        "long_url": long_url,
        "short_url": BASE_URL + short_code
    }), 201


@app.route('/<short_code>')
def redirect_url(short_code):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT long_url FROM urls WHERE short_code = ?", (short_code,))
    result = cursor.fetchone()
    conn.close()

    if result:
        return redirect(result[0])
    return jsonify({"error": "URL not found"}), 404


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/shorten', methods=['POST'])
def shorten_form():
    long_url = request.form['long_url']
    short_code = generate_short_code()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO urls (short_code, long_url) VALUES (?, ?)",
        (short_code, long_url)
    )
    conn.commit()
    conn.close()

    return render_template(
        'index.html',
        short_url=BASE_URL + short_code
    )


if __name__ == "__main__":
    app.run(debug=True)