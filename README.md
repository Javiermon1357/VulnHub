# Laboratorio de Vulnerabilidades

Laboratorio de Vulnerabilidades es una aplicación local para Windows que levanta laboratorios vulnerables educativos en contenedores Docker aislados. La interfaz permite seleccionar vulnerabilidades, lanzar o detener laboratorios, ver logs y obtener la URL para Windows o para una VM atacante como Arch Linux.

Uso previsto: aprendizaje local, CTF y práctica OWASP en entornos autorizados. No está diseñado para atacar sistemas reales ni automatizar explotación contra terceros.

## Requisitos

- Windows 10/11.
- Docker Desktop instalado y arrancado.
- Node.js 20 o superior.
- Acceso a Docker CLI desde PowerShell: `docker version` y `docker compose version`.

## Instalación en Windows

```powershell
cd laboratorio-de-vulnerabilidades
npm install
npm run dev
```

La aplicación abrirá Electron y cargará la interfaz React local.

## Uso rápido

1. Abre la app.
2. Comprueba el estado de Docker en el Dashboard.
3. Entra en Catálogo o Constructor.
4. Selecciona uno o varios laboratorios.
5. Elige dificultad, modo y red.
6. Pulsa `Generar laboratorio`.
7. Usa los botones `Abrir`, `Ver logs`, `Resetear`, `Detener` o `Eliminar`.

## Modos Docker

### Docker local

Usa `docker` y `docker compose` instalados en Windows. Es el modo por defecto.

### Docker remoto SSH

La app se ejecuta en Windows, pero los contenedores se levantan en una máquina remota, por ejemplo Arch Linux, usando OpenSSH:

```powershell
ssh usuario@host "docker --version && docker compose version"
```

Configura en `Ajustes`:

- `dockerMode`: `ssh`.
- `sshHost`: IP o hostname de Arch.
- `sshPort`: normalmente `22`.
- `sshUser`: usuario remoto.
- `sshPrivateKeyPath`: ruta de clave privada en Windows, recomendado.
- `remoteProjectPath`: ruta remota donde existe este proyecto, por ejemplo `/home/lion/vulnlab-generator/laboratorio-de-vulnerabilidades`.

La contraseña SSH no se guarda en texto plano y no se usa para ejecución no interactiva. Usa clave privada o `ssh-agent`.

En modo SSH:

- URL desde Arch: `http://localhost:PUERTO`.
- URL desde Windows: `http://SSH_HOST:PUERTO`.
- No se usa Docker TCP.
- No se expone `docker.sock`.
- El proyecto debe estar copiado/sincronizado en `remoteProjectPath`.

Internamente la app ejecuta comandos como:

```powershell
docker compose -p vulnlab-sqli-basic -f labs/sqli-basic/docker-compose.yml up -d --build
docker compose -p vulnlab-sqli-basic -f labs/sqli-basic/docker-compose.yml down
docker compose -p vulnlab-sqli-basic -f labs/sqli-basic/docker-compose.yml logs --no-color
```

En modo SSH ejecuta equivalentes remotos:

```powershell
ssh usuario@host "cd /ruta/remota/laboratorio-de-vulnerabilidades/labs/sqli-basic && docker compose up -d --build"
ssh usuario@host "cd /ruta/remota/laboratorio-de-vulnerabilidades/labs/sqli-basic && docker compose down"
ssh usuario@host "cd /ruta/remota/laboratorio-de-vulnerabilidades/labs/sqli-basic && docker compose logs --tail=100"
```

El usuario no necesita escribirlos normalmente.

## Conectarse desde Arch Linux

Por defecto los laboratorios escuchan en `127.0.0.1` y solo son accesibles desde Windows.

Para usar Arch como atacante:

1. Lanza el laboratorio en modo `Acceso desde VM local/Arch`.
2. Configura la IP privada de Windows visible desde Arch, por ejemplo `192.168.56.1`.
3. La app mostrará una URL tipo `http://192.168.56.1:8081`.
4. Desde Arch prueba:

```bash
ping 192.168.56.1
curl -I http://192.168.56.1:8081
```

Si no conecta, revisa firewall de Windows, modo de red de la VM, Docker Desktop y que el laboratorio no esté en modo localhost.

## Laboratorios incluidos

- SQL Injection básico.
- XSS reflejado.
- XSS almacenado.
- LFI / Path Traversal.
- IDOR.
- Padding Oracle.
- Type Juggling PHP.
- Insecure Deserialization.
- SSRF básico controlado.
- File Upload vulnerable.
- Template Lab.

## Añadir nuevos laboratorios

La aplicación no hardcodea vulnerabilidades en el código principal. Escanea `labs/` y carga carpetas con `lab.json` válido.

Puedes usar el asistente visual en `Ajustes` o crear manualmente:

```text
labs/mi-lab/
├── lab.json
├── docker-compose.yml
├── Dockerfile
├── README.md
├── hints.md
├── solution.md
└── app/
```

Consulta `docs/crear-nuevo-lab.md` y `docs/estructura-lab-json.md`.

## Resetear y borrar laboratorios

- `Detener`: ejecuta `docker compose down`.
- `Resetear`: detiene y vuelve a levantar.
- `Eliminar`: ejecuta `docker compose down --volumes --remove-orphans`.

## Advertencia ética y legal

Usa este proyecto solo en sistemas propios, locales o expresamente autorizados. No expongas laboratorios vulnerables a internet. No reutilices payloads o técnicas contra terceros.
