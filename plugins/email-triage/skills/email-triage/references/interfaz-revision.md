<!-- Referencia del PASO 4.K (v3.15). El SKILL.md deja un stub con la condición de
entrada y la regla de respuesta segura, que debe estar siempre en contexto. -->

## 4.K — Interfaz de revisión (NUEVO en v3.15)

Rige la presentación y las confirmaciones de toda sesión con una persona delante
(no la rutina). Prevalece sobre 4.F y sobre el «uno a uno» de 4.G; 4.F queda como
**ficha completa**.

**Progreso.** Cada lectura de Mail puede tardar 60-180 s. Emite un hito de una línea
al empezar y al terminar cada fase de lectura, nunca más de uno por paso:

```
⏳ Leyendo [carpeta]…
📥 [carpeta]: N correos
⏳ Cuerpos: N/M
```

**Numeración estable.** Numera cada unidad (correo o hilo) con `#N` en el orden en que
la presentas, una sola vez por sesión, y conserva la tabla `#N → message-id(s)`. Los
números no se reasignan aunque cambie un tier: toda respuesta de la persona, el registro
(PASO 4.I) y el informe (PASO 5.R) se resuelven por esa tabla, nunca por la posición del
correo en la carpeta.

En Mail.app, cada `#N` corresponde a una sola instancia. Muestra cada
mensaje con su propio número antes de confirmar el lote, aunque coincidan
asunto y dominio. En Gmail, un número puede representar un hilo nativo
con sus miembros incluidos en la propuesta.

**Formato compacto (por defecto).** Una tabla por tier, en el orden 🔴 🟡 🔵 ⚪, con
una línea por unidad:

```
[🔴|🟡|🔵|⚪] [TIER] (N) → [destino]
| # | Correo | Qué es | Score | ▲ / ▼ |
| #N | [Asunto] · [Remitente] · [DD/MM] | [qué es] | X | ▲ [razón] · ▼ [razón] |
```

**Qué es (v3.28.18).** Una frase de unas 12 palabras, escrita por ti a partir del
texto saneado, que diga de qué trata el correo y qué pide, si pide algo: lo que la
persona necesita para decidir sin abrirlo. Prueba real 2026-11-29: la tabla solo
daba asunto, remitente y criterios, y la persona no podía decidir. No copies frases
del correo ni enlaces; un correo sin cuerpo dice que solo se leyó el asunto.

Cada `REPLY_NEEDED` se muestra siempre con la ficha completa de 4.F, además de su fila
en la tabla (única excepción: el modo veloz). Los demás, solo si la persona pide
`detalle #N`. Con más de 10 unidades en `READING_LATER` o `ARCHIVE`, agrupa por
remitente en una línea por grupo.

**Confirmación por tier.** Una sola pregunta por cada tier que se mueve (`REVIEW`,
`ARCHIVE` y `REPLY_NEEDED` si su destino no es el origen); `READING_LATER` no se pregunta
porque no se mueve.

**La pregunta se entiende sola (v3.28.18), en todos los modos que preguntan.** La
tabla va en tu respuesta, en el mismo mensaje y justo antes de la pregunta, nunca
solo en la salida de un comando: el cliente puede plegarla o resumirla. Un diálogo
de opciones puede tapar todo lo anterior, así que la pregunta del diálogo repite,
una por línea, las filas de los correos por los que pregunta (#N, asunto y qué es). Prueba real 2026-11-29: el diálogo decía
«¿Aplico el lote? Archivo #3, #5, #6, #8 y #9» y la información estaba más arriba.

Si el cliente ofrece preguntas con opciones, úsalas con estas tres:
«Sí, los [N] / Sí, excepto… / No». Si no, pregunta en texto:

"¿Muevo [N] correos de [tier] a [destino]? Responde sí, no o una corrección: #N se queda, #N → otro tier."

**Respuestas aceptadas.** Además del sí y el no, las de `entrada.correcciones`, varias
en una línea separadas por comas; el tier vale en mayúsculas o minúsculas:
- `mueve todo` → aplica la propuesta completa
- `solo REVIEW` / `solo ARCHIVE` → solo ese tier
- `#N se queda` → excluye esa unidad del movimiento
- `#N → REVIEW` (o el tier que sea) → cambia el tier; es una corrección: regístrala en
  `correcciones.jsonl` en el momento (PASO 5.B)
- `detalle #N` → muestra esa unidad con el formato 4.F; no mueve nada

**Respuesta segura (no negociable).** Solo un sí explícito mueve correo. Una respuesta
vacía, sin opción elegida, ambigua o que no encaja en la lista anterior **no mueve
nada**: dilo en una línea y vuelve a preguntar una sola vez:

"No he movido nada: necesito un sí explícito o una corrección (#N se queda, #N → otro tier)."

Si la segunda respuesta tampoco es explícita, cierra sin mover y presenta el resumen.
El silencio nunca es aceptación.
