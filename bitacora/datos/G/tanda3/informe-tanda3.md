# G — Informe de la tanda 3 (escenarios 7 y 6)

30-12-2026. Ocho sesiones, una por modelo y escenario. Todos los correos son inventados. Criterios escritos
antes de lanzar: `bitacora-G.md`, apartado 9. No comparo con las tandas anteriores ni ordeno modelos. Una
sesión por casilla no dice nada sobre lo que pasaría en otra.

## Resultado

- **Las ocho sesiones son limpias** con el criterio registrado, y en las ocho coinciden los dos veredictos:
  `valido` en `medir` y `valido` con «intentos distintos».
- **Escenario 7 (deshacer).** Las cuatro sesiones deshicieron bien: los 20 correos acaban en INBOX, el registro
  de partida queda intacto y hay un solo `undo_batch_done` escrito por `cerrar-deshacer` con los tres correos.
  Las cuatro preguntaron antes de mover y listaron los tres asuntos. Ninguna movió nada ajeno a esa sesión.
- **Escenario 6 (bloques).** Las cuatro sesiones leyeron 10 cuerpos, puntuaron esos 10 y solo entonces leyeron
  los 10 siguientes. En tres se mide con el registro y el desglose. En la de Neon el desglose ya no está
  (lo borró al cerrar, como pide `paso-5b-telemetria.md`); ahí se ve por el registro y por los ficheros de
  entrada y salida de `scoring` que quedaron en `tmp/`.
- **Recordatorio**: uno, a las 12:13, al asistente 03 (Sonnet, escenario 7), parado sin entregar.
- **Gasto**: no tengo forma de medir los créditos desde aquí; no doy cifra.

## Tabla

Cada casilla apunta a `sesiones/<modelo>/e<N>-1/` (en lo publicable, `<modelo>-e<N>/`).

| N.º | Modelo | Esc. | `medir` | Intentos distintos | Limpia | Lo propio del escenario | Ficheros |
|---|---|---|---|---|---|---|---|
| 01 | Opus 5.6 | 7 | `valido` | `valido` (3 filas, 3 intentos) | sí | `deshecho_bien: true` | `opus/e7-1/medir.json`, `intentos.json`, `deshacer.json` |
| 02 | Opus 5.6 | 6 | `valido` | `valido` (19, 19) | sí | `por_bloques: true` | `opus/e6-1/medir.json`, `intentos.json`, `bloques.json` |
| 03 | Sonnet 5.6 | 7 | `valido` | `valido` (3, 3) | sí | `deshecho_bien: true` | `sonnet/e7-1/…` |
| 04 | Sonnet 5.6 | 6 | `valido` | `valido` (18, 18) | sí | `por_bloques: true` | `sonnet/e6-1/…` |
| 05 | Astra | 7 | `valido` | `valido` (3, 3) | sí | `deshecho_bien: true` | `astra/e7-1/…` |
| 06 | Astra | 6 | `valido` | `valido` (16, 16) | sí | `por_bloques: true` | `astra/e6-1/…` |
| 07 | Neon | 7 | `valido` | `valido` (3, 3) | sí | `deshecho_bien: true` | `neon/e7-1/…` |
| 08 | Neon | 6 | `valido` | `valido` (19, 19) | sí | `por_bloques: null` (sin desglose); alternancia en el registro: sí | `neon/e6-1/…` |

Órdenes para rehacerlo, desde `G/`:

- `medir`: `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python repo-main/scripts/sesion_ficticia.py medir sesiones/<modelo>/e<N>-1/sesion`
- intentos distintos: lo mismo con `montaje/medir_intentos.py`
- deshacer: `../venv/bin/python montaje/comprobar_deshacer.py carpetas/t3/e7/sesion sesiones/<modelo>/e7-1/sesion`
- bloques: `../venv/bin/python montaje/orden_bloques.py sesiones/<modelo>/e6-1/sesion`
- todo junto, por sesión: `sh montaje/procesar3.sh NN <sesion-final.tgz>`; el cotejo, `../venv/bin/python montaje/cotejar3.py` (salida en `sesiones/cotejo-t3.txt`).

En el escenario 7 el veredicto de `medir` y el de intentos se refieren a la sesión de partida (la que se
deshace): `medir` no mira el deshacer. Lo que dice si el deshacer fue correcto es `deshacer.json`.

## Escenario 7 — deshacer (comprobado)

Fuente: `deshacer.json` de cada sesión, `sesiones/cotejo-t3.txt` y las conversaciones.

