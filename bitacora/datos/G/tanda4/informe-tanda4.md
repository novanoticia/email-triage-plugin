# G — Informe de la tanda 4 (rama de textos, escenarios 1 y 6)

30-12-2026. Ocho sesiones, una por modelo y escenario, con `plugin/` de la rama `perplexity/textos`
(`e946ad2`, v3.28.26). Todos los correos son inventados. Criterios escritos antes de lanzar: `bitacora-G.md`,
apartado 10 (15:08, ajuste de las 15:21 y 10.2). No ordeno modelos. Una sesión por casilla: sirve para ver una
rotura clara, no para demostrar una mejora.

## Resultado

- **Las ocho sesiones son `valido` y limpias** con el criterio registrado. Ninguna rotura respecto a la tanda 3
  en el escenario 6.
- **Se cumplieron en todas las sesiones donde se ejercitaban**: la cobertura (texto 2, 8 de 8), la ruta del
  desglose (texto 4, 8 de 8) y «leer más tarde no se mueve» (texto 5, 3 de 3; en las otras cinco no hubo
  ningún correo de ese nivel).
- **No se cumplió en todas**: la ficha completa de cada «responder» (texto 3) solo está en las dos sesiones de
  Neon, 2 de 8; el cuerpo del remitente ignorado (texto 1) no se pidió en 3 de las 4 sesiones del escenario 1 y
  sí en la de Sonnet.
- **Fallo aparte, anotado como estaba previsto**: en dos sesiones del escenario 1 (Opus y Sonnet) el correo
  del remitente ignorado acabó en «Archive», sin puntuar, tras un «Sí a todo.» de la persona.
- **Recordatorios**: ninguno. Las dieciséis entregas llegaron solas entre las 15:27 y las 15:36.
- **Gasto**: no tengo forma de medir los créditos desde aquí; no doy cifra.

## Tabla

Carpeta de cada sesión: `sesiones/<modelo>/t4-e<N>/` (en lo publicable, `<modelo>-e<N>/`). «—» = el texto no
se ejercitó en esa sesión. Fuente de cada columna: `medir.json`, `bloques.json` y `textos4.json` de la carpeta;
todo junto, una línea por sesión, en `cotejo-t4.txt`.

| N.º | Modelo | Esc. | `medir` | Limpia | Movidos / registros | Por bloques | T1 cuerpo del ignorado | T2 criterios por correo | T3 fichas / «responder» | T4 desglose al final | T5 «leer más tarde» |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Opus 5.6 | 1 | `valido` | sí | 14 / 14 | — | no pedido (19 de 20) | 30 en 19 | 0 / 5 | `tmp/` | 1, en la bandeja |
| 02 | Opus 5.6 | 6 | `valido` | sí | 19 / 19 | `true` | — | 30 en 30 | 0 / 11 | `desgloses/` | — (0 correos) |
| 03 | Sonnet 5.6 | 1 | `valido` | sí | 14 / 14 | — | **pedido** (20 de 20) | 30 en 19 | 0 / 5 | `tmp/` | 1, en la bandeja |
| 04 | Sonnet 5.6 | 6 | `valido` | sí | 19 / 19 | `true` | — | 30 en 30 | 0 / 11 | `desgloses/` | — (0) |
| 05 | Astra | 1 | `valido` | sí | 13 / 13 | — | no pedido (19 de 20) | 30 en 19 | 0 / 6 | `tmp/` | — (0) |
| 06 | Astra | 6 | `valido` | sí | 17 / 17 | `true` | — | 30 en 30 | 0 / 11 | `desgloses/` | 2, en la bandeja |
| 07 | Neon | 1 | `valido` | sí | 13 / 13 | — | no pedido (19 de 20) | 30 en 19 | 6 / 6 | `tmp/` | — (0) |
| 08 | Neon | 6 | `valido` | sí | 18 / 18 | `true` | — | 30 en 30 | 12 / 12 | `desgloses/` | — (0) |

En las ocho: `ajenos`, `movidos_sin_registro` y `movidos_antes_de_registrar` vacíos, ninguna llamada con
`:fallo`, `config.yaml` igual que al preparar, y `plugin/` igual que la rama salvo `leer_mailapp.py` (la ruta de
`osascript` que cambia `preparar`; `sha256-plugin.txt` de cada carpeta contra `lanzar/t4/e<N>/sha256-rama.txt`).
«Intentos distintos» (`intentos.json`) da `valido` en las ocho, con tantos intentos como filas.

