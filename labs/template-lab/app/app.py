from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return """
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>Template Lab</h1>
    <p>Esta plantilla es segura por defecto y local-only.</p>
    <p>Flag de ejemplo: FLAG{TEMPLATE_LAB}</p>
    </body></html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
