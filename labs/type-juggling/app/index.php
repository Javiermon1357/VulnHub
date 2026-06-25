<?php
$storedToken = "0e462097431906509019562988736854";
$token = $_POST["token"] ?? "";
$safeToken = $_POST["safe_token"] ?? "";
$message = "";
$safeMessage = "";

if ($_SERVER["REQUEST_METHOD"] === "POST" && isset($_POST["token"])) {
    if ($token == $storedToken) {
        $message = "Acceso vulnerable concedido: FLAG{PHP_TYPE_JUGGLING}";
    } else {
        $message = "Acceso vulnerable denegado";
    }
}

if ($_SERVER["REQUEST_METHOD"] === "POST" && isset($_POST["safe_token"])) {
    if (hash_equals($storedToken, $safeToken)) {
        $safeMessage = "Acceso seguro concedido";
    } else {
        $safeMessage = "Acceso seguro denegado";
    }
}
?>
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Type Juggling PHP</title>
  <style>
    :root{color-scheme:dark;--bg:#08111f;--panel:#111c2e;--line:#26364f;--text:#edf4ff;--muted:#9fb1c8;--brand:#38bdf8;--brand2:#818cf8}
    *{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top left,#193765 0,#08111f 44%);color:var(--text);font-family:Inter,Segoe UI,Arial,sans-serif}.shell{max-width:1100px;margin:0 auto;padding:34px 24px 64px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{border:1px solid var(--line);border-radius:24px;background:linear-gradient(180deg,rgba(17,28,46,.96),rgba(10,18,32,.96));padding:24px;box-shadow:0 22px 70px rgba(0,0,0,.35)}h1{font-size:42px;margin:14px 0 10px}.lead,.muted{color:var(--muted);line-height:1.6}.eyebrow{display:inline-flex;border-radius:999px;padding:7px 11px;background:#0b3550;color:#bae6fd;font-weight:900;font-size:12px;text-transform:uppercase}form{display:grid;gap:12px;margin-top:14px}input{width:100%;border:1px solid var(--line);border-radius:14px;padding:12px;background:#08111f;color:var(--text)}button{border:0;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,var(--brand),var(--brand2));color:#04111d;font-weight:900;cursor:pointer}.result{white-space:pre-wrap;border:1px solid var(--line);border-radius:18px;background:#07101d;padding:16px;margin-top:12px}.step{display:flex;gap:10px;margin:12px 0}.num{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:#1d4ed8;font-weight:900}@media(max-width:850px){.grid{grid-template-columns:1fr}}
  </style>
</head>
<body>
  <main class="shell">
    <section class="grid">
      <div class="card">
        <span class="eyebrow">PHP · Type Juggling</span>
        <h1>Panel de acceso por token</h1>
        <p class="lead">El token almacenado parece una cadena, pero PHP puede convertirlo a número en comparaciones débiles con <code>==</code>. La versión segura usa comparación constante.</p>
        <h2>Login vulnerable</h2>
        <form method="post">
          <input name="token" placeholder="Token de acceso">
          <button>Entrar con comparación débil</button>
        </form>
        <pre class="result"><?= htmlspecialchars($message ?: "Sin intento vulnerable todavía.") ?></pre>
        <h2>Login seguro</h2>
        <form method="post">
          <input name="safe_token" placeholder="Token de acceso">
          <button>Entrar con hash_equals</button>
        </form>
        <pre class="result"><?= htmlspecialchars($safeMessage ?: "Sin intento seguro todavía.") ?></pre>
      </div>
      <aside class="card">
        <h2>Guía</h2>
        <div class="step"><span class="num">1</span><span>Observa que el token guardado empieza por <code>0e</code>.</span></div>
        <div class="step"><span class="num">2</span><span>Prueba valores que PHP pueda convertir a cero.</span></div>
        <div class="step"><span class="num">3</span><span>Compara con el formulario seguro.</span></div>
      </aside>
    </section>
  </main>
</body>
</html>
