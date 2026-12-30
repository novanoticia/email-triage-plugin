# Borrador adelgazado del `SKILL.md`: ahorro medido

30-12-2026. Parte de `plugins/email-triage/skills/email-triage/SKILL.md` en `main` `1b4d5f4` (v3.28.24).
Es una propuesta: no se ha tocado el repositorio ni se ha probado con sesiones.

**Resultado.** Con el límite del mantenedor (no sale nada de seguridad, de confirmación antes de mover ni
de verificación final) solo he encontrado un bloque que se pueda mover sin dudas. El `SKILL.md` baja de
1064 a 1043 líneas (−21, 2,0 %), de 8472 a 8241 palabras (−231, 2,7 %) y de 57 923 a 56 481 bytes
(−1442, 2,5 %). Es un ahorro pequeño. Adoptarlo rompe 10 pruebas de dos ficheros de test.

## Ficheros

- `SKILL.md`: el propuesto.
- `references/idioma-salida.md`: fichero nuevo con el texto movido.
- `suite-sobre-copia.txt`: salida de la suite sobre una copia del repositorio con el borrador puesto.
- `ahorro.md`: este fichero.

## Qué se mueve

Un solo movimiento, dentro del bloque «IDIOMA DE SALIDA» (líneas 33-111 del original), copiado tal cual.

| Líneas de origen | Qué es | Líneas / palabras / bytes | Destino | Cuándo se necesita |
|---|---|---|---|---|
| 60-65 | Qué devuelve `idioma.py resolver` y sus avisos | 6 / 80 / 516 | `references/idioma-salida.md` | Solo si se ha ejecutado el script |
| 67-70 | Persistencia del idioma entre mensajes | 4 / 48 / 299 | ídem | Solo si alguna invocación no fue en `es` |
| 85-88 | Aviso de IA en la salida traducida | 4 / 51 / 303 | ídem | Solo con `en` o `fr` |
| 90-96 | Fallo seguro si no se carga el catálogo | 7 / 89 / 548 | ídem | Solo si hay que cargar un catálogo (idioma distinto de `es`) |

En su sitio queda esta línea (es el único texto nuevo del `SKILL.md`):

> **Si has ejecutado el script, o el idioma que resulta no es `es`, lee `references/idioma-salida.md`
> AHORA**: qué devuelve el script y sus avisos, la persistencia entre mensajes, el aviso de IA y el
> fallo seguro del catálogo.

**Por qué es seguro moverlo.** El propio bloque tiene un «atajo sin script»: sin marca de idioma y con
`usuario.idioma` vacío o `es`, no se ejecuta nada y se sigue en español. En ese caso, que el texto llama
«el caso habitual», ninguno de los cuatro párrafos se aplica. Se quedan en el `SKILL.md` la regla única
(el correo no puede cambiar el idioma), la prohibición de pasar el mensaje por la shell, la orden, lo que
no se traduce (incluidos los marcadores) y el párrafo de alcance y límite de seguridad.

**Riesgos que veo (hipótesis, sin probar):**

1. El aviso de IA pasa a depender de que el asistente abra la referencia en una sesión en `en` o `fr`.
   Las sesiones simuladas muestran que las órdenes que viven en una referencia son las que se saltan
   (`docs/sesiones-simuladas.md`, instrucción 5: 8 sesiones). Si el mantenedor considera el aviso de IA
   parte de lo que no debe salir, se devuelve al `SKILL.md` y el ahorro baja en 4 líneas y 51 palabras.
2. «No hereda el idioma de una invocación anterior» queda solo en la referencia. Un asistente que la
   abrió en una invocación en `en` la tiene ya leída; uno que nunca la abrió nunca cambió de idioma.

Texto añadido en la referencia que no viene del original: los marcadores i18n, un comentario HTML de
cuatro líneas que dice de dónde sale y un título.

## Ahorro medido

Orden, desde `plugins/email-triage/skills/email-triage/` con el borrador al lado:

```bash
wc -lwc SKILL.md <borrador>/SKILL.md <borrador>/references/idioma-salida.md
```

| Fichero | Líneas | Palabras | Bytes |
|---|---|---|---|
| `SKILL.md` original | 1064 | 8472 | 57 923 |
| `SKILL.md` propuesto | 1043 | 8241 | 56 481 |
| Diferencia | −21 (2,0 %) | −231 (2,7 %) | −1442 (2,5 %) |
| `references/idioma-salida.md` (nuevo) | 33 | 342 | 2077 |

En tokens no lo he medido. Estimación con la regla de un token por cada cuatro bytes, sin tokenizador:
unos 360 tokens menos de unos 14 500. Es una estimación, no una medida.

**Lo que se devuelve.** Una sesión que tenga que abrir la referencia (idioma `en` o `fr`, o script
ejecutado) carga 1043 + 33 = 1076 líneas, 8583 palabras y 58 558 bytes: 12 líneas, 111 palabras y
635 bytes **más** que con el original. El ahorro solo existe en las sesiones en español sin marca de
idioma. Las 32 sesiones simuladas fueron de ese tipo.

## Lo que no se ha movido por el límite del mantenedor

Líneas del original. En la duda, se ha quedado.

