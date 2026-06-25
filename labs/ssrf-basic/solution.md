# Solución

Usa `/fetch?url=http://internal-service:9000/secret` para que el servidor web consulte el servicio interno y devuelva `FLAG{SSRF_INTERNAL_SERVICE}`.

La mitigación está en una allowlist estricta de destinos.
