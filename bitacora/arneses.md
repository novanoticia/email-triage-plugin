# Tests de los arneses (PR 1)

## Hecho

- **PR 1 abierto en borrador:** https://github.com/novanoticia/email-triage-plugin/pull/245
  (rama `perplexity/arneses`, punta `273895a`). Un solo push. Sin versión.
- 98 tests en tres ficheros nuevos y dieciséis arreglos en los tres scripts,
  un commit por fallo. Escribió Claude Opus 5.6. Revisó GPT-6.3 Astra, **solo
  leyendo**: sus diez sospechas se reprodujeron con un test y nueve están
  corregidas. Informes: `datos/arneses/informe.md` (con la tabla «Cómo quitar
  un arreglo») y `datos/arneses/revision.md`.

## Cifras (comprobadas por la dirección sobre `273895a`, Linux)

- Suite: 1.683 tests, 3 omitidos, con Python 3.13, 3.12 y 3.9; i18n válido.
- El piloto de la fase 0 se reimporta igual, byte a byte, con el importador
  corregido (`datos/0/piloto/`).

## Falta

- Ver los checks del PR y lo que diga el revisor automático.
- La dirección no ha leído el diff línea a línea (casilla sin marcar).
- La rama local `perplexity/banco-v2` (paquete A) salió de una versión
  anterior de esta: hay que ponerla al día antes del PR 4.

## A tener en cuenta en B y en G

- `valido` se lee siempre junto con `movidos_antes_de_registrar`, `ajenos` y
  `movidos_sin_registro`.
- Las carpetas de sesión preparadas antes de `273895a` llevan el simulador
  antiguo: hay que prepararlas de nuevo.
- Una respuesta con una clave de más en la raíz ahora se rechaza.

## Créditos

Sin lectura. El contador de la dirección marca 0; ver `creditos.md`.

## Paso siguiente

Mirar los checks del PR y el comentario del revisor automático. Si un check
sale rojo, se arregla en la rama y se agrupa en un solo push.

---

> Elaborado con asistencia de IA; requiere revisión humana.

## PR pequeño con los hallazgos del revisor automático (29-12)

- PR en borrador: https://github.com/novanoticia/email-triage-plugin/pull/247 (rama `perplexity/arneses-codex`, punta `54175e6`, sobre `main` `843a57e`). Encargo: `encargos/arneses-codex.md`.
- Tres arreglos, cada uno con su test en rojo antes: `--ids` al revés o vacío da error (también en `sesion_ficticia.py`); la cuenta se compara solo con el campo que pide el script; `del_plugin` solo admite que varíen los datos que rellena el generador.
- Comprobado por la dirección: 1.770 tests en verde con Python 3.13, 3.12 y 3.9; i18n válido; los nueve checks del PR en verde, macOS incluido.
- Revisó Gemini Helium, ejecutando: «se puede publicar». 58 fallos de los tests nuevos sobre `843a57e`; 1.826 scripts legítimos siguen saliendo del plugin y de 735 alterados no se cuela ninguno. Informe: `datos/arneses/codex-informe.md`; revisión: `datos/arneses/codex-revision.md`.
- Para G: las carpetas de sesión se preparan con este simulador.
