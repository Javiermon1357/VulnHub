import base64
import json
import pickle
from flask import Flask, request

app = Flask(__name__)


def default_profile():
    return {"username": "guest", "role": "user"}


def encode_profile(profile):
    return base64.b64encode(pickle.dumps(profile)).decode()


TOKEN = encode_profile(default_profile())


@app.get("/")
def index():
    return f"""
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>Insecure Deserialization</h1>
    <p>Token pickle de invitado:</p><code>{TOKEN}</code>
    <form action="/profile">
      <input name="token" value="{TOKEN}" style="width:720px">
      <button>Deserializar vulnerable</button>
    </form>
    <form action="/safe-profile">
      <input name="profile" value='{{"username":"guest","role":"user"}}' style="width:720px">
      <button>Validar JSON seguro</button>
    </form>
    </body></html>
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
