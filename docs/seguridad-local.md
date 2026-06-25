# Seguridad local

Los laboratorios vulnerables deben tratarse como software deliberadamente inseguro. Aunque estén en Docker, no deben exponerse a redes no controladas.

## No exponer a internet

Por defecto los Compose escuchan en `127.0.0.1`. Esto limita el acceso a Windows local.

El modo `VM local/Arch` debe usarse solo con redes privadas como host-only, NAT controlado o bridge de laboratorio. No uses una IP pública.

## Riesgos de contenedores vulnerables

- Servicios web con validación débil.
- Aplicaciones con fallos de autenticación o control de acceso.
- Dependencias educativas no endurecidas.
- Posible exposición de puertos a otras máquinas de la red.

## Buenas prácticas

- Mantén Docker Desktop actualizado.
- No ejecutes los contenedores como `privileged`.
- No montes `docker.sock`.
- No montes `C:\`, `C:\Users` ni carpetas sensibles.
- Usa datos ficticios.
- Cierra o elimina laboratorios al terminar.
- Revisa firewall de Windows antes de activar acceso desde VM.

## Borrar todo

Desde la app usa `Eliminar` para cada laboratorio activo.

También puedes limpiar manualmente proyectos de Laboratorio de Vulnerabilidades:

```powershell
docker ps -a --filter "name=vulnlab-"
docker rm -f $(docker ps -aq --filter "name=vulnlab-")
docker volume prune
docker network prune
```

Ejecuta comandos destructivos solo si entiendes su alcance.
