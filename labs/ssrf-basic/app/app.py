from html import escape
from urllib.parse import urlparse
import requests
from flask import Flask, request

app = Flask(__name__)

STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}form{display:grid;gap:12px}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}button,.ghost{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;background:#1c2b42;color:var(--text);border:1px solid var(--line)}pre{white-space:pre-wrap;border:1px solid var(--line);border-radius:18px;background:#07101d;padding:16px;overflow:auto}.actions{display:flex;gap:10px;flex-wrap:wrap}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
</style>
"""


def layout(result=""):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SSRF Básico</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">SSRF · Servicio interno</span><h1>Vista previa de URLs</h1><p class="lead">La web descarga una URL indicada por el usuario. El objetivo es entender cómo el servidor puede alcanzar servicios internos de Docker que no están expuestos al host.</p>
    <form action="/fetch"><input name="url" placeholder="http://internal-service:9000/secret"><button>Consultar vulnerable</button></form><div class="actions"><a class="ghost" href="/fetch?url=http://internal-service:9000/secret">Probar objetivo interno</a><a class="ghost" href="/safe-fetch?url=http://internal-service:9000/secret">Versión segura</a></div>{result}</div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>El servicio público se llama <code>web</code>.</span></div><div class="step"><span class="num">2</span><span>Docker permite resolver <code>internal-service</code> desde la red interna.</span></div><div class="step"><span class="num">3</span><span>El endpoint objetivo es <code>/secret</code>.</span></div></aside></section></main></body></html>"""


@app.get("/")
def index():
    return layout()


@app.get("/fetch")
def fetch():
    url = request.args.get("url", "")
    try:
        response = requests.get(url, timeout=2)
        result = f"<h2>Respuesta</h2><pre>URL: {escape(url)}\nHTTP {response.status_code}\n\n{escape(response.text[:2000])}</pre>"
        return layout(result)
    except Exception as error:
        return layout(f"<h2>Error</h2><pre>{escape(str(error))}</pre>"), 400


@app.get("/safe-fetch")
def safe_fetch():
    url = request.args.get("url", "")
    host = urlparse(url).hostname or ""
    if host not in {"public.example"}:
        return layout("<h2>Bloqueado</h2><pre>Destino no permitido por allowlist.</pre>"), 403
    return layout("<h2>Seguro</h2><pre>Allowlist aplicada. No se consultan servicios internos.</pre>")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
