from flask import Flask, request

app = Flask(__name__)
BLOCK = 16
KEY = b"local-demo-key!!"
IV = b"lab-demo-vector!"
STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}code,pre{display:block;white-space:pre-wrap;word-break:break-all;border:1px solid var(--line);border-radius:18px;background:#07101d;color:#dbeafe;padding:16px;overflow:auto}.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.ghost{display:inline-flex;border-radius:14px;padding:12px 16px;background:#1c2b42;color:var(--text);border:1px solid var(--line);text-decoration:none;font-weight:800}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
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
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Criptografía · Padding Oracle</span><h1>Portal de sesión cifrada</h1><p class="lead">La aplicación recibe una cookie cifrada. El fallo didáctico está en que el endpoint vulnerable devuelve errores distintos según falle formato o padding.</p><h2>Cookie de laboratorio</h2><code>{COOKIE}</code><div class="actions"><a class="ghost" href="/oracle?cookie={COOKIE}">Probar oracle</a><a class="ghost" href="/secure?cookie={COOKIE}">Probar seguro</a></div></div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>Envía la cookie original al oracle.</span></div><div class="step"><span class="num">2</span><span>Modifica bytes hexadecimales y observa si cambia el tipo de error.</span></div><div class="step"><span class="num">3</span><span>La ruta segura responde con errores genéricos.</span></div></aside></section></main></body></html>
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
