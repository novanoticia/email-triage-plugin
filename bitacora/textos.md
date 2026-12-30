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

## Retoques pedidos por el mantenedor (30-12, 16:01)

Cuatro órdenes tras revisar el PR, en un solo push (`9260ed5` a `2a6dbbc`), sin sesiones nuevas. Sigue siendo la 3.28.26.

1. **Remitente ignorado (4.D):** se queda donde está; se nombra en una línea aparte, fuera de las preguntas por nivel; un «sí a todo» no lo mueve, solo una petición expresa, como regla manual.
2. **Regla de cobertura (4.B):** aceptada. El comentario de `config.yaml` (396-397) dice ya lo mismo. En la descripción del PR consta que `registrar` rechaza como triaje un movimiento con `criterios_sin_evaluar` (comprobado con un registro inventado: `ok: false`, nada escrito).
3. **Ficha completa:** cambio de criterio. `REPLY_NEEDED` va en la tabla como los demás y la ficha de 4.F sale solo con `detalle #N`. Cambian 4.G, 4.K, `interfaz-revision.md`, la prueba y el CHANGELOG.
4. **Rutina:** un correo con `lectura_aplicada` no se mueve, aunque supere `umbral_mover`.

- Escribió Claude Opus 5.6, con la prueba antes que el texto; revisó GPT-6.3 Astra: «se puede publicar», sin bloqueos. Límite que señala: son pruebas de texto y dejan pasar una negación antepuesta.
- Comprobado por la dirección sobre `2a6dbbc` (`datos/textos/comprobar-retoques.txt`): 1.936 pruebas, 3 omitidas, ningún fallo, con Python 3.13, 3.9 y 3.12; i18n válido; anexo A con la huella de siempre.
- `SKILL.md`: 8.456 palabras (8.426 antes de los retoques; 8.472 en `main`).
- Dudas de quien escribió, en las notas del PR: `lectura_aplicada` solo sale cuando cambia el nivel; con `contrato_p2` la confianza y los supuestos van en la ficha; `paso-1c-hilos.md` conserva un formato largo.
- Sin probar: ninguna sesión ha ejercitado estos cuatro retoques.
