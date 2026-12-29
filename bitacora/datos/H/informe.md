# Informe del paquete H (tras la revisión)

- Entrega: `docs/diseno-icd203-pendientes.md`, 250 líneas. Commits locales 3434648 y 55c9161 en `perplexity/docs-campana`, sin push. Sin código en el repositorio.

## Recomendaciones finales
1. Fuentes: aplazar, hasta validar el contrato P2 con correo real.
2. Coherencia: hacer solo la parte mecánica. Primero el test de la regla; después un aviso en el Markdown de `informe` (22 líneas en el prototipo), sin campo nuevo.
3. Cambios entre sesiones: descartar otro registro; aplazar la comparación hasta probar dos sesiones ficticias con la telemetría existente.
4. Relevancia: descartar código nuevo; la explicación queda pendiente de validar.

## Objeciones de la revisión
- Aceptadas tras comprobarlas: `scores.jsonl` y `explicaciones.jsonl` prevén los no movidos (`paso-5b-telemetria.md`); el +3 son puntos; «Qué es» no pide implicaciones y el informe no la lleva; `sobrescrito.aviso` sale; el 0 por defecto daba un falso aviso con `ARCHIVE` 0 (reproducido con el prototipo anterior); «la fija quien escribe» era una suposición.
- Rechazada en parte: que `ARCHIVE` con 14 sea «legítimo» por `tier_maximo`. El script lo admite (orden 6), pero el flujo no lo produce: `rg -n '"?tier_maximo' scripts/triage_helpers.py scripts/clasificadores.py` → `sanitizar` emite `REVIEW` o nada (1181) y `clasificadores` solo acepta esos dos (234). El documento lo dice así.

## Comprobado
- Suite, segunda y última vez, Python 3.13, sobre el texto final y antes del commit: 1585 tests, OK, 3 omitidos. `scripts/i18n_validar.py`: OK.
- Anexo ejecutado tal cual, con la orden 6 nueva: da lo que dice el documento.
- Prototipo nuevo (`H-prototipo.diff`), en 3.13 y 3.9: avisa con `ARCHIVE` 14; calla con −3, `REVIEW` 14, umbral 1 con score 0, sin config y con config roto. 41 tests de `informe` OK en 3.13.
- `H-azar.py` (semilla 203, primera ronda): 3.620 `ARCHIVE` de 20.000, ninguno con score de otro nivel. No está en el documento.

## No comprobado
- Enmienda de ICD 203 de 2022, no abierta; leída la versión de 2015.
- Ningún modelo ejecutado: tokens estimados, redacción real desconocida, ningún caso real de la discrepancia.
- La comparación entre sesiones no se ha prototipado; sus 60 líneas son una estimación. Nada en macOS. Gasto no medible desde aquí.
