# Guía Windows + Arch atacante

## Flujo recomendado

1. Arranca Docker Desktop en Windows.
2. Abre Laboratorio de Vulnerabilidades.
3. En `Ajustes`, selecciona la IP de Windows accesible desde Arch.
4. Lanza el laboratorio en modo `Acceso desde VM local/Arch`.
5. Copia la URL para Arch.
6. Ataca únicamente esa URL local/autorizada.

## Docker remoto por SSH

Si quieres que los contenedores se ejecuten directamente en Arch:

1. Copia o sincroniza el proyecto en Arch, por ejemplo en `/home/lion/vulnlab-generator/laboratorio-de-vulnerabilidades`.
2. Instala Docker y Docker Compose plugin en Arch.
3. Comprueba desde Windows:

```powershell
ssh lion@192.168.56.50 "docker --version && docker compose version"
```

4. En `Ajustes`, selecciona `Docker remoto SSH`.
5. Configura `sshHost`, `sshPort`, `sshUser`, `sshPrivateKeyPath` y `remoteProjectPath`.
6. Pulsa `Probar conexión`.
7. Lanza el laboratorio desde la app.

En este modo:

- Desde Arch usa `http://localhost:PUERTO`.
- Desde Windows usa `http://SSH_HOST:PUERTO`.
- No se usa Docker TCP.
- No se monta ni expone `docker.sock`.
- La contraseña SSH no se guarda; usa clave privada o `ssh-agent`.

## Comprobaciones desde Arch

```bash
ping 192.168.56.1
curl -I http://192.168.56.1:8081
nmap -p 8081 192.168.56.1
```

## Si no conecta

- Revisa que Arch y Windows estén en la misma red privada.
- Revisa firewall de Windows.
- Revisa que el bind IP no sea `127.0.0.1`.
- Revisa que el laboratorio esté corriendo.
- Revisa logs desde la app.

## Volver a modo seguro

Detén el laboratorio y lánzalo de nuevo en `Solo Windows localhost`.
