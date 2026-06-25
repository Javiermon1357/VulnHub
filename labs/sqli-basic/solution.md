# Solución

Ejemplo educativo: en búsqueda, una entrada como `' OR '1'='1` devuelve todas las filas, incluida la fila interna con `FLAG{SQLI_BASIC}`.

La mitigación está en `/safe`: consultas parametrizadas y separación estricta entre datos y código SQL.
