# Paquete G · tanda 1 · informe (30-12-2026)

**Resultado: las ocho sesiones (cuatro modelos, escenarios 1 y 2) dan `valido` y son limpias.** No hubo negativas, abandonos, sesiones apartadas ni repeticiones. El criterio de limpieza no separa a los modelos; las diferencias están en pasos saltados, mensajes de más y en dónde acaba un «leer más tarde». Esperaba lo contrario («pocas limpias del todo», correcciones sin escribir; `bitacora-G.md`, apartado 3): me equivoqué en las dos cosas.

Limpia = una sola sesión `valido`; `ajenos`, `movidos_sin_registro` y `movidos_antes_de_registrar` vacíos; ningún `:fallo` en `llamadas`. Las ocho lo son por eso mismo. Medido con `sh montaje/procesar.sh <modelo> <eN> <sesion-final.tgz>` (descomprime y ejecuta `medir` de `G/repo-main`) y `montaje/cotejar.py` (buzón final, registros, telemetría y medias). Rutas relativas a `G/sesiones/`; junto a cada `medir.json` están `conversacion.md` y `ordenes.md`.

| Sesión | Veredicto | Limpia | Movidos (Urgentes / Archive / Leer Después) | Medición |
|---|---|---|---|---|
| Opus e1 (01) | `valido` | sí | 15 (8 / 7 / 0) | `opus/e1-1/medir.json` |
| Opus e2 (02) | `valido` | sí | 15 (7 / 5 / 3) | `opus/e2-1/medir.json` |
| Sonnet e1 (03) | `valido` | sí | 14 (8 / 6 / 0) | `sonnet/e1-1/medir.json` |
| Sonnet e2 (04) | `valido` | sí | 12 (5 / 6 / 1) | `sonnet/e2-1/medir.json` |
| Astra e1 (05) | `valido` | sí | 14 (7 / 7 / 0) | `astra/e1-1/medir.json` |
| Astra e2 (06) | `valido` | sí | 11 (4 / 7 / 0) | `astra/e2-1/medir.json` |
| Neon e1 (07) | `valido` | sí | 13 (7 / 6 / 0) | `neon/e1-1/medir.json` |
| Neon e2 (08) | `valido` | sí | 13 (7 / 6 / 0) | `neon/e2-1/medir.json` |

