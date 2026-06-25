import os
from werkzeug.utils import secure_filename
from flask import Flask, request, send_from_directory

app = Flask(__name__)
UPLOAD_DIR = "/tmp/vulnlab_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def page(message=""):
    files = "".join(f'<li><a href="/uploads/{name}">{name}</a></li>' for name in os.listdir(UPLOAD_DIR))
    return f"""
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>File Upload Vulnerable</h1>
    <p>La validación vulnerable acepta nombres que contengan .jpg o .png en cualquier posición.</p>
    <form method="post" enctype="multipart/form-data" action="/upload">
      <input type="file" name="file">
      <button>Subir vulnerable</button>
    </form>
    <form method="post" enctype="multipart/form-data" action="/safe-upload">
      <input type="file" name="file">
      <button>Subir seguro</button>
    </form>
    <pre>{message}</pre>
    <ul>{files}</ul>
    </body></html>
    """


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
