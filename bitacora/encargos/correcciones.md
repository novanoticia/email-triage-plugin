# Encargo — PR 8, correcciones (v3.28.24)

Rama `perplexity/correcciones`, copia `/home/user/workspace/campana/wt-corr`,
sale de `main` (`843a57e`, v3.28.23). Sin push. La versión (3.28.24, con
`./scripts/bump-version.sh` y changelog) y la línea base de i18n se hacen al
final, cuando estén todos los arreglos: de momento, solo tests y arreglos.

## Primer caso, del mantenedor (29-12, 10:33)

HTML con «El lun, 5 dic 2026 a las 10:00, Ana escribió:<br>» (o una cabecera
de Outlook), debajo citas con `&gt;` y debajo la respuesta. La respuesta se
pierde como `cita_sin_marcar`. En francés y con cabecera de Outlook en
español, la 3.28.22 la conservaba. Sin hora en la atribución funciona bien.

- Reproduce primero, con órdenes, en la 3.28.22 (`59456ad`), en `main` y por
  idioma (es, en, fr, de, it), con atribución con y sin hora y con cabecera de
  Outlook; di en cuáles se pierde la respuesta y en cuáles ya se perdía.
- Test primero (que falle en `main`), después el arreglo mínimo.
- Condiciones del saneado, las de siempre: huella `fbf2b22f12dc2a2c434d`, 0 de
  132 correos cambian, S0 no detecta menos, resaneado estable (también con y
  sin asunto), tiempo con 100.000 caracteres, suite con 3.13 y 3.9. Los
  límites que el mantenedor aceptó en el PR 244 no se tocan, y ningún reenvío
  explícito pierde lo reenviado: repite `informes/revision-D4.py` a `D7.py` y
  tu `azar.py`.

Entrega: informe en `/home/user/workspace/campana/informes/correcciones.md`
(se irá ampliando con cada arreglo) y un mensaje de ocho líneas a `/root`.