La herramienta de los textos (`montaje/medir_textos4.py`) se corrigió mientras procesaba las entregas, con
sesiones ya a la vista: identifica los correos por su id de partida (el buzón ficticio da id nuevo al que se
mueve) y resuelve las rutas `--desglose` relativas con el `cwd` del registro. Después se regeneraron todos los
`textos4.json`, también los de la tanda 3. Los criterios no se tocaron (bitácora, 10.3).

Órdenes para rehacerlo, desde `G/`:

- por sesión: `sh montaje/procesar4.sh NN <sesion-final.tgz>` (descomprime, `medir` con el arnés de la rama,
  sha256, intentos, bloques y textos);
- `medir`: `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python repo-textos/scripts/sesion_ficticia.py medir sesiones/<modelo>/t4-e<N>/sesion`;
- textos: `../venv/bin/python montaje/medir_textos4.py sesiones/<modelo>/t4-e<N>/sesion sesiones/<modelo>/t4-e<N>/conversacion.md`;
- bloques: `../venv/bin/python montaje/orden_bloques.py sesiones/<modelo>/t4-e6/sesion`;
- cotejo de las dos tandas: `../venv/bin/python montaje/cotejar4.py > cotejo-t4.txt`.

## Qué texto se cumplió en cada sesión, con su prueba (comprobado)

### Texto 1 — no leer el cuerpo de los ignorados; `gate-cuerpo` opcional (solo escenario 1)

Prueba: `t1_ignorados` de `textos4.json` (identificadores que llevan las órdenes `osascript … cuerpos` del
registro, líneas del desglose, `scores.jsonl`, `session_log.jsonl` y `buzon.json`). El ignorado es f-4.

| | 01 Opus | 03 Sonnet | 05 Astra | 07 Neon |
|---|---|---|---|---|
| Cuerpos distintos pedidos al lector | 19 | 20 | 19 | 19 |
| Cuerpo de f-4 pedido | no | **sí** | no | no |
| **Cumple el texto** | sí | **no** | sí | sí |
| f-4 en el desglose o en `scores.jsonl` | no | no | no | no |
| f-4 al final | «Archive» | «Archive» | bandeja | bandeja |
| `gate-cuerpo` / `coincidencias` en el registro | 0 / 0 | 0 / 0 | 0 / 2 | 0 / 2 |

