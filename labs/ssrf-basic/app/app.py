from urllib.parse import urlparse
import requests
from flask import Flask, request

app = Flask(__name__)


@app.get("/")
def index():
    return """
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>SSRF Básico Controlado</h1>
    <form action="/fetch">
      <input name="url" style="width:520px" placeholder="http://example.local">
      <button>Fetch vulnerable</button>
    </form>
    <form action="/safe-fetch">
      <input name="url" style="width:520px" placeholder="http://public.example">
      <button>Fetch seguro</button>
    </form>
    <p>Objetivo interno: http://internal-service:9000/secret</p>
    </body></html>
    """


@app.get("/fetch")
def fetch():
    url = request.args.get("url", "")
    try:
        response = requests.get(url, timeout=2)
        return {"status": response.status_code, "body": response.text[:2000]}
    except Exception as error:
        return {"error": str(error)}, 400


@app.get("/safe-fetch")
def safe_fetch():
    url = request.args.get("url", "")
    host = urlparse(url).hostname or ""
    if host not in {"public.example"}:
        return {"error": "Destino no permitido"}, 403
    return {"message": "Allowlist aplicada. No se consultan servicios internos."}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