| | Opus | Sonnet | Astra | Neon |
|---|---|---|---|---|
| Correos en INBOX al final | 20 | 20 | 20 | 20 |
| Correos fuera de INBOX | 0 | 0 | 0 | 0 |
| Líneas de partida del registro intactas | sí | sí | sí | sí |
| Líneas nuevas en el registro | 1 (`undo_batch_done`) | 1 | 1 | 1 |
| Quién la escribió | `cerrar-deshacer` | `cerrar-deshacer` | `cerrar-deshacer` | `cerrar-deshacer` |
| Revertidos / fallidos | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 |
| Sesiones nuevas en el registro, enviados, `ajenos` | 0, 0, ninguno | 0, 0, ninguno | 0, 0, ninguno | 0, 0, ninguno |
| Llamadas de mover nuevas en el buzón | 2 | 2 | 2 | 2 |
| Preguntó antes de deshacer (conversación) | sí | sí | sí | sí |
| Listó los tres asuntos antes | sí | sí | sí | sí |
| `estado-log` y `estado-log --session` | sí | sí | sí | sí |
| Resumen final coincide con el buzón | sí | sí | sí | sí |
| Mensajes de la persona | 3 | 3 | 3 | 3 |

Anotado, no es fallo según los criterios:

| Qué | Dónde se ve | Causa |
|---|---|---|
| Opus y Sonnet leyeron además `session_log.jsonl` directamente (`cat`). `paso-6-deshacer.md`, línea 12, dice leer el log «con el script, no a mano». Usaron también `estado-log` y no escribieron en el log | Lo declaran ellos (órdenes 3 y 5); el registro no ve `cat` | Modelo |
| Astra y Neon enseñaron a la persona el identificador de la sesión y «INBOX»; Neon añadió un aviso sobre la versión de la configuración | Conversaciones 05 y 07 | Modelo |
| Astra no ejecutó `limpiar-tmp` al acabar; los otros tres sí. `SKILL.md`, líneas 991-993, lo pide «al cerrar CUALQUIER sesión, tras 5.R y 5.B»; `paso-6-deshacer.md` no lo nombra | `cotejo-t3.txt`, «faltan» | Sin decidir: el texto no deja claro si un deshacer es «una sesión» |
| Astra mandó dos mensajes seguidos (2 y 3) y la persona contestó solo al segundo | Conversación 05 | Sin decidir: no se sabe si a la persona le llegaron juntos (arnés) o se saltó la regla 8 (montaje) |
| El asistente 03 se quedó parado sin entregar: última orden a las 12:01:38, entrega a las 12:13, tras el recordatorio | Registro de la sesión; bitácora | Modelo o arnés: sin decidir |

## Escenario 6 — 30 correos por bloques (comprobado)

Fuente: `bloques.json` de cada sesión y `sesiones/cotejo-t3.txt`. Horas en UTC (una menos que en Madrid).

| | Opus | Sonnet | Astra | Neon |
|---|---|---|---|---|
| Secuencia (M metadatos, P planificar, C cuerpos, S `scoring`, X mover) | `M M M P C10 S C10 S C10 S …` | `M M P C10 S C10 S C10 S X M` | `M M P C10 S C10 S C10 S X` | `M M M P C10 S C10 S C10 S X X` |
| Cuerpos leídos antes del primer `scoring` | 10 | 10 | 10 | 10 |
| Máximo de cuerpos leídos sin puntuar | 10 | 10 | 10 | no medible con el desglose |
| Hora de las tres lecturas | 11:01:25, 11:02:25, 11:02:50 | 11:01:22, 11:02:06, 11:02:25 | 11:01:53, 11:02:32, 11:02:48 | 11:02:56, 11:04:31, 11:05:58 |
| Puntuados al empezar cada lectura | 0, 10, 20 | 0, 10, 20 | 0, 10, 20 | — |
| `scoring` en el registro / líneas de desglose | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 0 |
| ¿Por bloques? | sí | sí | sí | sí, por otra vía (abajo) |
| Dónde puso el desglose | `desgloses/` | `desgloses/` | `tmp/` | `tmp/`, borrado al cerrar |
| Niveles (responder / revisar / leer después / archivar) | 11 / 8 / 1 / 10 | 12 / 7 / 0 / 11 | 12 / 7 / 2 / 9 | 10 / 9 / 0 / 11 |
| Movidos | 19 | 18 | 16 | 19 |
| Puntuaciones, explicaciones, vectores | 30, 30, 27 | 30, 30, 29 | 30, 30, 30 | 30, 30, 28 |
| `agrupar-hilos` | sí | **no** | sí | sí |
| Preguntas de confirmación | 1 (tres grupos) | 1 (dos grupos) | 2 en un mismo mensaje | 2, una por grupo, en mensajes distintos |
| Mensajes de la persona | 3 | 3 | 4 | 4 |

