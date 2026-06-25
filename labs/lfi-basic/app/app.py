import os
from flask import Flask, request

app = Flask(__name__)
BASE = "/app/files"


os.makedirs(BASE, exist_ok=True)
open(os.path.join(BASE, "welcome.txt"), "w").write("Bienvenido al lector de documentos.\n")
open("/app/fake_passwd.txt", "w").write("root:x:0:0:root:/root:/bin/bash\nctf:x:1000:1000:FLAG{LFI_BASIC}:/home/ctf:/bin/sh\n")


def layout(content):
    return f"""
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>LFI / Path Traversal</h1>
    <form>
      <input name="file" placeholder="welcome.txt">
      <button>Leer vulnerable</button>
    </form>
    <p><a href="/safe?file=welcome.txt">versión segura</a></p>
    <pre>{content}</pre>
    </body></html>
    """


@app.get("/")
def index():
    filename = request.args.get("file", "welcome.txt")
    try:
        content = open(os.path.join(BASE, filename), encoding="utf-8").read()
    except Exception as error:
        content = str(error)
    return layout(content)


@app.get("/safe")
def safe():
    filename = os.path.basename(request.args.get("file", "welcome.txt"))
    allowed = {"welcome.txt"}
    if filename not in allowed:
        return layout("Archivo no permitido")
    return layout(open(os.path.join(BASE, filename), encoding="utf-8").read())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
