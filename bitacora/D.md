# Paquete D — saneado: cortes, citas y tiempo

## Hecho

- **PR 6 abierto en borrador:** https://github.com/novanoticia/email-triage-plugin/pull/244
  (rama `perplexity/saneado`, punta `7379930`, v3.28.23). Un solo push.
- Escribió Claude Opus 5.6; revisó GPT-6.3 Astra en tres vueltas. Informes:
  `datos/D/informe.md` y `datos/D/revision.md`.

## Cifras (comprobadas por la dirección sobre `7379930`, Linux)

| Qué | `main` | Rama | Orden |
|---|---|---|---|
| Contenido útil perdido (anexo A) | 12 de 12 | 0 de 12 | `python ../reproducir.py` |
| Texto antiguo que entra (anexo A) | 6 de 6 | 0 de 6 | la misma |
| Legítimos marcados por S0 / ataques no detectados | 14 de 14 / 10 de 10 | igual | la misma |
| Huella del saneado de los 132 correos | `fbf2b22f12dc2a2c434d` | igual | `python bitacora/datos/0/huella_saneado.py` |
| Suite | 1.585 | 1.624, 3 omitidos, con 3.13, 3.12 y 3.9 | `python -m unittest discover -s tests -t .` |
| Líneas cambiadas fuera de tests | — | 398 (límite 400) | `git diff --numstat main..HEAD` |

## Falta

- Ver los checks del PR y lo que diga el revisor automático.
- Decisiones del mantenedor, en las notas del PR: líneas sueltas con `>`,
  reenvío con comentario corto, Apple Mail frente a Gmail, y el umbral de
  «buena parte» en `SKILL.md`.
- Sin probar: macOS y correo real.

## Corrección pedida por el mantenedor (29-12)

El mantenedor revisó el PR 244 y encontró dos regresiones frente a `main`: formularios web y reenvíos con comentario de 30 caracteres o más (`cambios.md`, puntos 20 y 25; encargo en `encargos/D-correccion.md`). Sigue siendo la 3.28.23.

- **Resultado:** tres commits sobre `7379930`: `7a65312` (tests), `9090c2f` (arreglo, guía y changelog) y `408b964` (línea base i18n). 398 líneas fuera de tests frente a `main`.
- **Regla final, elegida por el mantenedor:** desde la primera marca explícita de reenvío, S1 no toca nada. Fuera de un reenvío, una cabecera `De:` sin marcas solo corta con fecha, destinatario y asunto, o con dos si hay guiones bajos antes o líneas con «>» después.
- **Cómo se llegó:** cuatro rondas de parches que interpretaban la cabecera del reenvío, cada una con un hueco nuevo encontrado por el revisor (línea «Responder a:», asunto partido, cita que entraba, `<br>` en cada línea). Se cambió de enfoque. Esos commits intermedios no se publicaron.
- **Tests cambiados, todos con permiso expreso:** los tres que fijaban el corte de un reenvío con comentario y los tres que fijaban el corte de las citas de dentro de un reenvío.

| Qué | Resultado | Dato y orden |
|---|---|---|
| Tests de `408b964` contra el código de `7379930` | 289 fallos contando subcasos, de 51 tests | `datos/D/correccion/rojo-7379930.txt`; copia de `7379930` con `tests/test_saneado_cortes.py` de `408b964` y `python3 -m unittest tests.test_saneado_cortes` |
| Suite en `408b964`, Python 3.13, 3.12 y 3.9 | 1.636 tests, 3 omitidos, OK | `python3 -m unittest discover -s tests -t .` |
| Anexo A | 0 de 12 y 0 de 6; tiempo en centésimas | `python ../reproducir.py` |
| Texto saneado de los 132 correos | idéntico; huella `fbf2b22f12dc2a2c434d` | `datos/0/huella_saneado.py` |
| Reenvíos generados con cabeceras forzadas (quien escribió) | 0 pérdidas de 15.000 | `datos/D/correccion/azar.py` y `azar.txt` |
| Revisión, ronda 7 (GPT-6.3 Astra) | «se puede publicar con arreglos»; S0 idéntico en 288 controles y 132 correos | `datos/D/correccion/revision.md` y `revision-D4.py` a `revision-D7.py` |

**Sin corregir, en los límites del PR:** el reenvío de Outlook con comentario y sin marca (los cinco idiomas); la marca de reenvío partida por una etiqueta dentro de la palabra (caso fabricado por el revisor; `main` lo conserva); el formulario con los cuatro campos; y que una marca de reenvío escrita en un ejemplo o una firma deja entrar el hilo entero. Sin probar: macOS y correo real.

## Créditos

Sin lectura. El contador de la dirección marca 0; ver `creditos.md`.

## Paso siguiente

Mirar los checks del PR y el comentario del revisor automático. Si un check
sale rojo, se arregla en la rama y se agrupa en un solo push.

---

> Elaborado con asistencia de IA; requiere revisión humana.
