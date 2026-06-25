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
<html>
<body style="font-family:Arial;background:#111827;color:#e5e7eb;padding:32px">
  <h1>Type Juggling PHP</h1>
  <p>El token guardado parece un número científico cero para comparación débil.</p>
  <h2>Vulnerable</h2>
  <form method="post">
    <input name="token" placeholder="token">
    <button>Entrar</button>
  </form>
  <pre><?= htmlspecialchars($message) ?></pre>
  <h2>Seguro</h2>
  <form method="post">
    <input name="safe_token" placeholder="token">
    <button>Entrar seguro</button>
  </form>
  <pre><?= htmlspecialchars($safeMessage) ?></pre>
</body>
</html>
