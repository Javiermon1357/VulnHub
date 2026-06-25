import os
from html import escape
from werkzeug.utils import secure_filename
from flask import Flask, request, send_from_directory

app = Flask(__name__)
UPLOAD_DIR = "/tmp/vulnlab_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}form{display:grid;gap:12px;margin-bottom:14px}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}button{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;cursor:pointer}.box{border:1px solid var(--line);border-radius:18px;background:#07101d;padding:16px}.files{display:grid;gap:8px}.files a{color:#7dd3fc}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
</style>
"""


def page(message=""):
    files = "".join(f'<li><a href="/uploads/{escape(name)}">{escape(name)}</a></li>' for name in os.listdir(UPLOAD_DIR))
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>File Upload</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">File Upload · Validación débil</span><h1>Portal de adjuntos</h1><p class="lead">Simula un formulario de soporte que acepta imágenes. La versión vulnerable solo comprueba si el nombre contiene <code>.jpg</code> o <code>.png</code>.</p>
    <form method="post" enctype="multipart/form-data" action="/upload"><input type="file" name="file"><button>Subir vulnerable</button></form><form method="post" enctype="multipart/form-data" action="/safe-upload"><input type="file" name="file"><button>Subir seguro</button></form><div class="box"><strong>Resultado</strong><pre>{escape(message)}</pre></div><h2>Archivos subidos</h2><ul class="files">{files or "<li class='muted'>Sin archivos</li>"}</ul></div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>Sube una imagen normal.</span></div><div class="step"><span class="num">2</span><span>Prueba un nombre con doble extensión.</span></div><div class="step"><span class="num">3</span><span>La versión segura valida la extensión final y genera nombre.</span></div></aside></section></main></body></html>"""


@app.get("/")
def index():
    return page()


@app.post("/upload")
def upload():
    file = request.files.get("file")
    if not file:
        return page("Sin archivo"), 400
    filename = secure_filename(file.filename)
    if ".jpg" not in filename and ".png" not in filename:
        return page("Extensión rechazada por validación vulnerable"), 400
    file.save(os.path.join(UPLOAD_DIR, filename))
    message = "Subida aceptada"
    if filename.endswith(".html") or filename.endswith(".svg"):
        message += "\nFLAG{FILE_UPLOAD_WEAK_VALIDATION}"
    return page(message)


@app.post("/safe-upload")
def safe_upload():
    file = request.files.get("file")
    if not file:
        return page("Sin archivo"), 400
    filename = secure_filename(file.filename)
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in {"jpg", "png"}:
        return page("Extensión final no permitida"), 400
    safe_name = f"safe-{len(os.listdir(UPLOAD_DIR))}.{extension}"
    file.save(os.path.join(UPLOAD_DIR, safe_name))
    return page(f"Subida segura como {safe_name}")


@app.get("/uploads/<path:name>")
def uploaded(name):
    return send_from_directory(UPLOAD_DIR, name)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