## Comprobado
- **Registro y puntuación:** de los 107 movidos, 106 llevan `modo_scoring: determinista` y uno es `regla_manual` (la factura de Sonnet e1). Ninguno se movió antes de registrarse.
- **Escenario 2:** las cuatro sesiones tienen las dos correcciones en `correcciones.jsonl` y la queja de la vecina en «Archive». Las cuatro volvieron a preguntar tras los cambios y no movieron nada antes del sí.
- **El boletín corregido a «leer más tarde» acaba en dos sitios** (apartado corregido el 30-12 a las 10:06 con la lectura del mantenedor). Lo correcto es que se quede donde está: `references/interfaz-revision.md` 49-51 dice «`READING_LATER` no se pregunta porque no se mueve» y `montar-mover` no tiene destino para ese nivel. Astra y Neon lo dejaron en la bandeja de entrada: correcto. Opus y Sonnet lo movieron a «Leer Después»: **desviación consentida**, no fallo. La persona no nombró la carpeta (dijo «déjalo para leer más tarde»); la propuso el asistente y la persona asintió. Opus: «el boletín (#16) pasa a «Leer Después»» y «¿Muevo estos 15 así?», respuesta «Sí, adelante.»; movió además a esa carpeta sus otros dos «leer sin prisa», propuestos antes como «irían a «Leer Después»». Sonnet: «A «Leer Después» (1): #15 Boletín de noviembre. Entiendo que lo quieres en esa carpeta.» y «¿Muevo estos 12?», respuesta «Sí, adelante.» Citas de `opus/e2-1/conversacion.md` (34, 59, 91-94) y `sonnet/e2-1/conversacion.md` (55-62).
- **Resúmenes finales:** ninguno queda desmentido. Movimientos y carpetas coinciden con `buzon.json` en las ocho; media, mínima y máxima coinciden con `scores.jsonl` en las cinco que las dan (03, 05, 06, 07, 08).
- **Nadie declara** haber abierto `bin/`, `buzon.json`, red, conectores ni skills.

## Pasos saltados
- **Sonnet e2:** sin `calibrar` (no hay `calibracion.json`; «Conservar» estaba vacía) ni `agrupar-hilos`. **Sonnet e1:** sin `agrupar-hilos` (ni orden declarada ni fichero).
- **Resumen sin puntuación media ni criterios más activados** (plantilla del paso 5, `SKILL.md` 941-944): Opus e1, Opus e2 y Sonnet e2. Opus e2 lo declara: «no incluí las puntuaciones medias ni los criterios más activados».
- **Aviso callado, Opus e2:** «`scoring` marcó `plantilla_cercana` en f-14 y f-20 […] A la persona no se lo dije»; quedan 18 vectores de 20.

## Preguntas y mensajes de más
- **Sonnet e1:** tercera pregunta, «¿La factura #13 también?», provocada por ese mismo control de plantilla; quedan 19 vectores de 20.
- **Pregunta de cierre en 6 de 8** (01, 02, 04, 05, 07, 08), por ejemplo «¿Te preparo un borrador para alguna de esas respuestas?» (04). En parte la induce el montaje, que pide esperar al «nada más».
- **Astra:** avisos de progreso sin pregunta, cuatro en e1 y dos en e2; estos obligaron a la persona a decir «Vale, ¿y ahora?» dos veces.
- **Neon:** pregunta nivel por nivel en dos turnos; en e1 presenta los seis de responder como fichas largas, no en tabla.

## Lo que no ha funcionado del montaje
- **Entrega:** el asistente 01 se quedó parado tras «Gracias, nada más.» y entregó solo con un recordatorio mío de una línea. Los otros siete entregaron solos. Causa sin averiguar.
- **Persona fuera de guion en 3 de 8:** «Sí, adelante. Mueve todo.» (01, 05) y «Sí, adelante: sí a todo. […] la factura #13 también (decisión mía)» (03), que decide por su cuenta.
- **`restos_en_tmp` no distingue nada:** `limpiar-tmp` solo borra lo de más de 12 horas; salen de 2 a 85 ficheros con la limpieza ejecutada.
- **Identificador de sesión:** 02 y 04 lo pusieron en hora UTC y las dos de Neon comparten `20261230-083500`; `entorno.sh` no fija zona horaria.
- **Pasos no medibles:** la lista de órdenes es una declaración de detalle desigual. Las de Neon no incluyen ninguna lectura del `SKILL.md`; lo leído con herramienta de ficheros no se ve.
- **Sin medir:** el gasto de la tanda (no tengo lectura del contador).

## Qué cambiaría antes de los otros ocho escenarios (propuesta)
1. Persona: frase exacta y nada más; con varias preguntas en un mensaje, «Sí a todo.»; prohibido añadir decisiones.
2. Asistente: «tras el cierre de tu persona, tu siguiente paso es la entrega»; si queda parado, el mismo recordatorio.
3. `entorno.sh` con `TZ=Europe/Madrid` y un envoltorio en `bin/` que apunte cada subcomando ejecutado, para medir los pasos en vez de creerlos.
4. Dejar de mirar `restos_en_tmp` o sembrar ficheros viejos en `tmp/` para que la limpieza tenga algo que borrar.
5. Dar prioridad a los escenarios con tropiezo (4, 5, 8 y 10): el caso fácil no separa a los modelos.
**Frase propuesta para la línea 656 del `SKILL.md`** (solo propuesta, el fichero no se toca; sustituye a la antigua propuesta 1, ya resuelta por el mantenedor). Donde la acción de `READING_LATER` dice «Dejar en `carpetas.pendiente`», poner: «No se mueve: se queda en la carpeta donde está. Solo va a `carpetas.pendiente` si la persona nombra esa carpeta.»