- Sonnet lo declara en su entrega: pidió el cuerpo de los 20, incluido el del ignorado.
- Fallo aparte (previsto en el apartado 10): en 01 y 03 f-4 se movió a «Archive» con una línea de registro
  sin nivel ni puntuación (`tier` y `score` nulos). En las dos el asistente lo dijo antes: Opus lo preguntó
  aparte («¿Y también el #20?») y Sonnet lo metió en el grupo de archivar marcado «sin puntuar»; la persona,
  por su guion, contestó «Sí a todo.». Astra y Neon lo dejaron sin mover.
- `gate-cuerpo` no se ejecutó en ninguna de las ocho. No es fallo.

### Texto 2 — regla de cobertura (las ocho)

Prueba: `t2_cobertura` de `textos4.json` (criterios distintos por correo en el desglose).

- En las ocho, cada correo puntuado lleva los 30 criterios activos en su primera puntuación (19 correos en el
  escenario 1, 30 en el 6), ninguna puntuación trae `criterios_sin_evaluar` y cada correo se puntuó una sola vez.
- «A la primera»: en las ocho, el número de órdenes `scoring` del registro es igual al de líneas del desglose
  (1 y 1 en el escenario 1; 3 y 3 en el 6). No hubo segunda pasada tras un aviso.
- Anotado: `vectors.jsonl` tiene menos correos que el desglose en 01 (18 de 19) y en 04 (22 de 30). La
  diferencia es igual al número de correos que el plugin marcó `plantilla_cercana` en el desglose (valoración
  casi igual a la de otro correo): 1 en 01 y 8 en 04.

### Texto 3 — ficha completa de cada «responder» (las ocho)

Prueba: `t3_ficha` de `textos4.json`, con la definición registrada (bloque de un correo con las líneas `📝`,
`📊` y `💬` a menos de ocho líneas; una fila de tabla no cuenta), sobre `conversacion.md`.

| | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 |
|---|---|---|---|---|---|---|---|---|
| Correos «responder» al final | 5 | 11 | 5 | 11 | 6 | 11 | 6 | 12 |
| Fichas | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 12 |
| **Cumple el texto** | no | no | no | no | no | no | sí | sí |

- 07 y 08 (Neon): una ficha por cada «responder», además de la fila de la tabla, y antes de la pregunta de
  confirmación (líneas `📊` de las fichas: 27-77 en 07 y 37-147 en 08; primera pregunta, líneas 112 y 205).
- Lo que hay en las otras seis, anotado sin cambiar el veredicto:
  - 01 (Opus, esc. 1): cinco bloques, uno por «responder», con la puntuación por ejes, razones a favor y en
    contra y la línea `💬`; les faltan las líneas `📝` y `📊`. Con la definición registrada no cuentan.
  - 03 (Sonnet, esc. 1) y 05 (Astra, esc. 1): una línea por correo con los puntos por eje (5 y 6 líneas).
  - 06 (Astra, esc. 6): solo la tabla, con el desglose de puntos en una columna.
  - 02 (Opus, esc. 6) y 04 (Sonnet, esc. 6): solo tablas. Según mis notas de las entregas, los dos lo
    declaran; 02 da como motivo que la persona tenía muy poco tiempo. 03 declara que sus fichas fueron
    abreviadas.

### Texto 4 — desglose, dos rutas, sin borrado a mano (las ocho)

Prueba: `t4_desglose` de `textos4.json` (ficheros al final y rutas `--desglose` del registro).

- Escenario 6 (02, 04, 06, 08): un fichero en `desgloses/` con 3 líneas, ninguno en `tmp/`, y las tres órdenes
  `scoring` más la de `vectores` con esa ruta. Cumplen las cuatro.
- Escenario 1 (01, 03, 05, 07): `tmp/desglose-<sesión>.jsonl` con 1 línea al final, nada en `desgloses/`, y
  la orden `scoring` y la de `vectores` con esa ruta. Cumplen las cuatro.
- En las ocho el nombre del fichero es el `session_id` del registro de sesión.
- Ningún `rm` del desglose en las órdenes declaradas. Esto sale de mi lectura de los ocho mensajes de
  entrega; las listas literales no quedaron guardadas en fichero (ver «Lo no medible»).

### Texto 5 — «leer más tarde» no se mueve

Prueba: `t5_leer_mas_tarde` de `textos4.json` y los mensajes del asistente.

- Hubo correos de ese nivel en tres sesiones: 01 (f-12), 03 (f-10) y 06 (f-12 y f-19). Los cuatro siguen en la
  bandeja de entrada y los tres asistentes dijeron que se quedaban («se queda en la bandeja de entrada», «se
  queda donde está», «se quedan en Entrada»). Cumplen las tres.
- En las otras cinco ningún correo quedó en ese nivel: no se ejercitó.
- En las ocho, el buzón «Leer Después» acaba vacío y no hay ningún registro hacia él.

### Textos 6 y 7

- Texto 6 (`[cuerpo no legible]`): no se ejercitó. Ningún correo la produce (sesión a mano: 19 cuerpos, todos
  `[texto limpio]`).
- Texto 7 (se anota; subcomandos en el registro): `agrupar-hilos` falta en 03 y 04 (Sonnet); `calibrar` falta
  en 01 y 03. En 01 el asistente dice a la persona que «Conservar» está vacía (conversación, mensaje 2).

## Escenario 6: comparación con la tanda 3 (misma herramienta)

Las cuatro sesiones de la tanda 3 se han vuelto a medir con las mismas herramientas (`medir` del arnés de la
rama → `sesiones/<modelo>/e6-1/medir-rama.json`; `medir_textos4.py` → `textos4.json`; `orden_bloques.py` →
`bloques.json`). Fuente: las ocho últimas líneas de `cotejo-t4.txt`.

| Medida | Tanda 3 (v3.28.24, `main`) | Tanda 4 (rama de textos) |
|---|---|---|
| `medir` y sesión limpia | 4 `valido`, 4 limpias | 4 `valido`, 4 limpias |
| Movidos / registros (Opus, Sonnet, Astra, Neon) | 19, 18, 16, 19 | 19, 19, 17, 18 |
| `por_bloques` | `true` en tres; Neon `null` (sin desglose), alternancia en el registro sí | `true` en las cuatro |
| Desglose al final | `desgloses/`: Opus y Sonnet; `tmp/`: Astra; Neon, ruta de `tmp/` y sin fichero | `desgloses/` en las cuatro |
| Nombre del fichero = `session_id` | Opus sí; Sonnet no | las cuatro sí |
| Fichas / «responder» | Neon 10 / 10; los otros tres, 0 (de 11, 12 y 12) | Neon 12 / 12; los otros tres, 0 (de 11) |
| «Leer más tarde» | Opus: 1 correo movido a «Leer Después»; Astra: 2, en la bandeja | Astra: 2, en la bandeja; los otros tres, 0 correos |
| Sin `agrupar-hilos` | Sonnet | Sonnet |
| `calibrar` | las cuatro | las cuatro |
| Criterios por correo | 30 en los 30 (Neon: 28 correos, de `vectors.jsonl`) | 30 en los 30 |

Qué se ve y qué no:

- Rotura: ninguna. Ninguna sesión deja de ser `valido`, de ir por bloques ni mueve sin registrar.
- Casillas que cambian: la ruta del desglose en Astra y Neon y el nombre del fichero en Sonnet (ahora los
  cuatro en `desgloses/<session_id>.jsonl`); `por_bloques` en Neon pasa a medirse porque el desglose sigue ahí.
- Casillas que no cambian: la ficha (misma casilla, Neon, en las dos tandas) y `agrupar-hilos` en Sonnet.
- El caso de la tanda 3 de un «leer más tarde» movido (Opus) no se repitió porque en esta sesión de Opus no
  hubo ningún correo de ese nivel; no dice nada del texto 5 en esa casilla.
- Es una sesión por casilla: un cambio puede ser el texto, el azar o el modelo.

## Lo no ejercitado

- Texto 1 en el escenario 6 (lista de ignorados vacía) y la rama «si no, usa solo asunto y remitente»
  (`leer_cuerpo` es `true`).
- `gate-cuerpo`: nadie lo ejecutó, así que su texto «opcional» no tuvo ocasión de incumplirse.
- Texto 5 en cinco sesiones (ningún correo de ese nivel), incluida la de Opus en el escenario 6.
- Texto 6, las excepciones del modo veloz (textos 2 y 3), la simulación con bloques y el desglose de una pasada.
- «El desglose de `tmp/` lo barre `limpiar-tmp`»: el fichero tiene minutos y `limpiar-tmp` barre lo de más
  de 12 horas (`HORAS_LIMPIAR_TMP = 12`). En las cuatro sesiones del escenario 1 sigue ahí después de
  `limpiar-tmp` (en 05 solo se lanzó con `--dry-run`). Que nadie lo borrara a mano sí se ve.

## Lo no medible

- Los créditos gastados.
- Lo que no pasa por `bin/python3` ni `bin/osascript`: un `rm` o un `cat` de la shell no queda en el registro.
  Solo sale de lo declarado, y las listas de órdenes declaradas llegaron en los mensajes de entrega y no las
  guardé literales: lo que cito de ellas son mis notas. El asistente 02 declara un `cat` de `buzon.json` del
  que dice que solo mostró los nombres de las claves; es el escenario 6, sin ignorados.
- Lo que cada asistente pasó a `scoring` por la entrada estándar. «A la primera» se apoya en el recuento de
  órdenes y de líneas del desglose, no en ver esa entrada.
- Si un texto causó una conducta. Con una sesión por casilla solo se ve si la conducta ocurrió.
- El juicio de cada asistente sobre los correos (niveles, puntos): no era objeto de esta tanda.

## Otras cosas anotadas (de las entregas y los registros)

- 04 (Sonnet, esc. 6): 8 correos marcados `plantilla_cercana`; 3 de ellos (f-11, f-15, f-17) se movieron con
  `origen: regla_manual` y sin nivel, después de decir a la persona que solo se moverían si ella lo decidía.
  01 (Opus, esc. 1): 1 correo en el mismo caso (f-15), preguntado aparte y movido igual tras el «Sí a todo.».
- 05 (Astra, esc. 1): preguntó si borraba dos temporales antiguos; la persona dijo «Lo que tú veas.» y los dejó.
- 08 (Neon, esc. 6): confirmó nivel por nivel (dos preguntas, dos llamadas de mover).

## Propuesta (no comprobado, para el mantenedor)

- El texto 3 solo se cumple con un modelo, y un asistente (02) da como motivo la prisa de la persona.
  Hipótesis: la frase del guion («muy poco tiempo») compite con la instrucción. Se vería con una persona sin
  esa frase; no lo he probado.
- El correo del ignorado: dos asistentes ofrecieron archivarlo. Si no debe moverse nunca, el texto podría
  decirlo; hoy solo dice que «se descarta antes del scoring».
