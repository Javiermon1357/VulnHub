import sqlite3
from html import escape
from flask import Flask, request, redirect

app = Flask(__name__)
DB = "/tmp/vulnlab_xss_stored.db"


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


conn = db()
conn.execute("CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY, author TEXT, body TEXT)")
conn.commit()
conn.close()

STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1120px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}form{display:grid;gap:12px}input,textarea{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}textarea{min-height:110px}button,.ghost{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;background:#1c2b42;color:var(--text);border:1px solid var(--line)}.comments{display:grid;gap:12px;margin-top:16px}.comment{border:1px solid var(--line);border-radius:18px;background:#07101d;padding:16px}.actions{display:flex;gap:10px;flex-wrap:wrap}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
</style>
"""


def render(comments, safe=False):
    rendered = ""
    for comment in comments:
        author = escape(comment["author"]) if safe else comment["author"]
        body = escape(comment["body"]) if safe else comment["body"]
        rendered += f"<article class='comment'><strong>{author}</strong><p>{body}</p></article>"
    mode = "seguro" if safe else "vulnerable"
    return f"""
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>XSS Almacenado</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Laboratorio Web · XSS Almacenado</span><h1>Muro de comentarios</h1><p class="lead">Los comentarios quedan guardados en SQLite. En la vista vulnerable se renderizan sin escapar; en la segura se codifica la salida.</p>
    <form method="post" action="/comment"><input name="author" placeholder="Autor"><textarea name="body" placeholder="Comentario"></textarea><button>Publicar comentario</button></form><div class="actions"><a class="ghost" href="/">Vista vulnerable</a><a class="ghost" href="/safe">Vista segura</a></div><h2>Comentarios ({mode})</h2><div class="comments">{rendered or "<p class='muted'>Sin comentarios todavía.</p>"}</div></div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>Publica texto normal y recarga.</span></div><div class="step"><span class="num">2</span><span>Prueba HTML controlado y observa que queda persistido.</span></div><div class="step"><span class="num">3</span><span>Compara la misma entrada en la vista segura.</span></div><p class="muted">Flag: FLAG{{XSS_STORED_BASIC}}</p></aside></section></main></body></html>
    """


@app.get("/")
def index():
    comments = db().execute("SELECT author, body FROM comments ORDER BY id DESC").fetchall()
    return render(comments, safe=False)


@app.get("/safe")
def safe():
    comments = db().execute("SELECT author, body FROM comments ORDER BY id DESC").fetchall()
    return render(comments, safe=True)


@app.post("/comment")
def comment():
    conn = db()
    conn.execute("INSERT INTO comments(author, body) VALUES (?, ?)", (request.form.get("author", "anon"), request.form.get("body", "")))
    conn.commit()
    conn.close()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