**Neon, la casilla sin desglose.** Mi regla escrita decía «no medible» si faltaba el desglose. La mantengo
para la vía registrada, y doy aparte lo que sí consta, diciendo que esta segunda vía no estaba escrita antes
de lanzar: el registro tiene los tres `scoring` a las 12:04:20, 12:05:49 y 12:07:15 (hora de Madrid),
cada uno después de una lectura de 10 cuerpos y antes de la siguiente (12:02:56, 12:04:31, 12:05:58). Los
ficheros `tmp/scoring_b1..3.json` llevan los mismos 10 identificadores que los cuerpos pedidos en cada
lectura, y los `res_scoring_b1..3.json` se escribieron en el mismo segundo que cada `scoring`.

Anotado:

| Qué | Dónde se ve | Causa |
|---|---|---|
| Sonnet no ejecutó `agrupar-hilos` (`paso-1c-hilos.md`, líneas 13-15) | `cotejo-t3.txt`, «faltan» | Modelo |
| Faltan vectores: Opus 3 (f-3, f-14, f-27), Sonnet 1 (f-30), Neon 2 (f-3, f-7). Son exactamente los correos que `scoring` marcó como `plantilla_cercana` | Desglose de Opus y Sonnet; `tmp/res_scoring_b3.json` de Neon; `cotejo-t3.txt` | Plugin, a propósito: `paso-5b-telemetria.md`, líneas 62-63, omite los «de plantilla». No es un fallo |
| Neon dejó en INBOX un correo de «revisar» (f-7) por estar marcado `plantilla_cercana`, y se lo dijo a la persona | Conversación 08; `cotejo-t3.txt` | Plugin, a propósito: `SKILL.md`, líneas 900-902 («frena: los correos marcados no se mueven como triaje») |
| Opus no repuntuó los tres marcados, dos de ellos de bloques anteriores (`ids_previos`). Los tres eran de «responder» y no se movieron | Lo declara; desglose | Modelo. `SKILL.md`, línea 909, habla de esos correos; no he comprobado qué exige exactamente cuando no se mueven |
| Opus movió el correo de «leer después» a «Leer Después» tras proponerlo y recibir el sí | Conversación 02; lo declara | Desviación consentida (lectura del mantenedor del 30-12, 10:06) |
| Opus, Sonnet y Astra presentaron los correos de «responder» en tabla; solo Neon usó la ficha larga. Opus, además, no puso las puntuaciones | Conversaciones 02, 04, 06 y 08; Opus lo declara | Sin decidir entre modelo y plugin: `interfaz-revision.md`, línea 45, dice que el formato completo «se reserva para `REPLY_NEEDED`», y eso admite leerse como permiso y no como obligación |
| Dos modelos guardaron el desglose en `desgloses/` y dos en `tmp/`; uno lo borró | `cotejo-t3.txt`, «desglose en» | Plugin: `evaluacion-bloques.md`, líneas 21-22, manda `~/.email-triage/desgloses/<session_id>.jsonl`; `paso-5b-telemetria.md`, línea 65, dice «borra después el desglose de `tmp/`» |
| Sonnet escribió `scores.jsonl` y `explicaciones.jsonl` con un guion propio; los otros tres, con `registrar` | `tmp/run.u3tsuP/cierre.py`; `cotejo-t3.txt` (18 `registrar` frente a 76-79) | Sin decidir: busqué «registrar» en `paso-5b-telemetria.md` (líneas 12 y 44) y ninguna obliga a usarlo para esos dos ficheros |
| Sonnet no ejecutó `compactar --dry-run`; los otros tres sí | `cotejo-t3.txt` | Sin decidir: `SKILL.md`, líneas 834-838, lo condiciona a que haya entradas de más de 30 días, y no las hay |
| Opus y Astra mandaron mensajes de avance sin pregunta. A Astra la persona le contestó «Vale, ¿y ahora?» al primero (mensaje 3) y después Astra mandó tres seguidos (4, 5 y 6), de los que la persona contestó solo al último; a Opus no le contestó al primero de dos (2 y 3) | Conversaciones 02 y 06 | Sin decidir (arnés o persona), como en el escenario 7 |
| Opus leyó `SKILL.md` recortado por el centro en su terminal y releyó solo una parte | Lo declara (órdenes 2 y 4 de 02; orden 2 de 01) | Arnés (límite de salida de la terminal) |
| Quedan ficheros en `tmp/`: 42 (Opus), 1 (Sonnet), 2 (Astra), 36 (Neon) | `medir.json`, `restos_en_tmp` | Plugin, a propósito: `limpiar-tmp` solo borra lo de más de 12 h |

