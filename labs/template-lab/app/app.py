from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return """
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Template Lab</title>
    <style>:root{color-scheme:light}body{margin:0;background:radial-gradient(circle at 15% 0%,rgba(47,111,98,.12),transparent 34rem),linear-gradient(180deg,#fbf8f3,#f5f1ea);color:#1f2933;font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:920px;margin:0 auto;padding:40px 24px}.card{border:1px solid rgba(31,41,51,.08);border-radius:30px;background:rgba(255,255,255,.82);padding:28px;box-shadow:0 22px 70px rgba(31,41,51,.10)}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:rgba(47,111,98,.08);color:#2f6f62;font-weight:900;font-size:12px;text-transform:uppercase}h1{font-size:42px;letter-spacing:-.055em;margin:14px 0 10px}.lead{color:#737982;line-height:1.6}code{display:block;border:1px solid #e3ded5;border-radius:16px;background:#fbfaf7;padding:14px;color:#303842}</style></head>
    <body><main class="shell"><section class="card"><span class="eyebrow">Plantilla</span><h1>Template Lab</h1><p class="lead">Base visual y técnica para crear nuevos laboratorios. Mantén el entorno local-only, añade una narrativa clara y documenta objetivo, pistas y mitigación.</p><code>Plantilla local lista para personalizar</code></section></main></body></html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
