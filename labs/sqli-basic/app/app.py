import sqlite3
from html import escape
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
        CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category TEXT, price TEXT, description TEXT, internal_note TEXT);
        INSERT INTO users(username,password,role) VALUES
          ('admin','admin123','admin'),
          ('user1','password1','user'),
          ('user2','password2','user');
        INSERT INTO products(name,category,price,description,internal_note) VALUES
          ('Keyboard Pro','Periféricos','79.90','Teclado mecánico para gaming',''),
          ('Mouse Zero','Periféricos','39.90','Ratón inalámbrico ligero',''),
          ('Monitor Blue','Pantallas','199.00','Monitor IPS 27 pulgadas',''),
          ('Internal Admin Bundle','Interno','0.00','Producto oculto para administradores','FLAG{SQLI_BASIC}');
        """
    )
    conn.commit()
    conn.close()


init_db()


STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--panel2:#16243a;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8;--ok:#34d399;--bad:#fb7185;--warn:#fbbf24}
*{box-sizing:border-box} body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 42%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}
a{color:#7dd3fc}.shell{max-width:1180px;margin:0 auto;padding:34px 24px 64px}.hero{display:grid;grid-template-columns:1.2fr .8fr;gap:22px;align-items:stretch;margin-bottom:22px}
.card{background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));border:1px solid var(--line);border-radius:24px;padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}
.eyebrow{display:inline-flex;gap:8px;align-items:center;border:1px solid #2b72a0;background:#0b3550;color:#bae6fd;border-radius:999px;padding:7px 11px;font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.05em}
h1{font-size:44px;line-height:1;margin:16px 0 10px}h2{margin:0 0 12px;font-size:24px}h3{margin:0 0 10px}.lead{color:#c9d7eb;font-size:17px;line-height:1.6}.muted{color:var(--muted)}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.stack{display:grid;gap:16px}
form{display:grid;gap:12px}label{display:grid;gap:7px;color:#c9d7eb;font-weight:700}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#08111f;color:var(--text);outline:none}input:focus{border-color:var(--brand);box-shadow:0 0 0 3px rgba(56,189,248,.18)}
button{border:0;border-radius:14px;padding:12px 16px;color:#04111d;background:linear-gradient(135deg,var(--brand),var(--brand2));font-weight:900;cursor:pointer}.ghost{display:inline-flex;align-items:center;justify-content:center;color:var(--text);background:#1c2b42;border:1px solid var(--line);text-decoration:none;border-radius:14px;padding:12px 16px;font-weight:800}
.actions{display:flex;flex-wrap:wrap;gap:10px}.pillrow{display:flex;flex-wrap:wrap;gap:8px}.pill{display:inline-flex;border-radius:999px;padding:6px 10px;background:#1f2d44;color:#cbd5e1;font-size:12px;font-weight:800}.pill.ok{background:#064e3b;color:#a7f3d0}.pill.warn{background:#713f12;color:#fde68a}
.result{white-space:pre-wrap;overflow:auto;border:1px solid var(--line);border-radius:18px;background:#07101d;color:#dbeafe;padding:16px;min-height:86px}.query{color:#fde68a}.table{width:100%;border-collapse:collapse;overflow:hidden;border-radius:16px}.table th,.table td{border-bottom:1px solid var(--line);padding:12px;text-align:left}.table th{color:#9fb1c8;background:#101b2d}.table tr:hover td{background:#13233a}
.guide{display:grid;gap:10px}.step{display:flex;gap:10px;align-items:flex-start}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;color:white;font-weight:900}.footer{margin-top:22px;color:#91a4bd;font-size:13px}
@media(max-width:900px){.hero,.grid{grid-template-columns:1fr}h1{font-size:34px}}
</style>
"""


