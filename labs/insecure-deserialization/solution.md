# Solución

Modificar el objeto serializado para establecer `role=admin` permite obtener `FLAG{INSECURE_DESERIALIZATION}`.

La mitigación es no usar `pickle` con datos no confiables y validar esquemas de datos simples como JSON.
