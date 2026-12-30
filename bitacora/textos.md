# Textos (PR #252, v3.28.26)

30-12-2026. Pedido por el mantenedor a las 13:52, con dos decisiones suyas de las 14:53: un PR en borrador desde `main`, rama `perplexity/textos`, solo instrucciones.

## Qué lleva

Cinco textos que las sesiones simuladas mostraron que se leían de dos maneras o no describían lo que hace el plugin: `gate-cuerpo` pasa a opcional y queda la regla de no leer a remitentes ignorados; cada `REPLY_NEEDED` se muestra siempre con la ficha completa, salvo en modo veloz; una sola regla para las dos rutas del desglose, sin borrado a mano; `READING_LATER` no se mueve; y la etiqueta `[cuerpo no legible]` recoge los textos cortos. `agrupar-hilos` y `calibrar` son incumplimiento y no se añade texto. El `SKILL.md` baja de 8.472 a 8.426 palabras.

## Cómo se hizo

- Escribió Claude Opus 5.6; revisó GPT-6.3 Astra, con contexto limpio y sin escribir, en dos vueltas (`datos/textos/revision.md`). Tabla literal de antes y después en `datos/textos/informe-escritor.md`.
- **Parada por una decisión del mantenedor.** Quien escribía comprobó antes de tocar el desglose que la ruta única en `desgloses/` conservaría el desglose aunque `guardar_desglose` sea `false`, el valor por defecto. Se le preguntó y decidió mantener las dos rutas, con una sola regla (`cambios.md`, punto 65).
- **La revisión encontró un fallo que bloqueaba:** el texto nuevo de 4.D mandaba leer el cuerpo de todos menos los ignorados y había perdido la condición «cuando se dispone del extracto», en contra de `puntuacion.leer_cuerpo: false`. Arreglado. También reforzó la prueba nueva, que dejaba pasar 15 reversiones.
- **Un cambio de sentido que no estaba pedido expresamente,** y que se le lleva al mantenedor en el PR: la regla de cobertura de 4.B pasa de «los 13 core siempre, los 17 restantes cuando el correo lo amerita» a «todos los activos, salvo en modo veloz y sin cuerpo evaluable». El texto de `main` se contradecía, y `scoring` avisa cuando faltan los 17, pero no rechaza.

## Comprobado por la dirección

`./comprobar_rama.sh wt-textos textos2` sobre `e946ad2` (`datos/textos/comprobar.txt`): 1.933 pruebas y 3 omitidas con Python 3.13, 3.9 y 3.12; i18n válido; anexo A con la huella de siempre. En `main` son 1.922. Ninguna prueba existente editada; `triage_helpers.py` solo cambia la línea de versión. Un solo push.

## Sin comprobar

Que los modelos cumplan mejor estos textos. Para eso van ocho sesiones con esta rama (escenarios 1 y 6), cuyos criterios se escribieron antes (`G.md`).
