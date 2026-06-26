from flask import Flask, request

app = Flask(__name__)
BLOCK = 16
KEY = b"local-demo-key!!"
IV = b"lab-demo-vector!"
STYLE = """
<style>
:root{color-scheme:light;--bg:#f5f1ea;--paper:#fff;--ink:#1f2933;--muted:#737982;--line:#e1d9cc;--green:#2f6f62;--dark:#20272f;--cream:#faf7f1;--soft:#f8f5ef;--shadow:0 22px 70px rgba(31,41,51,.10);font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:radial-gradient(circle at 15% 0%,rgba(47,111,98,.12),transparent 34rem),linear-gradient(180deg,#fbf8f3,var(--bg));font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:inherit}button,input,textarea,select{font:inherit}.shell{width:min(1120px,calc(100% - 32px));margin:0 auto;padding:34px 0 64px}.hero,.grid{display:grid;grid-template-columns:1.08fr .92fr;gap:24px;align-items:start}.card{background:rgba(255,255,255,.82);border:1px solid rgba(31,41,51,.08);border-radius:30px;padding:26px;box-shadow:var(--shadow)}.card.subtle{background:#fbfaf7}.eyebrow{display:inline-flex;color:var(--green);background:rgba(47,111,98,.08);border:1px solid rgba(47,111,98,.13);border-radius:999px;padding:8px 12px;font-size:12px;font-weight:850;text-transform:uppercase;letter-spacing:.08em}h1{font-size:clamp(36px,5vw,58px);line-height:.95;letter-spacing:-.065em;margin:18px 0 12px}h2{font-size:clamp(24px,3vw,34px);letter-spacing:-.045em;margin:0 0 12px}h3{margin:0 0 10px;letter-spacing:-.02em}.lead,.muted{color:var(--muted);line-height:1.7}.guide,.steps,.section-note{display:grid;gap:10px}.step,.note{display:grid;grid-template-columns:84px 1fr;gap:12px;padding:14px;border-radius:18px;background:var(--soft);border:1px solid rgba(31,41,51,.06)}.num{display:inline-flex;color:var(--green);font-weight:850}.note b{color:var(--green);font-size:13px}.note span,.step span:last-child{color:var(--muted);font-size:14px;line-height:1.45}form{display:grid;gap:13px;margin:16px 0}.field,label{display:grid;gap:8px;color:#303842;font-size:13px;font-weight:800}input,textarea,select{border:1px solid #ddd7cc;background:#fbfaf7;border-radius:15px;padding:13px 14px;outline:0;width:100%;color:var(--ink)}textarea{min-height:96px;resize:vertical}input:focus,textarea:focus,select:focus{border-color:rgba(47,111,98,.45);box-shadow:0 0 0 4px rgba(47,111,98,.08)}button,.ghost{border:0;background:var(--dark);color:white;border-radius:15px;padding:13px 15px;font-weight:850;text-decoration:none;cursor:pointer}.ghost{display:inline-flex;align-items:center;justify-content:center;background:white;color:var(--ink);border:1px solid #ddd7cc}.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.result,pre,code{white-space:pre-wrap;word-break:break-word;border:1px solid #e3ded5;border-radius:18px;background:#fbfaf7;color:#303842;padding:16px;overflow:auto}.profile,.box,.comment,.document{background:#fbfaf7;border:1px solid #e3ded5;border-radius:22px;padding:18px}.comments,.files{display:grid;gap:12px}.row{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid #e3ded5;padding:0 0 10px}.row:last-child{border-bottom:0}.table{width:100%;border-collapse:collapse;overflow:hidden;border-radius:18px;background:#fff}.table th,.table td{border-bottom:1px solid #eee8de;padding:12px;text-align:left}.table th{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);background:#f8f5ef}.pillrow{display:flex;flex-wrap:wrap;gap:8px}.pill{display:inline-flex;border-radius:999px;padding:7px 11px;background:#eef3f1;color:#2f6f62;font-size:12px;font-weight:850}.blog-frame{background:#fbfaf7;border:1px solid #e9e2d8;border-radius:30px;padding:26px}.blog-nav{height:58px;border-bottom:1px solid #e9e2d8;display:flex;align-items:center;justify-content:space-between}.blog-nav b{font-family:Georgia,serif;font-size:24px;letter-spacing:-.04em}.blog-main{display:grid;grid-template-columns:1fr 320px;gap:28px;padding-top:28px}.blog-content h1,.blog-content h2{font-family:Georgia,serif}.toolbar{background:white;border:1px solid #e4e1da;border-radius:20px;padding:13px;display:flex;gap:10px;margin-bottom:18px}.toolbar input{flex:1}.sidebar-list{display:grid;gap:8px}.sidebar-list span,.sidebar-list a{display:block;padding:12px 14px;border-radius:14px;background:#f8f5ef;color:#69737e;text-decoration:none;font-weight:750}.sidebar-list .active{background:#eef3f1;color:var(--ink)}.footer{color:var(--muted);font-size:13px;margin-top:22px}@media(max-width:900px){.hero,.grid,.blog-main{grid-template-columns:1fr}.shell{width:min(100% - 24px,1120px);padding-top:18px}.toolbar{flex-direction:column}h1{font-size:34px}.note,.step{grid-template-columns:1fr}}
</style>
"""


