import base64
import json
import pickle
from flask import Flask, request

app = Flask(__name__)
STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}form{display:grid;gap:12px;margin-top:14px}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}button{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;cursor:pointer}code{display:block;word-break:break-all;border:1px solid var(--line);border-radius:18px;background:#07101d;color:#dbeafe;padding:16px}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
</style>
"""


def default_profile():
    return {"username": "guest", "role": "user"}


def encode_profile(profile):
    return base64.b64encode(pickle.dumps(profile)).decode()


TOKEN = encode_profile(default_profile())


@app.get("/")
def index():
    return f"""
    <!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Insecure Deserialization</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Deserialización · Python pickle</span><h1>Portal de perfil</h1><p class="lead">La app recibe un perfil serializado. En el endpoint vulnerable, el servidor confía en datos creados por el cliente.</p><h2>Token invitado</h2><code>{TOKEN}</code>
    <form action="/profile"><input name="token" value="{TOKEN}"><button>Deserializar vulnerable</button></form><form action="/safe-profile"><input name="profile" value='{{"username":"guest","role":"user"}}'><button>Validar JSON seguro</button></form></div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>Decodifica el token base64 y observa el perfil.</span></div><div class="step"><span class="num">2</span><span>El objetivo es entender por qué pickle no debe aceptar datos no confiables.</span></div><div class="step"><span class="num">3</span><span>La ruta segura usa JSON validado y no acepta rol admin del cliente.</span></div></aside></section></main></body></html>
    """


@app.get("/profile")
def profile():
    try:
        profile = pickle.loads(base64.b64decode(request.args.get("token", "")))
    except Exception as error:
        return {"error": str(error)}, 400
    if profile.get("role") == "admin":
        return {"profile": profile, "flag": "FLAG{INSECURE_DESERIALIZATION}"}
    return {"profile": profile, "message": "Rol insuficiente"}


@app.get("/safe-profile")
def safe_profile():
    try:
        profile = json.loads(request.args.get("profile", "{}"))
    except json.JSONDecodeError:
        return {"error": "JSON inválido"}, 400
    allowed_roles = {"user"}
    if profile.get("role") not in allowed_roles:
        return {"error": "Rol no permitido"}, 403
    return {"profile": {"username": str(profile.get("username", "guest")), "role": "user"}}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
