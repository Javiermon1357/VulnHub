# Estructura de `lab.json`

Ejemplo completo:

```json
{
  "id": "padding-oracle-basic",
  "name": "Padding Oracle Básico",
  "category": "Criptografía",
  "description": "Laboratorio para practicar Padding Oracle en un entorno controlado.",
  "difficulty": ["easy", "medium", "hard"],
  "tags": ["crypto", "padding-oracle", "web"],
  "owasp": ["A02:2021-Cryptographic Failures"],
  "language": "Python",
  "framework": "Flask",
  "defaultPort": 8084,
  "composeFile": "docker-compose.yml",
  "entryUrl": "/",
  "hasHints": true,
  "hasSolution": true,
  "flags": ["FLAG{PADDING_ORACLE_BASIC}"],
  "services": [
    {
      "name": "web",
      "type": "public",
      "port": 8084
    }
  ],
  "learningGoals": [
    "Entender qué es un oráculo de padding",
    "Ver cómo una mala gestión de errores puede filtrar información",
    "Comparar una implementación vulnerable con una segura"
  ],
  "objective": "Encuentra la flag del módulo.",
  "safety": {
    "localOnly": true,
    "requiresInternet": false,
    "dangerousHostMounts": false,
    "privileged": false
  }
}
```

## Campos

- `id`: identificador estable, minúsculas, números y guiones.
- `name`: nombre visible.
- `category`: categoría funcional.
- `description`: resumen para tarjeta.
- `difficulty`: lista con `easy`, `medium`, `hard`.
- `tags`: etiquetas de búsqueda.
- `owasp`: referencias OWASP Top 10.
- `language`: lenguaje principal.
- `framework`: framework principal.
- `defaultPort`: puerto sugerido.
- `composeFile`: archivo Compose relativo a la carpeta.
- `entryUrl`: ruta inicial.
- `hasHints`: indica si hay `hints.md`.
- `hasSolution`: indica si hay `solution.md`.
- `flags`: flags esperadas para progreso manual.
- `users`: usuarios ficticios opcionales.
- `services`: servicios públicos o internos.
- `learningGoals`: objetivos didácticos.
- `objective`: objetivo mostrado por la app.
- `safety`: controles de seguridad local.

## Validaciones aplicadas

La app rechaza laboratorios con:

- Campos obligatorios ausentes.
- `id` con caracteres no permitidos.
- `safety.localOnly` distinto de `true`.
- `safety.privileged` igual a `true`.
- Compose con `privileged: true`.
- Compose con `network_mode: host`.
- Montajes de `docker.sock`.
- Montajes sospechosos de rutas sensibles del host.
