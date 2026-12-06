import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    c.execute('DROP TABLE IF EXISTS users')
    c.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
    c.execute("INSERT INTO users (username, password) VALUES ('admin', 'SuperSecret123')")
    c.execute("INSERT INTO users (username, password) VALUES ('nurcan', 'qwerty2026')")
    conn.commit()
    conn.close()


LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head><title>NV ProjectLab - Vulnerable Login</title></head>
<body style="font-family: Arial; margin: 50px;">
    <h2>Sistemə giriş (Vulnerable Version)</h2>
    <form method="POST">
        İstifadəçi adı: <input type="text" name="username"><br><br>
        Şifrə: <input type="password" name="password"><br><br>
        <input type="submit" value="Daxil ol">
    </form>
    <p style="color: red;">{{ message | safe }}</p>
</body>
</html>
"""


@app.route('/', methods=['GET', 'POST'])
def login():
    message = ""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        conn = sqlite3.connect('vulnerable.db')
        c = conn.cursor()

        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

        try:
            c.execute(query)
            user = c.fetchone()
            if user:
                return f"<h2 style='color:green;'>Xoş gəlmisiniz, {user[1]}! Sistemə giriş uğurla tamamlandı.</h2>"
            else:
                message = f"Giriş xətası! '{username}' istifadəçisi tapılmadı və ya şifrə yanlışdır."
        except Exception as e:
            message = f"Verilənlər bazası xətası: {e}"
        finally:
            conn.close()

    return render_template_string(LOGIN_HTML, message=message)


if __name__ == '__main__':
    init_db()
    app.run(debug=False, port=5000)