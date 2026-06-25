import os
from html import escape
from flask import Flask, request

app = Flask(__name__)
BASE = "/app/files"

os.makedirs(BASE, exist_ok=True)
open(os.path.join(BASE, "welcome.txt"), "w", encoding="utf-8").write("Bienvenido al lector de documentos.\n")
open(os.path.join(BASE, "policy.txt"), "w", encoding="utf-8").write("Política pública de la empresa ficticia.\n")
open("/app/fake_passwd.txt", "w", encoding="utf-8").write("root:x:0:0:root:/root:/bin/bash\nctf:x:1000:1000:FLAG{LFI_BASIC}:/home/ctf:/bin/sh\n")

STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}form{display:grid;gap:12px}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}button,.ghost{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;background:#1c2b42;color:var(--text);border:1px solid var(--line)}pre{white-space:pre-wrap;border:1px solid var(--line);border-radius:18px;background:#07101d;padding:16px;overflow:auto}.actions{display:flex;gap:10px;flex-wrap:wrap}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
</style>
"""


def layout(content):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LFI Básico</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Lectura de archivos · Path Traversal</span><h1>Centro de documentos</h1><p class="lead">La app debería leer solo documentos públicos. El fallo aparece cuando la ruta se concatena sin normalizar ni validar.</p>{content}</div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>Lee <code>welcome.txt</code> o <code>policy.txt</code>.</span></div><div class="step"><span class="num">2</span><span>Piensa cómo salir de <code>/app/files</code>.</span></div><div class="step"><span class="num">3</span><span>El archivo sensible es falso y vive dentro del contenedor, no en el host.</span></div></aside></section></main></body></html>"""


@app.get("/")
def index():
    filename = request.args.get("file", "welcome.txt")
    try:
        content = open(os.path.join(BASE, filename), encoding="utf-8").read()
    except Exception as error:
        content = str(error)
    return layout(f"""<form><input name="file" placeholder="welcome.txt" value="{escape(filename)}"><button>Leer vulnerable</button></form><div class="actions"><a class="ghost" href="/?file=policy.txt">policy.txt</a><a class="ghost" href="/safe?file=welcome.txt">Versión segura</a></div><h2>Contenido</h2><pre>{escape(content)}</pre>""")


@app.get("/safe")
def safe():
    filename = os.path.basename(request.args.get("file", "welcome.txt"))
    allowed = {"welcome.txt", "policy.txt"}
    if filename not in allowed:
        content = "Archivo no permitido"
    else:
        content = open(os.path.join(BASE, filename), encoding="utf-8").read()
    return layout(f"""<form action="/safe"><input name="file" placeholder="welcome.txt" value="{escape(filename)}"><button>Leer seguro</button></form><div class="actions"><a class="ghost" href="/">Volver</a></div><h2>Contenido seguro</h2><pre>{escape(content)}</pre>""")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
