from flask import Flask, request, redirect

app = Flask(__name__)

USERS = {
    "1": {"name": "user1", "email": "user1@lab.local", "notes": "Perfil normal"},
    "2": {"name": "user2", "email": "user2@lab.local", "notes": "Perfil normal"},
    "3": {"name": "admin", "email": "admin@lab.local", "notes": "FLAG{IDOR_BASIC}"},
}


def layout(body):
    return f"""
    <html><body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
    <h1>IDOR Básico</h1>
    <p>Usuario simulado: user1. Ruta vulnerable: /profile?id=1</p>
    <p><a href="/profile?id=1">mi perfil</a> · <a href="/safe-profile?id=1">perfil seguro</a></p>
    {body}
    </body></html>
    """


@app.get("/")
def index():
    return redirect("/profile?id=1")


@app.get("/profile")
def profile():
    user_id = request.args.get("id", "1")
    user = USERS.get(user_id)
    if not user:
        return layout("<p>No existe.</p>")
    return layout(f"<h2>{user['name']}</h2><p>{user['email']}</p><pre>{user['notes']}</pre>")


@app.get("/safe-profile")
def safe_profile():
    user_id = request.args.get("id", "1")
    current_user_id = "1"
    if user_id != current_user_id:
        return layout("<p>403: no puedes ver perfiles de otros usuarios.</p>")
    user = USERS[current_user_id]
    return layout(f"<h2>{user['name']}</h2><p>{user['email']}</p><pre>{user['notes']}</pre>")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
