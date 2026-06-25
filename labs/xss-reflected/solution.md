# Solución

Una carga de prueba local como `<script>alert(1)</script>` se refleja sin escape en `/`.

La mitigación está en codificar salida según contexto, como hace `/safe`.
