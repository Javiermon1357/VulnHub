# Solución

Guardar HTML/JavaScript como comentario hace que se renderice para cualquier visitante de `/`.

La mitigación es escapar la salida y aplicar sanitización cuando se permita HTML limitado.
