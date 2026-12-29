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

## Créditos

Sin lectura. El contador de la dirección marca 0; ver `creditos.md`.

## Paso siguiente

Mirar los checks del PR y el comentario del revisor automático. Si un check
sale rojo, se arregla en la rama y se agrupa en un solo push.

---

> Elaborado con asistencia de IA; requiere revisión humana.
