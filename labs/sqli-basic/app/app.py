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
:root{color-scheme:light;--bg:#f5f1ea;--paper:#fff;--ink:#1f2933;--muted:#737982;--line:#e1d9cc;--green:#2f6f62;--dark:#20272f;--cream:#faf7f1;--soft:#f8f5ef;--shadow:0 22px 70px rgba(31,41,51,.10);font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:radial-gradient(circle at 15% 0%,rgba(47,111,98,.12),transparent 34rem),linear-gradient(180deg,#fbf8f3,var(--bg));font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:inherit}button,input,textarea,select{font:inherit}.shell{width:min(1120px,calc(100% - 32px));margin:0 auto;padding:34px 0 64px}.hero,.grid{display:grid;grid-template-columns:1.08fr .92fr;gap:24px;align-items:start}.card{background:rgba(255,255,255,.82);border:1px solid rgba(31,41,51,.08);border-radius:30px;padding:26px;box-shadow:var(--shadow)}.card.subtle{background:#fbfaf7}.eyebrow{display:inline-flex;color:var(--green);background:rgba(47,111,98,.08);border:1px solid rgba(47,111,98,.13);border-radius:999px;padding:8px 12px;font-size:12px;font-weight:850;text-transform:uppercase;letter-spacing:.08em}h1{font-size:clamp(36px,5vw,58px);line-height:.95;letter-spacing:-.065em;margin:18px 0 12px}h2{font-size:clamp(24px,3vw,34px);letter-spacing:-.045em;margin:0 0 12px}h3{margin:0 0 10px;letter-spacing:-.02em}.lead,.muted{color:var(--muted);line-height:1.7}.guide,.steps,.section-note{display:grid;gap:10px}.step,.note{display:grid;grid-template-columns:84px 1fr;gap:12px;padding:14px;border-radius:18px;background:var(--soft);border:1px solid rgba(31,41,51,.06)}.num{display:inline-flex;color:var(--green);font-weight:850}.note b{color:var(--green);font-size:13px}.note span,.step span:last-child{color:var(--muted);font-size:14px;line-height:1.45}form{display:grid;gap:13px;margin:16px 0}.field,label{display:grid;gap:8px;color:#303842;font-size:13px;font-weight:800}input,textarea,select{border:1px solid #ddd7cc;background:#fbfaf7;border-radius:15px;padding:13px 14px;outline:0;width:100%;color:var(--ink)}textarea{min-height:96px;resize:vertical}input:focus,textarea:focus,select:focus{border-color:rgba(47,111,98,.45);box-shadow:0 0 0 4px rgba(47,111,98,.08)}button,.ghost{border:0;background:var(--dark);color:white;border-radius:15px;padding:13px 15px;font-weight:850;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;align-items:center;justify-content:center;background:white;color:var(--ink);border:1px solid #ddd7cc}.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.result,pre,code{white-space:pre-wrap;word-break:break-word;border:1px solid #e3ded5;border-radius:18px;background:#fbfaf7;color:#303842;padding:16px;overflow:auto}.profile,.box,.comment,.document{background:#fbfaf7;border:1px solid #e3ded5;border-radius:22px;padding:18px}.comments,.files{display:grid;gap:12px}.row{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid #e3ded5;padding:0 0 10px}.row:last-child{border-bottom:0}.table{width:100%;border-collapse:collapse;overflow:hidden;border-radius:18px;background:#fff}.table th,.table td{border-bottom:1px solid #eee8de;padding:12px;text-align:left}.table th{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);background:#f8f5ef}.pillrow{display:flex;flex-wrap:wrap;gap:8px}.pill{display:inline-flex;border-radius:999px;padding:7px 11px;background:#eef3f1;color:#2f6f62;font-size:12px;font-weight:850}.blog-frame{background:#fbfaf7;border:1px solid #e9e2d8;border-radius:30px;padding:26px}.blog-nav{height:58px;border-bottom:1px solid #e9e2d8;display:flex;align-items:center;justify-content:space-between}.blog-nav b{font-family:Georgia,serif;font-size:24px;letter-spacing:-.04em}.blog-main{display:grid;grid-template-columns:1fr 320px;gap:28px;padding-top:28px}.blog-content h1,.blog-content h2{font-family:Georgia,serif}.toolbar{background:white;border:1px solid #e4e1da;border-radius:20px;padding:13px;display:flex;gap:10px;margin-bottom:18px}.toolbar input{flex:1}.sidebar-list{display:grid;gap:8px}.sidebar-list span,.sidebar-list a{display:block;padding:12px 14px;border-radius:14px;background:#f8f5ef;color:#69737e;text-decoration:none;font-weight:750}.sidebar-list .active{background:#eef3f1;color:var(--ink)}.footer{color:var(--muted);font-size:13px;margin-top:22px}@media(max-width:900px){.hero,.grid,.blog-main{grid-template-columns:1fr}.shell{width:min(100% - 24px,1120px);padding-top:18px}.toolbar{flex-direction:column}h1{font-size:34px}.note,.step{grid-template-columns:1fr}}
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
              <h1>Northwind Client Portal</h1>
              <p class="lead">Portal privado para clientes B2B con acceso a pedidos, facturas y catalogo comercial.</p>
              <div class="pillrow">
                <span class="pill">Acceso de clientes</span>
                <span class="pill">Catalogo comercial</span>
              </div>
            </div>
            <aside class="card guide"><h2>Estado del servicio</h2><div class="step"><span class="num">Login</span><span>Acceso para clientes y personal interno.</span></div><div class="step"><span class="num">Stock</span><span>Catalogo comercial de productos publicados.</span></div><div class="step"><span class="num">Panel</span><span>Vista revisada disponible para validacion interna.</span></div></aside>
          </section>
          {content}
          {"<section class='card'><h2>Resultado</h2><pre class='result'>" + escape(result) + "</pre></section>" if result else ""}
          {"<section class='card'><h2>Productos encontrados</h2>" + rows + "</section>" if rows else ""}
          <p class="footer">Laboratorio local y autorizado. La versión principal concatena entrada de usuario; la versión segura usa parámetros.</p>
        </main></body></html>
        """
    )


@app.get("/")
def index():
    content = """
    <section class="grid">
      <div class="card">
        <h2>Acceso de cliente</h2>
        <p class="muted">Simula el acceso de una tienda. La consulta se construye concatenando usuario y contraseña.</p>
        <form method="post" action="/login">
          <label>Usuario<input name="username" placeholder="admin"></label>
          <label>Contraseña<input name="password" placeholder="admin123" type="password"></label>
          <button>Entrar al panel</button>
        </form>
      </div>
      <div class="card">
        <h2>Búsqueda de catálogo principal</h2>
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
      <div class="card"><h2>Acceso de cliente</h2><form method="post" action="/login"><label>Usuario<input name="username"></label><label>Contraseña<input name="password" type="password"></label><button>Entrar</button></form></div>
      <div class="card"><h2>Búsqueda de catálogo principal</h2><form method="get" action="/search"><label>Texto de búsqueda<input name="q" placeholder="keyboard"></label><button>Buscar productos</button></form><div class="actions"><a class="ghost" href="/safe">Ver versión segura</a></div></div>
    </section>
    """


@app.get("/search")
def search():
    q = request.args.get("q", "")
    query = f"SELECT name, category, price, description, internal_note FROM products WHERE internal_note = '' AND name LIKE '%{q}%'"
    rows = db().execute(query).fetchall()
    result = f"{len(rows)} producto(s) encontrados en el catalogo."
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
        <button>Buscar</button>
      </form>
      <div class="actions"><a class="ghost" href="/">Volver</a></div>
    </section>
    """
    return layout(content, result=message, query=query if message else "", table_rows=rows if rows else None)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
