from flask import Flask, request

app = Flask(__name__)
BLOCK = 16
KEY = b"local-demo-key!!"
IV = b"lab-demo-vector!"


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
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>Padding Oracle Básico</h1>
    <p>Cookie de laboratorio:</p><code>{COOKIE}</code>
    <p>Prueba <code>/oracle?cookie=...</code> y compara con <code>/secure?cookie=...</code>.</p>
    </body></html>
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
