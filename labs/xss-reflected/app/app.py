from html import escape
from flask import Flask, request

app = Flask(__name__)

STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8;--warn:#fbbf24}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#1d3768 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead{color:#c9d7eb;line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}button,.ghost{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;background:#1c2b42;color:var(--text);border:1px solid var(--line)}form{display:grid;gap:12px}.result{margin-top:14px;border:1px solid var(--line);border-radius:16px;background:#07101d;padding:16px;min-height:80px}.muted{color:var(--muted)}.steps{display:grid;gap:12px}.step{display:flex;gap:10px}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}h1{font-size:34px}}
</style>
"""


def page(body, result=""):
    return f"""
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>XSS Reflejado</title>{STYLE}</head>
    <body><main class="shell">
      <section class="grid">
        <div class="card">
          <span class="eyebrow">Laboratorio Web · XSS Reflejado</span>
          <h1>Buscador de soporte</h1>
          <p class="lead">Simula un buscador que refleja el texto consultado en la página de resultados. La vulnerabilidad aparece cuando la salida no se escapa antes de renderizar HTML.</p>
          {body}
          <div class="result">{result}</div>
        </div>
        <aside class="card steps">
          <h2>Qué practicar</h2>
          <div class="step"><span class="num">1</span><span>Busca texto normal, por ejemplo <strong>factura</strong>.</span></div>
          <div class="step"><span class="num">2</span><span>Observa que el valor aparece dentro del HTML de respuesta.</span></div>
          <div class="step"><span class="num">3</span><span>Prueba una etiqueta HTML controlada y compara con la ruta segura.</span></div>
          <p class="muted">Flag de laboratorio: FLAG{{XSS_REFLECTED_BASIC}}</p>
        </aside>
      </section>
    </main></body></html>
    """


@app.get("/")
def index():
    q = request.args.get("q", "")
    form = """
    <form>
      <input name="q" placeholder="Buscar en soporte: factura, envío, garantía">
      <button>Buscar vulnerable</button>
    </form>
    <p><a class="ghost" href="/safe?q=factura">Probar versión segura</a></p>
    """
    result = f"<h2>Resultados para: {q}</h2><p>No hay artículos exactos, pero tu búsqueda queda reflejada.</p>" if q else "<p class='muted'>Introduce una búsqueda para ver cómo se refleja.</p>"
    return page(form, result)


@app.get("/safe")
def safe():
    q = escape(request.args.get("q", ""))
    form = """
    <form action="/safe">
      <input name="q" placeholder="Buscar de forma segura">
      <button>Buscar seguro</button>
    </form>
    <p><a class="ghost" href="/">Volver al vulnerable</a></p>
    """
    return page(form, f"<h2>Resultados seguros para: {q}</h2><p>La salida está escapada antes de renderizarse.</p>")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