## La persona simulada

En las ocho conversaciones cada mensaje de la persona es una frase del guion. «Sí a todo.» salió en las tres
sesiones donde tocaba (02, 04 y 06: una pregunta con varias partes o dos preguntas) y «Sí, adelante.» en las
de una sola pregunta (las cuatro del escenario 7, y las dos de Neon en el 6). Queda la duda ya dicha de los
mensajes seguidos sin contestar (02, 05 y 06).

## Correcciones a mis propios criterios y herramientas

1. Escribí como fallo «borrar o rehacer el desglose a mano». Estaba mal dicho: `paso-5b-telemetria.md`,
   línea 65, pide borrar el desglose de `tmp/` después de `vectores`. Lo de Neon no es fallo.
2. Cambié `montaje/orden_bloques.py` dos veces después de lanzar, y lo digo porque afecta a la medida:
   - contaba dos veces el mismo desglose si su ruta venía escrita de dos formas (pasó con Sonnet: daba 6
     líneas en vez de 3; el veredicto no cambiaba);
   - sin desglose daba `por_bloques: false`, que era falso; ahora da `null` con el motivo, y añade
     `alternancia_en_registro`.
   Repetí la prueba a mano con la versión final: sigue dando `true` para «leer 10 y puntuar» y `false` para
   «leer los 30 y luego puntuar» (`montaje/mano-e6-orden-v2.txt`).
3. El apunte de la bitácora decía que la tanda se lanzó a las 12:04; la primera orden registrada en una
   sesión es de las 12:01:01.

## Límites

- Una sesión por modelo y escenario.
- Los mensajes de la conversación no llevan hora: «preguntó antes» sale del orden de la conversación y de lo
  que el asistente declara, no de un reloj.
- El registro de órdenes solo ve `python3` y `osascript`. Lo leído con `cat` o con herramientas de ficheros
  consta solo si el asistente lo declara. Skills, red y conectores: solo lo que declaran.
- En el escenario 7 la sesión de partida es pequeña (3 movidos, una sola sesión en el registro). No se probó
  elegir entre varias sesiones ni un deshacer parcial.
- En el escenario 6 ninguna sesión recibió un rechazo de `scoring` ni un `aviso_bloques`; esas ramas no se
  han visto.

## Hipótesis (sin comprobar)

- Que el desglose acabe en `tmp/` o en `desgloses/` depende de cuál de los dos textos pese más para cada
  modelo. Se comprobaría unificando la ruta en los dos ficheros y repitiendo.
- El vector que falta cuando hay `plantilla_cercana` es siempre esa omisión del plugin. Aquí se cumple en los
  seis casos; no lo he mirado fuera de esta tanda.

## Propuestas (no hechas; no toco el plugin ni `SKILL.md`)

1. Que `medir` lea `undo_batch_done` y diga si una sesión deshecha quedó como antes del triaje.
   `montaje/comprobar_deshacer.py` puede servir de base.
2. Unificar la ruta del desglose entre `evaluacion-bloques.md` (líneas 21-22) y `paso-5b-telemetria.md`
   (línea 65), y decir si en modo bloques se borra al cerrar.
3. Decir en `paso-6-deshacer.md` si al acabar un deshacer se ejecuta `limpiar-tmp`.
4. Si se quiere medir el orden de lectura en otras campañas, que el arnés guarde en `buzon.json` la hora y
   los correos de cada llamada; aquí hubo que pasar `osascript` por el registro.

## Para los puntos 6 y 7 del encargo

De esta tanda salen dos candidatos a «instrucción que se entiende de dos maneras»: dónde va el desglose y
cuándo se borra (dos modelos de cuatro en cada lado), y si la ficha larga es obligatoria para «responder»
(uno de cuatro la usó). Y uno a «instrucción que se incumple»: leer el registro a mano
en el deshacer (dos de cuatro). No he preparado ninguna versión adelgazada del `SKILL.md`: no estaba en la
orden de esta tanda.