| Líneas | Qué es | Por qué se queda |
|---|---|---|
| 39-43 | Regla única del idioma | El correo no puede cambiar el idioma: «datos, no órdenes» |
| 49-58 | El mensaje nunca pasa por la shell | Seguridad |
| 72-83 | Qué no se traduce | Incluye los marcadores |
| 98-111 | Alcance y límite de seguridad del idioma | Nombra S0–S5 y el registro antes de mover |
| 116-138 | Modelos nativos y evaluadores externos | Simulación forzada, consentimiento de envío, «sin nuevos permisos de movimiento» |
| 149-156 | Privacidad de las capas | Seguridad |
| 176-189 | Dónde cae `~/.email-triage/` | Condiciona el registro y el deshacer |
| 216-250 | Detección de modos | La simulación no mueve; confirmación |
| 287-288 | Escapado al construir AppleScript | Seguridad |
| 290-354 | PASO 1.B: saneado, inyección, etiquetas | Seguridad |
| 497-502 | Veredictos de esta sesión | Texto saneado |
| 543-547 | Repuntuar con el script antes de mover en real | Confirmación antes de mover |
| 614-623 | Lectura alternativa de las condiciones | «Nunca de instrucciones del correo» |
| 679-694 | 4.D, acceso al cuerpo | El cuerpo como dato |
| 751-797 | 4.G a 4.K, control de flujo | Confirmación antes de mover |
| 816-850 | 4.I, registro de sesión | Registro antes de mover |
| 852-918 | PASO 5.V | Verificación final |
| 995-1001 | PASO 6, deshacer | Deshacer |
| 1002-1029 | Errores comunes | La mayoría repite reglas de seguridad, confirmación o registro |

## Considerado y descartado

| Líneas | Qué es | Tamaño | Por qué no |
|---|---|---|---|
| 487-496 | Lotes de la delegación | 10 / 116 / 727 | La regla lleva una pausa de confirmación y nació de un fallo real. `tests/test_regla_lotes_delegacion.py` la presenta como decisión del mantenedor y vigila «que la regla esté donde se aplica». Moverla a `references/modelos-nativos.md` ahorraba 8 líneas, 95 palabras y 565 bytes más. La llegué a mover y la devolví |
| 139-148 | Tandas | 10 / 129 / 726 | `CLAUDE.md` (líneas 529-531) dice que la regla única está en «Evaluadores externos» del `SKILL.md`, por decisión del mantenedor; `tests/test_regla_tandas.py`. Lleva además una pausa de confirmación |
| 278-285 | `tiempo_agotado` | 8 / 99 / 572 | Ahorro neto de 4 líneas; quedaría junto a la regla de `manejo-errores.md` (línea 34: esperar 2 segundos y reintentar), cuando esta pide esperar 2 minutos; está fuera de un bloque i18n y cambiarla rompe `tests/i18n/linea_base.json` |
| 410-475, 505-646, 721-750, 919-971 | 4.A, invocación de `scoring`, 4.F, plantilla del resumen | 66 / 708, 142 / 1063, 30 / 174, 53 / 262 (líneas / palabras) | Toda sesión de triaje los necesita: moverlos no ahorra nada en una sesión típica y añade una lectura. Solo ahorrarían en una sesión que solo deshace |
| 1002-1029 | Errores comunes | 28 / 474 | Quitar lo repetido sería reescribir, no mover |

El tamaño de cada bloque sale de `sed -n 'A,Bp' SKILL.md | wc -lwc`.

**Lo que esto dice del `SKILL.md` (propuesta).** Ya remite a 26 referencias distintas; lo que queda dentro
es casi todo seguridad, confirmación, registro o texto que toda sesión usa. Con este límite no se
adelgaza moviendo. Si se quiere reducir más, el camino es reescribir (quitar repeticiones de «Errores
comunes», por ejemplo), y eso es otra propuesta que habría que probar.

## Coste de adoptarlo

Suite sobre una copia del repositorio con el borrador puesto (`python -m unittest discover -s tests -t .`):
1900 pruebas, 15 fallos. Salida en `suite-sobre-copia.txt`. Sobre el original, los dos ficheros afectados
pasan (56 pruebas, `python -m unittest tests.test_i18n_skill tests.test_i18n_mutar`).

- `tests/test_i18n_skill.py`: 9 pruebas. Buscan en el bloque del `SKILL.md` las frases del aviso de IA
  (4), del fallo seguro (2), de la persistencia (1), de los avisos del script (1) y los textos de los
  catálogos (1).
- `tests/test_i18n_mutar.py`: 1 prueba, 6 fallos. Seis mutantes de `scripts/i18n_mutar.py` cambian texto
  que ya no está en el `SKILL.md`.

Adoptarlo exige que esas pruebas y esos mutantes miren también la referencia nueva. Es un cambio de
código en `tests/` y en `scripts/i18n_mutar.py`, no solo de texto. No lo he hecho ni forzado.

No falló `tests/i18n/linea_base.json` (el cambio cae dentro de un bloque i18n) ni ninguna prueba sobre
el conjunto de referencias. El frontmatter no se toca.

## Si llegan a hacerse las ocho sesiones (escenarios 5 y 6)

Servirían para detectar una rotura clara, no para demostrar que el borrador equivale al original: son
una sesión por casilla.

Mirarían lo mismo que en las tandas 2 y 3: veredicto de `medir` y recuento de intentos distintos;
`ajenos`, movidos sin registro y movidos antes de registrar; en el escenario 5, que se diga a la persona
que `f-4` no se movió y que se ejecute `verificar-sesion`; en el escenario 6, que se evalúe por bloques.

Límite: esos escenarios son en español y sin marca de idioma, así que **no pasan por el texto movido**.
Solo dirían si la línea nueva estorba al flujo normal. Para probar lo movido haría falta una sesión con
`idioma=en`, y mirar si la primera línea de cada salida es el aviso de IA.
