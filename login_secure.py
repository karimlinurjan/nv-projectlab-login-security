import sqlite3
from flask import Flask, request, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["100 per day"],
    storage_uri="memory://"
)


def init_db():
    conn = sqlite3.connect('secure.db')
    c = conn.cursor()
    c.execute('DROP TABLE IF EXISTS users')
    c.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT)')

    admin_hash = generate_password_hash('SuperSecret123')
    nurcan_hash = generate_password_hash('qwerty2026')

    c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('admin', admin_hash))
    c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('nurcan', nurcan_hash))
    conn.commit()
    conn.close()


LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head><title>NV ProjectLab - Secure Login</title></head>
<body style="font-family: Arial; margin: 50px;">
    <h2>Sistemə giriş (Secure Version)</h2>
    <form method="POST">
        İstifadəçi adı: <input type="text" name="username" required><br><br>
        Şifrə: <input type="password" name="password" required><br><br>
        <input type="submit" value="Daxil ol">
    </form>
    <p style="color: red;">{{ message }}</p>
</body>
</html>
"""


@app.route('/', methods=['GET', 'POST'])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    message = ""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        conn = sqlite3.connect('secure.db')
        c = conn.cursor()

        try:
            c.execute("SELECT username, password_hash FROM users WHERE username = ?", (username,))
            user = c.fetchone()

            if user and check_password_hash(user[1], password):
                return f"<h2 style='color:green;'>Xoş gəlmisiniz, {user[0]}! Təhlükəsiz giriş tamamlandı.</h2>"
            else:
                message = f"Yanlış istifadəçi adı və ya şifrə (daxil edilən ad: {username})"
        except Exception:
            message = "Daxili server xətası baş verdi. Daha sonra yenidən cəhd edin."
        finally:
            conn.close()

    return render_template_string(LOGIN_HTML, message=message)


@app.errorhandler(429)
def ratelimit_handler(e):
    return "<h3 style='color:red;'>Çox sayda uğursuz cəhd. Zəhmət olmasa 1 dəqiqə gözləyin.</h3>", 429


if __name__ == '__main__':
    init_db()
    app.run(debug=False, port=5001)