import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)
DB = "/tmp/vulnlab_sqli.db"


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    conn.executescript(
        """
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS products;
        CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT);
        CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, description TEXT, hidden TEXT);
        INSERT INTO users(username,password,role) VALUES
          ('admin','admin123','admin'),
          ('user1','password1','user'),
          ('user2','password2','user');
        INSERT INTO products(name,description,hidden) VALUES
          ('Keyboard','Mechanical keyboard',''),
          ('Mouse','Wireless mouse',''),
          ('Internal note','FLAG{SQLI_BASIC}','flag');
        """
    )
    conn.commit()
    conn.close()


init_db()


PAGE = """
<html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
<h1>SQL Injection Básico</h1>
<p>Rutas: <a href="/">inicio</a> · <a href="/safe">versión segura</a></p>
<h2>Login vulnerable</h2>
<form method="post" action="/login">
  <input name="username" placeholder="usuario">
  <input name="password" placeholder="password">
  <button>Entrar</button>
</form>
<h2>Búsqueda vulnerable</h2>
<form method="get" action="/search">
  <input name="q" placeholder="keyboard">
  <button>Buscar</button>
</form>
{% if result %}<pre>{{ result|safe }}</pre>{% endif %}
</body></html>
"""


@app.get("/")
def index():
    return render_template_string(PAGE)


@app.post("/login")
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    query = f"SELECT username, role FROM users WHERE username = '{username}' AND password = '{password}'"
    rows = db().execute(query).fetchall()
    if rows:
        return render_template_string(PAGE, result=f"Login correcto: {rows[0]['username']} ({rows[0]['role']})\nQuery: {query}")
    return render_template_string(PAGE, result=f"Login fallido\nQuery: {query}")


@app.get("/search")
def search():
    q = request.args.get("q", "")
    query = f"SELECT name, description, hidden FROM products WHERE name LIKE '%{q}%'"
    rows = db().execute(query).fetchall()
    result = "\n".join([f"{row['name']} | {row['description']} | {row['hidden']}" for row in rows]) or "Sin resultados"
    return render_template_string(PAGE, result=f"Query: {query}\n\n{result}")


@app.route("/safe", methods=["GET", "POST"])
def safe():
    message = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        rows = db().execute(
            "SELECT username, role FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchall()
        message = "Login seguro correcto" if rows else "Login seguro fallido"
    return render_template_string(
        """
        <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
        <h1>Versión segura</h1>
        <p>Usa consultas parametrizadas.</p>
        <form method="post"><input name="username"><input name="password"><button>Entrar</button></form>
        <pre>{{ message }}</pre><p><a href="/">volver</a></p>
        </body></html>
        """,
        message=message,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
