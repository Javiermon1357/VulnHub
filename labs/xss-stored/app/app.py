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


def render(comments, safe=False):
    rendered = ""
    for comment in comments:
      author = escape(comment["author"]) if safe else comment["author"]
      body = escape(comment["body"]) if safe else comment["body"]
      rendered += f"<article><strong>{author}</strong><p>{body}</p></article>"
    return f"""
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>XSS Almacenado</h1>
    <p>Flag: FLAG{{XSS_STORED_BASIC}}</p>
    <p><a href="/">vulnerable</a> · <a href="/safe">seguro</a></p>
    <form method="post" action="/comment">
      <input name="author" placeholder="autor">
      <textarea name="body" placeholder="comentario"></textarea>
      <button>Guardar</button>
    </form>
    {rendered}
    </body></html>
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
