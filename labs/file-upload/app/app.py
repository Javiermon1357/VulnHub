import os
from html import escape
from werkzeug.utils import secure_filename
from flask import Flask, request, send_from_directory

app = Flask(__name__)
UPLOAD_DIR = "/tmp/vulnlab_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

STYLE = """
<style>
:root{color-scheme:light;--bg:#f5f1ea;--paper:#fff;--ink:#1f2933;--muted:#737982;--line:#e1d9cc;--green:#2f6f62;--dark:#20272f;--cream:#faf7f1;--soft:#f8f5ef;--shadow:0 22px 70px rgba(31,41,51,.10);font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:radial-gradient(circle at 15% 0%,rgba(47,111,98,.12),transparent 34rem),linear-gradient(180deg,#fbf8f3,var(--bg));font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:inherit}button,input,textarea,select{font:inherit}.shell{width:min(1120px,calc(100% - 32px));margin:0 auto;padding:34px 0 64px}.hero,.grid{display:grid;grid-template-columns:1.08fr .92fr;gap:24px;align-items:start}.card{background:rgba(255,255,255,.82);border:1px solid rgba(31,41,51,.08);border-radius:30px;padding:26px;box-shadow:var(--shadow)}.card.subtle{background:#fbfaf7}.eyebrow{display:inline-flex;color:var(--green);background:rgba(47,111,98,.08);border:1px solid rgba(47,111,98,.13);border-radius:999px;padding:8px 12px;font-size:12px;font-weight:850;text-transform:uppercase;letter-spacing:.08em}h1{font-size:clamp(36px,5vw,58px);line-height:.95;letter-spacing:-.065em;margin:18px 0 12px}h2{font-size:clamp(24px,3vw,34px);letter-spacing:-.045em;margin:0 0 12px}h3{margin:0 0 10px;letter-spacing:-.02em}.lead,.muted{color:var(--muted);line-height:1.7}.guide,.steps,.section-note{display:grid;gap:10px}.step,.note{display:grid;grid-template-columns:84px 1fr;gap:12px;padding:14px;border-radius:18px;background:var(--soft);border:1px solid rgba(31,41,51,.06)}.num{display:inline-flex;color:var(--green);font-weight:850}.note b{color:var(--green);font-size:13px}.note span,.step span:last-child{color:var(--muted);font-size:14px;line-height:1.45}form{display:grid;gap:13px;margin:16px 0}.field,label{display:grid;gap:8px;color:#303842;font-size:13px;font-weight:800}input,textarea,select{border:1px solid #ddd7cc;background:#fbfaf7;border-radius:15px;padding:13px 14px;outline:0;width:100%;color:var(--ink)}textarea{min-height:96px;resize:vertical}input:focus,textarea:focus,select:focus{border-color:rgba(47,111,98,.45);box-shadow:0 0 0 4px rgba(47,111,98,.08)}button,.ghost{border:0;background:var(--dark);color:white;border-radius:15px;padding:13px 15px;font-weight:850;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;align-items:center;justify-content:center;background:white;color:var(--ink);border:1px solid #ddd7cc}.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.result,pre,code{white-space:pre-wrap;word-break:break-word;border:1px solid #e3ded5;border-radius:18px;background:#fbfaf7;color:#303842;padding:16px;overflow:auto}.profile,.box,.comment,.document{background:#fbfaf7;border:1px solid #e3ded5;border-radius:22px;padding:18px}.comments,.files{display:grid;gap:12px}.row{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid #e3ded5;padding:0 0 10px}.row:last-child{border-bottom:0}.table{width:100%;border-collapse:collapse;overflow:hidden;border-radius:18px;background:#fff}.table th,.table td{border-bottom:1px solid #eee8de;padding:12px;text-align:left}.table th{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);background:#f8f5ef}.pillrow{display:flex;flex-wrap:wrap;gap:8px}.pill{display:inline-flex;border-radius:999px;padding:7px 11px;background:#eef3f1;color:#2f6f62;font-size:12px;font-weight:850}.blog-frame{background:#fbfaf7;border:1px solid #e9e2d8;border-radius:30px;padding:26px}.blog-nav{height:58px;border-bottom:1px solid #e9e2d8;display:flex;align-items:center;justify-content:space-between}.blog-nav b{font-family:Georgia,serif;font-size:24px;letter-spacing:-.04em}.blog-main{display:grid;grid-template-columns:1fr 320px;gap:28px;padding-top:28px}.blog-content h1,.blog-content h2{font-family:Georgia,serif}.toolbar{background:white;border:1px solid #e4e1da;border-radius:20px;padding:13px;display:flex;gap:10px;margin-bottom:18px}.toolbar input{flex:1}.sidebar-list{display:grid;gap:8px}.sidebar-list span,.sidebar-list a{display:block;padding:12px 14px;border-radius:14px;background:#f8f5ef;color:#69737e;text-decoration:none;font-weight:750}.sidebar-list .active{background:#eef3f1;color:var(--ink)}.footer{color:var(--muted);font-size:13px;margin-top:22px}@media(max-width:900px){.hero,.grid,.blog-main{grid-template-columns:1fr}.shell{width:min(100% - 24px,1120px);padding-top:18px}.toolbar{flex-direction:column}h1{font-size:34px}.note,.step{grid-template-columns:1fr}}
</style>
"""


def page(message=""):
    files = "".join(f'<li><a href="/uploads/{escape(name)}">{escape(name)}</a></li>' for name in os.listdir(UPLOAD_DIR))
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>File Upload</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Soporte · Adjuntos</span><h1>Portal de adjuntos</h1><p class="lead">Formulario de soporte para adjuntar capturas, justificantes y documentos de cliente.</p>
    <form method="post" enctype="multipart/form-data" action="/upload"><input type="file" name="file"><button>Subir adjunto</button></form><form method="post" enctype="multipart/form-data" action="/safe-upload"><input type="file" name="file"><button>Subir con pol?tica revisada</button></form><div class="box"><strong>Resultado</strong><pre>{escape(message)}</pre></div><h2>Archivos subidos</h2><ul class="files">{files or "<li class='muted'>Sin archivos</li>"}</ul></div>
    <aside class="card"><h2>Informacion</h2><div class="step"><span class="num">Estado</span><span>Servicio operativo para uso interno.</span></div><div class="step"><span class="num">Datos</span><span>Contenido local de demostracion.</span></div><div class="step"><span class="num">Revision</span><span>Panel alternativo disponible para el equipo.</span></div></aside></section></main></body></html>"""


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
        return page("Extensión rechazada por validación principal"), 400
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
