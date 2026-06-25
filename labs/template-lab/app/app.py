from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return """
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Template Lab</title>
    <style>:root{color-scheme:dark}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:#edf4ff;font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:920px;margin:0 auto;padding:40px 24px}.card{border:1px solid #26364f;border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:28px;box-shadow:0 22px 70px rgba(0,0,0,.35)}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}h1{font-size:42px;margin:14px 0 10px}.lead{color:#9fb1c8;line-height:1.6}code{display:block;border:1px solid #26364f;border-radius:16px;background:#07101d;padding:14px;color:#dbeafe}</style></head>
    <body><main class="shell"><section class="card"><span class="eyebrow">Plantilla</span><h1>Template Lab</h1><p class="lead">Base visual y técnica para crear nuevos laboratorios. Mantén el entorno local-only, añade una narrativa clara y documenta objetivo, pistas y mitigación.</p><code>FLAG{TEMPLATE_LAB}</code></section></main></body></html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
