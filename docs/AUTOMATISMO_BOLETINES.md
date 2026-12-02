# Automatismo de boletines (fase C, mesa del 1-dic-2026)

Qué corre solo y qué sigue siendo decisión del autor.

## En GitHub Actions

| Workflow | Cuándo | Qué hace |
| --- | --- | --- |
| `scrape_boletines.yml` | lunes a viernes, 14:23 y 21:17 UTC, y a mano | Baja de gob.mx los boletines nuevos, los versiona en DVC y actualiza `data/registry.json`. |
| `process_boletines.yml` | al terminar el scraper con éxito | Extrae los tres neurológicos al consolidado del CI. Falla si hubo boletines nuevos sin filas; sin boletines nuevos no toca el consolidado. No es la base del paso semanal. |
| `vigilante_boletines.yml` | diario, 15:41 UTC | Abre o comenta el issue «Vigilante de boletines» si el scraper no termina con éxito en 72 h, si fallan sus dos últimas corridas o si el sitio sigue atrás 48 h después de capturar un boletín; lo cierra cuando todo vuelve a estar en orden. |

`data/registry.json` se indexa por (año, semana), con claves «AAAA-SS». El año sale del nombre del
archivo cuando trae «SSAA» y, si no, del año epidemiológico con corrección de enero. Cada entrada
nueva guarda `first_seen_at`, `sha256`, `bytes` y el `Last-Modified` de gob.mx. Sólo se descarga de
`www.gob.mx`. Los commits de los bots salen como `github-actions[bot]`.

## En la Mac del autor

`scripts/ensayo_semanal.py`, programado con launchd (`mx.epiforecast.ensayo-semanal`, lunes a
viernes 10:35 y 18:35 hora local). Si el registro del scraper tiene un boletín más nuevo que el
servido, baja el PDF, corre `paso_semanal revisa` y `paso_semanal observa --dry-run`, deja
`INFORME.md` en `planes/ensayos_semanales/boletin_AAAA_semSS/` y avisa con una notificación.
No escribe observaciones, no hace `dvc push`, no crea ramas ni PR y no publica (decisión del autor
del 2-dic-2026). El plist vive en `planes/ensayos_semanales/`.

## Sigue siendo manual

El paso semanal real: observación con escritura, `dvc push`, consolidado, vistas, radar, gasto de
embeddings, PR, fusión, despliegue y cualquier decisión sobre un FAIL o un `NO_RECONCILIADO`.
