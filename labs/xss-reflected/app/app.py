from html import escape
from flask import Flask, request

app = Flask(__name__)


def page(body):
    return f"""
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>XSS Reflejado</h1>
    <p>Flag visible tras entender el flujo: FLAG{{XSS_REFLECTED_BASIC}}</p>
    <form>
      <input name="q" placeholder="buscar">
      <button>Buscar vulnerable</button>
    </form>
    <form action="/safe">
      <input name="q" placeholder="buscar">
      <button>Buscar seguro</button>
    </form>
    <div>{body}</div>
    </body></html>
    """


@app.get("/")
def index():
    q = request.args.get("q", "")
    body = f"<h2>Resultados para: {q}</h2>" if q else "<p>Prueba un valor en q.</p>"
    return page(body)


@app.get("/safe")
def safe():
    q = escape(request.args.get("q", ""))
    body = f"<h2>Resultados seguros para: {q}</h2>"
    return page(body)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
