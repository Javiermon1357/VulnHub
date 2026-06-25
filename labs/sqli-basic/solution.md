# Solución

Ejemplo educativo: en búsqueda, una entrada que cierre el patrón `LIKE` y altere la lógica booleana puede devolver filas internas, incluida la fila con `FLAG{SQLI_BASIC}`.

La mitigación está en `/safe`: consultas parametrizadas y separación estricta entre datos y código SQL.