def xor_bytes(left, right):
    return bytes(a ^ b for a, b in zip(left, right))


def pad(data):
    size = BLOCK - (len(data) % BLOCK)
    return data + bytes([size]) * size


def unpad(data):
    size = data[-1]
    if size < 1 or size > BLOCK:
        raise ValueError("padding length error")
    if data[-size:] != bytes([size]) * size:
        raise ValueError("padding bytes error")
    return data[:-size]


def encrypt(plaintext):
    previous = IV
    output = IV
    for offset in range(0, len(pad(plaintext)), BLOCK):
        block = pad(plaintext)[offset:offset + BLOCK]
        cipher = xor_bytes(xor_bytes(block, previous), KEY)
        output += cipher
        previous = cipher
    return output.hex()


def decrypt(token_hex):
    token = bytes.fromhex(token_hex)
    if len(token) < BLOCK * 2 or len(token) % BLOCK:
        raise ValueError("format error")
    previous = token[:BLOCK]
    plaintext = b""
    for offset in range(BLOCK, len(token), BLOCK):
        block = token[offset:offset + BLOCK]
        plaintext += xor_bytes(xor_bytes(block, KEY), previous)
        previous = block
    return unpad(plaintext)


COOKIE = encrypt(b"user=guest;flag=FLAG{PADDING_ORACLE_BASIC}")


@app.get("/")
def index():
    return f"""
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Padding Oracle</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Criptografía · Padding Oracle</span><h1>Portal de sesión cifrada</h1><p class="lead">La aplicación recibe una cookie cifrada. El fallo didáctico está en que el servicio de sesion devuelve errores distintos según falle formato o padding.</p><h2>Cookie de laboratorio</h2><code>{COOKIE}</code><div class="actions"><a class="ghost" href="/oracle?cookie={COOKIE}">Consultar sesion</a><a class="ghost" href="/secure?cookie={COOKIE}">Revisar sesion</a></div></div>
    <aside class="card"><h2>Informacion</h2><div class="step"><span class="num">Estado</span><span>Servicio operativo para uso interno.</span></div><div class="step"><span class="num">Datos</span><span>Contenido local de demostracion.</span></div><div class="step"><span class="num">Revision</span><span>Panel alternativo disponible para el equipo.</span></div></aside></section></main></body></html>
    """


@app.get("/oracle")
def oracle():
    try:
        plaintext = decrypt(request.args.get("cookie", ""))
        return {"status": "ok", "message": plaintext.decode(errors="ignore")}
    except ValueError as error:
        return {"status": "error", "type": str(error)}, 400


@app.get("/secure")
def secure():
    try:
        decrypt(request.args.get("cookie", ""))
        return {"status": "ok"}
    except Exception:
        return {"status": "error", "type": "invalid token"}, 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