def layout(content, result="", query="", table_rows=None):
    rows = ""
    if table_rows is not None:
        rows = "<table class='table'><thead><tr><th>Producto</th><th>Categoría</th><th>Precio</th><th>Descripción</th><th>Nota interna</th></tr></thead><tbody>"
        for row in table_rows:
            rows += (
                "<tr>"
                f"<td>{escape(str(row['name']))}</td>"
                f"<td>{escape(str(row['category']))}</td>"
                f"<td>{escape(str(row['price']))}</td>"
                f"<td>{escape(str(row['description']))}</td>"
                f"<td>{escape(str(row['internal_note']))}</td>"
                "</tr>"
            )
        rows += "</tbody></table>"

    return render_template_string(
        f"""
        <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <title>SQL Injection Básico</title>{STYLE}</head>
        <body><main class="shell">
          <section class="hero">
            <div class="card">
              <span class="eyebrow">Laboratorio Web · SQL Injection</span>
              <h1>Web Shop Vulnerable</h1>
              <p class="lead">Practica SQL Injection en un escenario con sentido: una tienda con login y catálogo de productos. El objetivo es localizar información interna que no debería aparecer en búsquedas públicas.</p>
              <div class="pillrow">
                <span class="pill ok">Usuarios: admin/admin123 · user1/password1</span>
                <span class="pill warn">Flag: producto interno oculto</span>
              </div>
            </div>
            <aside class="card guide">
              <h2>Guía de práctica</h2>
              <div class="step"><span class="num">1</span><span>Prueba el login con usuarios de demo y observa la consulta generada.</span></div>
              <div class="step"><span class="num">2</span><span>Usa la búsqueda como catálogo público: busca <strong>keyboard</strong>, <strong>mouse</strong> o <strong>monitor</strong>.</span></div>
              <div class="step"><span class="num">3</span><span>El reto es hacer que la búsqueda devuelva productos internos que deberían estar ocultos.</span></div>
              <div class="step"><span class="num">4</span><span>Compara el comportamiento con la versión segura parametrizada.</span></div>
            </aside>
          </section>
          {content}
          {"<section class='card'><h2>Resultado</h2><pre class='result'>" + escape(result) + "</pre></section>" if result else ""}
          {"<section class='card'><h2>Consulta ejecutada</h2><pre class='result query'>" + escape(query) + "</pre></section>" if query else ""}
          {"<section class='card'><h2>Productos encontrados</h2>" + rows + "</section>" if rows else ""}
          <p class="footer">Laboratorio local y autorizado. La versión vulnerable concatena entrada de usuario; la versión segura usa parámetros.</p>
        </main></body></html>
        """
    )


@app.get("/")
def index():
    content = """
    <section class="grid">
      <div class="card">
        <h2>Login vulnerable</h2>
        <p class="muted">Simula el acceso de una tienda. La consulta se construye concatenando usuario y contraseña.</p>
        <form method="post" action="/login">
          <label>Usuario<input name="username" placeholder="admin"></label>
          <label>Contraseña<input name="password" placeholder="admin123" type="password"></label>
          <button>Entrar al panel</button>
        </form>
      </div>
      <div class="card">
        <h2>Búsqueda de catálogo vulnerable</h2>
        <p class="muted">Busca productos publicados. El fallo está en que el filtro SQL también puede revelar filas internas.</p>
        <form method="get" action="/search">
          <label>Texto de búsqueda<input name="q" placeholder="keyboard"></label>
          <button>Buscar productos</button>
        </form>
        <div class="actions"><a class="ghost" href="/safe">Ver versión segura</a><a class="ghost" href="/search?q=keyboard">Ejemplo: keyboard</a></div>
      </div>
    </section>
    """
    return layout(content)


@app.post("/login")
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    query = f"SELECT username, role FROM users WHERE username = '{username}' AND password = '{password}'"
    rows = db().execute(query).fetchall()
    result = f"Login correcto: {rows[0]['username']} ({rows[0]['role']})" if rows else "Login fallido"
    return layout(index_content(), result=result, query=query)


def index_content():
    return """
    <section class="grid">
      <div class="card"><h2>Login vulnerable</h2><form method="post" action="/login"><label>Usuario<input name="username"></label><label>Contraseña<input name="password" type="password"></label><button>Entrar</button></form></div>
      <div class="card"><h2>Búsqueda de catálogo vulnerable</h2><form method="get" action="/search"><label>Texto de búsqueda<input name="q" placeholder="keyboard"></label><button>Buscar productos</button></form><div class="actions"><a class="ghost" href="/safe">Ver versión segura</a></div></div>
    </section>
    """


@app.get("/search")
def search():
    q = request.args.get("q", "")
    query = f"SELECT name, category, price, description, internal_note FROM products WHERE internal_note = '' AND name LIKE '%{q}%'"
    rows = db().execute(query).fetchall()
    result = f"{len(rows)} producto(s) encontrados. La búsqueda representa un catálogo público; la meta es romper ese filtro y revelar filas internas."
    return layout(index_content(), result=result, query=query, table_rows=rows)


@app.route("/safe", methods=["GET", "POST"])
def safe():
    message = ""
    rows = []
    query = "SELECT name, category, price, description, internal_note FROM products WHERE internal_note = '' AND name LIKE ?"
    if request.method == "POST":
        q = request.form.get("q", "")
        rows = db().execute(query, (f"%{q}%",)).fetchall()
        message = f"{len(rows)} producto(s) públicos encontrados con consulta parametrizada."
    content = """
    <section class="card">
      <span class="eyebrow">Versión segura</span>
      <h2>Búsqueda parametrizada</h2>
      <p class="muted">Aquí el texto del usuario viaja como dato, no como parte del SQL. Los productos internos no se filtran aunque la entrada contenga comillas o operadores.</p>
      <form method="post">
        <label>Texto de búsqueda<input name="q" placeholder="keyboard"></label>
        <button>Buscar de forma segura</button>
      </form>
      <div class="actions"><a class="ghost" href="/">Volver al vulnerable</a></div>
    </section>
    """
    return layout(content, result=message, query=query if message else "", table_rows=rows if rows else None)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
