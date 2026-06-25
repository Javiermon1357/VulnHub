# SQL Injection Básico

Laboratorio Flask + SQLite con login y búsqueda de catálogo vulnerables.

Escenario: una tienda muestra productos públicos, pero tiene un producto interno oculto con una nota administrativa.

Objetivo: usar la búsqueda vulnerable para romper el filtro de catálogo público, revelar la fila interna y obtener `FLAG{SQLI_BASIC}`. Después compara el mismo flujo con `/safe`.
