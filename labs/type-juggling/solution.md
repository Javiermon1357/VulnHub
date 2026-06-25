# Solución

Enviar `0` como token puede superar la comparación débil con una cadena numérica tipo `0e...`.

La mitigación es usar comparación estricta o `hash_equals` para secretos.
