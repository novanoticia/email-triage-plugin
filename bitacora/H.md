# Paquete H · Estándares ICD 203 pendientes

## Hecho

- `docs/diseno-icd203-pendientes.md` (250 líneas, sin código), en la rama local `perplexity/docs-campana`, commits `3434648` y `55c9161`, sobre `main` `59456ad`. Sin subir: irá en el PR 5 con los documentos de B y G.
- Escribió Claude Opus 5.6 (encargo en `encargos/H.md`). Revisó GPT-6.3 Astra, ejecutando las órdenes del documento: cuatro objeciones. Quien escribió las contrastó con el código: aceptó tres y media y corrigió el texto en una ronda. Informe en `datos/H/informe.md`, revisión en `datos/H/revision.md`.

## Recomendación de cada fila

| Fila de la P2 | Recomendación | Motivo en una línea |
|---|---|---|
| Calidad y credibilidad de las fuentes | Aplazar | Antes hay que validar el contrato P2 con correo real |
| Coherencia entre razones y nivel | Hacer solo la parte mecánica | Primero el test de la regla; después, un aviso en el Markdown de `informe` si un correo sale `ARCHIVE` con una puntuación de otro nivel. Sin campo nuevo. Prototipo de 22 líneas fuera del repositorio (`datos/H/H-prototipo.diff`) |
| Cambios respecto a sesiones anteriores | Descartar un registro nuevo; aplazar la comparación | La telemetría ya prevé los correos no movidos; falta probarlo con dos sesiones ficticias |
| Relevancia para el destinatario | Descartar código nuevo; explicación pendiente de validar | Ya está en el scoring; «Qué es» no pide implicaciones |

## Comprobado y sin comprobar

- **Comprobado (quien escribió y quien revisó):** las órdenes del anexo del documento reproducen el «antes»; `python3 -m unittest discover -s tests -t .` da 1.585 tests en verde y `python3 scripts/i18n_validar.py`, catálogos válidos, con el documento dentro. La dirección ha comprobado que la rama solo añade ese fichero.
- **Sin comprobar:** no se ejecutó ningún modelo, así que los tokens son estimaciones y no consta ningún caso real de la incoherencia; la enmienda de ICD 203 de 2022 no se pudo leer (se leyó la versión de 2015); nada en macOS.
- El aviso de incoherencia toca la salida de `informe`: lo decide el mantenedor.

## Créditos

Sin lectura propia del paquete; ver `creditos.md`.

---

> Elaborado con asistencia de IA; requiere revisión humana.
