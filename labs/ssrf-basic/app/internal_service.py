from flask import Flask

app = Flask(__name__)


@app.get("/secret")
def secret():
    return {"service": "internal-service", "flag": "FLAG{SSRF_INTERNAL_SERVICE}"}


@app.get("/")
def index():
    return {"service": "internal-service", "hint": "Prueba /secret"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000)
