# Crear un nuevo laboratorio

Un laboratorio es una carpeta dentro de `labs/` con metadatos, Docker Compose, aplicación vulnerable y documentación.

## Crear carpeta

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

El nombre de la carpeta debe ser estable y descriptivo. El campo `id` de `lab.json` debe usar minúsculas, números y guiones.

## Definir `lab.json`

`lab.json` contiene nombre, categoría, dificultad, tags, OWASP, puerto por defecto, flags y seguridad. La app lo valida antes de mostrar el laboratorio.

Campos mínimos:

- `id`
- `name`
- `category`
- `description`
- `difficulty`
- `tags`
- `owasp`
- `language`
- `framework`
- `defaultPort`
- `composeFile`
- `entryUrl`
- `services`
- `learningGoals`
- `safety`

## Añadir Dockerfile

Ejemplo Flask:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
EXPOSE 5000
CMD ["python", "app.py"]
```

## Añadir docker-compose.yml

Usa las variables que inyecta la app:

```yaml
services:
  web:
    build: .
    ports:
      - "${VULNLAB_BIND_IP:-127.0.0.1}:${VULNLAB_PORT:-8099}:5000"
    restart: unless-stopped
```

No uses `privileged: true`, `network_mode: host`, montajes del host ni `docker.sock`.

## Definir puertos

`defaultPort` debe ser único si es posible. La app puede buscar un puerto libre automáticamente.

## Añadir pistas y solución

- `hints.md`: pistas graduales.
- `solution.md`: solución autorizada para modo aprendizaje.

En modo examen la interfaz oculta pistas y solución.

## Probar el laboratorio

Desde la app, pulsa `Generar laboratorio`. Manualmente, si necesitas depurar:

```powershell
docker compose up -d --build
docker compose logs
docker compose down --volumes
```

## Hacer que aparezca en la interfaz

Guarda la carpeta dentro de `labs/` y pulsa refrescar o reinicia la app. Si `lab.json` o Compose no son válidos, aparecerá en la sección de inválidos del Dashboard.
