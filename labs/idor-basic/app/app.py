from flask import Flask, request, redirect

app = Flask(__name__)

USERS = {
    "1": {"name": "user1", "email": "user1@lab.local", "plan": "Basic", "notes": "Perfil normal"},
    "2": {"name": "user2", "email": "user2@lab.local", "plan": "Pro", "notes": "Perfil normal"},
    "3": {"name": "admin", "email": "admin@lab.local", "plan": "Admin", "notes": "FLAG{IDOR_BASIC}"},
}

STYLE = """
<style>
:root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1080px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}.profile{display:grid;gap:12px;border:1px solid var(--line);border-radius:18px;background:#07101d;padding:18px}.row{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid var(--line);padding-bottom:10px}.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.ghost{display:inline-flex;border-radius:14px;padding:12px 16px;background:#1c2b42;color:var(--text);border:1px solid var(--line);text-decoration:none;font-weight:800}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
</style>
"""


def layout(body):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>IDOR Básico</title>{STYLE}</head>
    <body><main class="shell"><section class="grid"><div class="card"><span class="eyebrow">Control de acceso · IDOR</span><h1>Portal de perfiles</h1><p class="lead">Usuario simulado: <strong>user1</strong>. El fallo aparece cuando el servidor acepta cualquier ID sin comprobar propietario.</p>{body}</div>
    <aside class="card"><h2>Guía</h2><div class="step"><span class="num">1</span><span>Empieza en tu perfil: <code>/profile?id=1</code>.</span></div><div class="step"><span class="num">2</span><span>Cambia el identificador y observa si puedes ver datos ajenos.</span></div><div class="step"><span class="num">3</span><span>Compara con <code>/safe-profile</code>, que verifica propiedad.</span></div></aside></section></main></body></html>"""


def profile_card(user, title):
    return f"""<div class="profile"><h2>{title}</h2><div class="row"><strong>Nombre</strong><span>{user['name']}</span></div><div class="row"><strong>Email</strong><span>{user['email']}</span></div><div class="row"><strong>Plan</strong><span>{user['plan']}</span></div><div class="row"><strong>Notas</strong><span>{user['notes']}</span></div></div><div class="actions"><a class="ghost" href="/profile?id=1">ID 1</a><a class="ghost" href="/profile?id=2">ID 2</a><a class="ghost" href="/profile?id=3">ID 3</a><a class="ghost" href="/safe-profile?id=3">Versión segura</a></div>"""


@app.get("/")
def index():
    return redirect("/profile?id=1")


@app.get("/profile")
def profile():
    user = USERS.get(request.args.get("id", "1"))
    return layout(profile_card(user, "Perfil vulnerable") if user else "<p>No existe.</p>")


@app.get("/safe-profile")
def safe_profile():
    user_id = request.args.get("id", "1")
    if user_id != "1":
        return layout("<div class='profile'><h2>403</h2><p>No puedes ver perfiles de otros usuarios.</p></div><div class='actions'><a class='ghost' href='/profile?id=1'>Volver</a></div>")
    return layout(profile_card(USERS["1"], "Perfil seguro"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
