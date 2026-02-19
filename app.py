from flask import Flask, request, redirect, jsonify, render_template
import sqlite3
import string
import random
import os

app = Flask(__name__)

DATABASE = "urls.db"

# Create database table if not exists
def init_db():
    conn = sqlite3.connect(DATABASE)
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

# Generate random short code
def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

# Home page with form
@app.route('/')
def home():
    return render_template("index.html")

# Shorten URL
@app.route('/shorten', methods=['POST'])
def shorten_url():
    long_url = request.form.get("url")

    if not long_url:
        return "No URL provided", 400

    short_code = generate_short_code()

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO urls (short_code, long_url) VALUES (?, ?)", 
                   (short_code, long_url))
    conn.commit()
    conn.close()

    return f"Short URL: {request.host_url}{short_code}"

# Redirect
@app.route('/<short_code>')
def redirect_url(short_code):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT long_url FROM urls WHERE short_code = ?", (short_code,))
    result = cursor.fetchone()
    conn.close()

    if result:
        return redirect(result[0])
    else:
        return "URL not found", 404

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
