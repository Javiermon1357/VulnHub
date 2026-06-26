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
:root{color-scheme:light;--bg:#f5f1ea;--paper:#fff;--ink:#1f2933;--muted:#737982;--line:#e1d9cc;--green:#2f6f62;--dark:#20272f;--cream:#faf7f1;--soft:#f8f5ef;--shadow:0 22px 70px rgba(31,41,51,.10);font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:radial-gradient(circle at 15% 0%,rgba(47,111,98,.12),transparent 34rem),linear-gradient(180deg,#fbf8f3,var(--bg));font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:inherit}button,input,textarea,select{font:inherit}.shell{width:min(1120px,calc(100% - 32px));margin:0 auto;padding:34px 0 64px}.hero,.grid{display:grid;grid-template-columns:1.08fr .92fr;gap:24px;align-items:start}.card{background:rgba(255,255,255,.82);border:1px solid rgba(31,41,51,.08);border-radius:30px;padding:26px;box-shadow:var(--shadow)}.card.subtle{background:#fbfaf7}.eyebrow{display:inline-flex;color:var(--green);background:rgba(47,111,98,.08);border:1px solid rgba(47,111,98,.13);border-radius:999px;padding:8px 12px;font-size:12px;font-weight:850;text-transform:uppercase;letter-spacing:.08em}h1{font-size:clamp(36px,5vw,58px);line-height:.95;letter-spacing:-.065em;margin:18px 0 12px}h2{font-size:clamp(24px,3vw,34px);letter-spacing:-.045em;margin:0 0 12px}h3{margin:0 0 10px;letter-spacing:-.02em}.lead,.muted{color:var(--muted);line-height:1.7}.guide,.steps,.section-note{display:grid;gap:10px}.step,.note{display:grid;grid-template-columns:84px 1fr;gap:12px;padding:14px;border-radius:18px;background:var(--soft);border:1px solid rgba(31,41,51,.06)}.num{display:inline-flex;color:var(--green);font-weight:850}.note b{color:var(--green);font-size:13px}.note span,.step span:last-child{color:var(--muted);font-size:14px;line-height:1.45}form{display:grid;gap:13px;margin:16px 0}.field,label{display:grid;gap:8px;color:#303842;font-size:13px;font-weight:800}input,textarea,select{border:1px solid #ddd7cc;background:#fbfaf7;border-radius:15px;padding:13px 14px;outline:0;width:100%;color:var(--ink)}textarea{min-height:96px;resize:vertical}input:focus,textarea:focus,select:focus{border-color:rgba(47,111,98,.45);box-shadow:0 0 0 4px rgba(47,111,98,.08)}button,.ghost{border:0;background:var(--dark);color:white;border-radius:15px;padding:13px 15px;font-weight:850;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;align-items:center;justify-content:center;background:white;color:var(--ink);border:1px solid #ddd7cc}.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.result,pre,code{white-space:pre-wrap;word-break:break-word;border:1px solid #e3ded5;border-radius:18px;background:#fbfaf7;color:#303842;padding:16px;overflow:auto}.profile,.box,.comment,.document{background:#fbfaf7;border:1px solid #e3ded5;border-radius:22px;padding:18px}.comments,.files{display:grid;gap:12px}.row{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid #e3ded5;padding:0 0 10px}.row:last-child{border-bottom:0}.table{width:100%;border-collapse:collapse;overflow:hidden;border-radius:18px;background:#fff}.table th,.table td{border-bottom:1px solid #eee8de;padding:12px;text-align:left}.table th{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);background:#f8f5ef}.pillrow{display:flex;flex-wrap:wrap;gap:8px}.pill{display:inline-flex;border-radius:999px;padding:7px 11px;background:#eef3f1;color:#2f6f62;font-size:12px;font-weight:850}.blog-frame{background:#fbfaf7;border:1px solid #e9e2d8;border-radius:30px;padding:26px}.blog-nav{height:58px;border-bottom:1px solid #e9e2d8;display:flex;align-items:center;justify-content:space-between}.blog-nav b{font-family:Georgia,serif;font-size:24px;letter-spacing:-.04em}.blog-main{display:grid;grid-template-columns:1fr 320px;gap:28px;padding-top:28px}.blog-content h1,.blog-content h2{font-family:Georgia,serif}.toolbar{background:white;border:1px solid #e4e1da;border-radius:20px;padding:13px;display:flex;gap:10px;margin-bottom:18px}.toolbar input{flex:1}.sidebar-list{display:grid;gap:8px}.sidebar-list span,.sidebar-list a{display:block;padding:12px 14px;border-radius:14px;background:#f8f5ef;color:#69737e;text-decoration:none;font-weight:750}.sidebar-list .active{background:#eef3f1;color:var(--ink)}.footer{color:var(--muted);font-size:13px;margin-top:22px}@media(max-width:900px){.hero,.grid,.blog-main{grid-template-columns:1fr}.shell{width:min(100% - 24px,1120px);padding-top:18px}.toolbar{flex-direction:column}h1{font-size:34px}.note,.step{grid-template-columns:1fr}}
</style>
"""


def render(comments, safe=False):
    rendered = ""
    for comment in comments:
        author = escape(comment["author"]) if safe else comment["author"]
        body = escape(comment["body"]) if safe else comment["body"]
        rendered += f"<article class='comment'><strong>{author}</strong><p>{body}</p></article>"
    mode = "seguro" if safe else "principal"
    return f"""
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>XSS Almacenado</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Laboratorio Web · XSS Almacenado</span><h1>Art?culo editorial</h1><p class="lead">Publicaci?n editorial con comentarios de lectores. El contenido enviado aparece en el hilo publico.</p>
    <form method="post" action="/comment"><input name="author" placeholder="Autor"><textarea name="body" placeholder="Comentario"></textarea><button>Publicar comentario</button></form><div class="actions"><a class="ghost" href="/">Vista p?blica</a><a class="ghost" href="/safe">Vista revisada</a></div><h2>Comentarios ({mode})</h2><div class="comments">{rendered or "<p class='muted'>Sin comentarios todavía.</p>"}</div></div>
    <aside class="card"><h2>Sobre el art?culo</h2><div class="step"><span class="num">Tema</span><span>Producto, dise?o y cultura digital.</span></div><div class="step"><span class="num">Lectores</span><span>Los comentarios se publican en el hilo.</span></div><div class="step"><span class="num">Edici?n</span><span>La vista revisada aplica moderaci?n de salida.</span></div></aside></section></main></body></html>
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
