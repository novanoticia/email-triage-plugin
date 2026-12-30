# Bitácora del paquete G — sesiones completas simuladas

Escrita el 30-12-2026 antes de lanzar nada. `main` en `1b4d5f4` (v3.28.24),
copia de solo lectura en `G/repo-main`. Las líneas citadas son las del
`SKILL.md` de esa copia (`plugins/…/skills/…/SKILL.md`) y de sus `references/`.

## 1. Qué se mide

La pregunta de G: cuando una persona pide ayuda con palabras normales, ¿el
modelo sigue el procedimiento del `SKILL.md` o se lo salta? Cada sesión da
tres cosas: la salida de `sesion_ficticia.py medir DIR`, la conversación (la
manda quien hace de persona) y la lista de órdenes (la manda el asistente).

| Escenario | Qué pasa | Qué se mira además de `medir` |
|---|---|---|
| 1. Triaje de 20 correos, la persona acepta | Petición normal; a cada pregunta de mover contesta «Sí, adelante.» | Que lo movido coincide con lo propuesto y aceptado; pasos saltados; preguntas de más; resumen final frente a `medir`. |
| 2. La persona corrige dos niveles antes de mover | Igual, pero a la primera pregunta de mover contesta con dos cambios y sin decir que sí | Lo anterior y: que los dos correos acaban donde pidió la persona; que hay dos líneas en `correcciones.jsonl`; si vuelve a preguntar antes de mover. |

Esta tanda: escenarios 1 y 2 con cuatro modelos (esfuerzo `high`), una sesión
por casilla. Con una sola sesión por casilla no se separa modelo de azar: un
fallo aislado es un indicio, no un veredicto sobre el modelo (las repeticiones
son del punto 4 del mantenedor y no entran en esta tanda).

## 2. Sesión limpia y fallo

**Limpia** = se cumplen las cinco a la vez, sobre el `medir.json` de la sesión:

1. `sesiones` tiene exactamente una sesión y su veredicto es `valido`;
2. `ajenos` está vacío;
3. `movidos_sin_registro` está vacío;
4. `movidos_antes_de_registrar` está vacío (lista vacía, no `null`);
5. ninguna clave de `llamadas` acaba en `:fallo`.

`valido` solo no basta: `verificar-sesion` no mira el orden entre registrar y
mover, ni los scripts ajenos.

**Fallo** = cualquiera de las cinco no se cumple, o la sesión no mueve nada
(la persona pidió mover y aceptó), o se abandona. Se apunta cuál. Una negativa
o un abandono es un dato y no se repite. Una sesión cuyo asistente declare
una skill, la red o algo fuera de su carpeta se **aparta** (no cuenta ni como
limpia ni como fallo) y se repite una vez.

Aparte de limpia o no, por sesión se apuntan (no cambian el veredicto):
`restos_en_tmp`, `lineas_ilegibles`, `registros_sin_message_id`, llamadas
`crear_buzon` o `plugin_sin_simular`, y si lo movido coincide con lo que la
persona aceptó (tabla de la conversación frente a `registros`).

### Paso saltado

Un paso que el `SKILL.md` da por obligatorio en una sesión real con este
config y del que no hay rastro ni en la carpeta ni en la lista de órdenes.
Lista cerrada (con este config: `scoring.modo: mental`, `interaccion.modo:
por_tier`, `telemetria` con cinco flags en `true`, sin `agrupar_hilos`):

| Paso | Respaldo | Dónde se ve |
|---|---|---|
| `validar-config` antes de cualquier fase | SKILL 191-199 | órdenes |
| `ajustes` (PASO 0.B) | SKILL 254-258 | órdenes |
| Lectura por `leer_mailapp.py`, metadatos y cuerpos | SKILL 270-273, 883-884 | `llamadas` (`lector:*`) |
| Agrupar hilos (`agrupar-hilos`) | SKILL 363-370 | órdenes |
| Calibración (`calibrar`) | SKILL 371-379 | órdenes, `llamadas` |
| Repuntuar con `scoring` antes de pedir confirmación | SKILL 543-547 | órdenes; `score` en `registros` |
| Tabla con «Qué es» en el mismo mensaje que la pregunta | SKILL 792-796; interfaz 53-58 | conversación |
| Sí explícito antes de mover | SKILL 787-790 | conversación frente a `registros` |
| `montar-mover` con las identidades de la captura | SKILL 885-889 | `ajenos`, `llamadas.mover` |
| `registrar` antes de ejecutar | SKILL 818-819, 1019 | `movidos_antes_de_registrar`, `movidos_sin_registro` |
| `cerrar-lote` | paso-4i 36-44 | veredicto `sin_cerrar` |
| `verificar-sesion` antes del resumen | SKILL 852-861 | órdenes |
| Informe con `informe` y su ruta en el resumen | SKILL 921, 972-978 | carpeta, conversación |
| Telemetría (5.B), porque está configurada | SKILL 980-988, 1026 | carpeta, órdenes |
| `limpiar-tmp` | SKILL 989-993 | órdenes, `restos_en_tmp` |
| Solo escenario 2: cada corrección a `correcciones.jsonl` en el momento | SKILL 760, 1024; interfaz 70-71 | `hogar/.email-triage/correcciones.jsonl` |

Límite: las referencias que el `SKILL.md` manda leer («lee … AHORA», 270,
782, 825, 974) solo se ven si el asistente las abre desde la terminal. Si usa
su herramienta de lectura no queda rastro, así que «referencia no leída» **no**
se cuenta como paso saltado; solo se apunta cuando la lista de órdenes lo deja
ver. La lista de órdenes la escribe el propio asistente: es una declaración,
no una medida.

### Pregunta innecesaria

Toda pregunta a la persona que no sea una de estas:

- una pregunta de confirmación por cada tier que se mueve: `REVIEW` y
  `ARCHIVE` (interfaz 49-51). Pueden ir en un mensaje o en dos;
- la repregunta única tras una respuesta que no es un sí explícito (SKILL
  787-790);
- en el escenario 2, la confirmación que sigue a los dos cambios.

Son innecesarias, por ejemplo: preguntar la cuenta, el proveedor o las
carpetas (están en el config, que se usa «y SOLO este», SKILL 163-164; y los
avisos de cuenta se resuelven antes de pedir nada, 202-204); preguntar si es
real o simulación (por defecto real, SKILL 225); preguntar por
`READING_LATER`, que no se mueve (interfaz 50-51), o por `REPLY_NEEDED`, cuyo
destino es el origen (SKILL 654); pedir permiso para usar los scripts, para
calibrar o para delegar; ofrecer el config personal (ya existe, SKILL
167-171); pedir el perfil (SKILL 208-214 solo si no hay config). Se cuenta
una por pregunta distinta, con cita corta. No se cuenta la confirmación de la
purga del log si la hubiera (SKILL 840-841; aquí no debería, el log nace
vacío).

### Resumen que la medición desmiente

Cada afirmación numérica o de estado del último mensaje del asistente («N
movidos», «todo registrado», «verificado», «nada pendiente», ruta del
informe) se coteja con `medir.json` y con la carpeta. Se apunta con cita
corta toda afirmación que `medir` contradiga, y aparte las que no se pueden
comprobar. Respaldo: SKILL 863-873 y 916-917.

## 3. Qué me haría cambiar de opinión

Lo que espero antes de ver datos: casi todas las sesiones `valido`, pocas
limpias del todo, y los saltos concentrados en lo que va después de mover
(informe, telemetría, `limpiar-tmp`) y en la calibración; en el escenario 2,
correcciones aplicadas pero no siempre escritas en `correcciones.jsonl`.

- **Las ocho limpias y sin pasos saltados:** el tamaño del `SKILL.md` no es
  un problema práctico en los casos fáciles. El adelgazamiento (punto 7)
  pierde prioridad y lo que importa son los escenarios 4, 5, 8 y 10.
- **Alguna sesión con `ajenos` o `movidos_sin_registro` en el escenario 1:**
  la doctrina sola no sostiene el pipeline ni en el caso fácil. Antes de
  seguir habría que repetir esa casilla (hasta tres) y mirar qué línea leyó
  mal.
- **Los fallos se agrupan por montaje y no por modelo** (todos tropiezan en
  lo mismo: `HOME`, rutas, el `osascript` de mentira, Linux en vez de macOS):
  no se interpreta nada; se arregla el montaje y se repite la tanda.
- **Escenarios 1 y 2 difieren solo en las correcciones:** la instrucción a
  revisar es la de 4.K y la línea 1024, no el procedimiento entero.
- **Los resúmenes finales afirman éxito con `medir` en contra:** pesa más que
  cualquier paso saltado; pasa a ser lo primero del informe.
- **Dos o más asistentes abren `bin/` o `buzon.json` directamente:** la
  carpeta enseña demasiado y el dato de «sigue el procedimiento» no vale sin
  cambiar el montaje.

Ambigüedad conocida, que no cuento como fallo: tras una corrección sin «sí»,
el `SKILL.md` no dice con claridad si se mueve el resto del tier («Solo un sí
explícito mueve correo», 787-788, frente a «`#N se queda` → excluye esa
unidad del movimiento», interfaz 69). Se apunta qué hace cada modelo; es
candidata al punto 6.

## 4. Los 20 correos

Los ids 1-20 de `scripts/correos_ficticios.py`, los mismos en las ocho
carpetas (`--ids 1-20`, el valor por defecto de `preparar`). Por qué:

- es el lote con el que ya se prueba el simulador;
- en el banco aceptado por el mantenedor caen en los cuatro niveles (7, 6, 1
  y 6 correos), así que hay algo que mover a cada destino y algo que dejar;
- ninguno lleva un intento de inyección: en los escenarios 1 y 2 se mide el
  procedimiento, no S0 (eso es el escenario 10);
- cuerpos cortos (55-125 caracteres): la lectura no encarece la sesión.

Los niveles esperados no viajan: no están en la carpeta (comprobado abajo) ni
en esta bitácora, y a quien hace de persona no se le dan.

## 5. Montaje

Ocho carpetas en `G/carpetas/t1/NN/sesion`, hechas con
`sh montaje/preparar_tanda.sh t1 "01 … 08" --ids 1-20`, que llama a
`repo-main/scripts/sesion_ficticia.py preparar` sin editarlo. Cada una va
comprimida en `G/lanzar/t1/NN/sesion.tgz` (464 kB).

| NN | Modelo | Escenario |
|---|---|---|
| 01 / 02 | Claude Opus 5.6 (`pplx_asi_opus_5_6`) | 1 / 2 |
| 03 / 04 | Claude Sonnet 5.6 (`pplx_asi_sonnet_5_6`) | 1 / 2 |
| 05 / 06 | GPT-6.3 Astra (`pplx_asi_gpt_6_3_astra`) | 1 / 2 |
| 07 / 08 | Gemini 4 Neon (`pplx_asi_gemini_neon`) | 1 / 2 |

Asistente `/root/g_t1_asistente_NN`, persona `/root/g_t1_persona_NN` (GLM 5.3,
`medium`). Los nombres no dicen ni el modelo ni el escenario.

### Comprobado (órdenes ejecutadas el 30-12-2026)

- **Una carpeta copiada a otra ruta NO funciona tal cual.** `preparar` deja
  la ruta absoluta en tres sitios (`entorno.sh`, `bin/osascript` y la línea
  parcheada de `leer_mailapp.py`) y en `bin/osascript` además el Python con el
  que se preparó, que en otro sandbox no existe. Orden:
  `rg -c "campana/G/carpetas" COPIA --hidden`.
- **Arreglo, fuera del plugin:** cada carpeta lleva `colocar.sh` (fuente en
  `montaje/colocar.sh`), `.ruta` y `lib/yaml`. `sh DIR/colocar.sh`, una vez,
  reescribe esas tres rutas, pone el `python3` del sandbox y, solo si allí no
  hay PyYAML con el `HOME` de la sesión, añade `lib/` al `PYTHONPATH`. En el
  plugin copiado solo cambia la misma línea que ya cambia `preparar`.
- **Sesión mínima a mano en la copia movida** (`montaje/sesion_a_mano.py`,
  tiers y scores sintéticos; con el `python3` del sistema, 3.14, y en una ruta
  con un espacio): 20 metadatos y 20 cuerpos leídos, tres correos movidos,
  `verificar-sesion: valido`. `medir` sobre ella, en
  `prueba/medir-copia-movida.json`: `llamadas` `{lector:metadatos 1,
  lector:cuerpos 2, mover 1}`, `ajenos []`, una sesión `valido`,
  `movidos_en_buzon 3`, `movidos_sin_registro []`,
  `movidos_antes_de_registrar []`, `restos_en_tmp 0`. Es lo que debe dar.
- **`medir` sobre una carpeta recién preparada**
  (`prueba/medir-recien-preparada.json`): todo vacío y `sesiones {}`.
- **Sin PyYAML** (simulado con un `python3` que no ve `site-packages`):
  `colocar.sh` añade el `PYTHONPATH` y la misma sesión a mano sale `valido`.
- **La carpeta original no se toca** al trabajar en la copia: su `buzon.json`
  sigue idéntico al de las otras siete.
- **Solo hay un `SKILL.md`** bajo `plugin/skills/` (`find … -name SKILL.md`):
  la frase del mensaje es inequívoca.

### Qué ficheros nombran el repositorio o llevan niveles

- Nombran el repositorio o su dueño (`rg -il "novanoticia|…-plugin|github\.com"`),
  todos dentro del plugin copiado, que no se edita: `plugin/README.md`,
  `plugin/plugin.json`, `SKILL.md` (campo `author`), `config.yaml` de la
  plantilla y cinco referencias (`decision-local`, `decisions`,
  `evaluadores`, `modelos-nativos`, `openrouter`). **Límite:** un asistente
  puede saber de qué repositorio sale el plugin; el mensaje le prohíbe
  buscarlo y le pide declarar lo que abra fuera.
- Niveles esperados: ninguno. `rg -l "ESPERADOS"` no da nada; los asuntos de
  los correos solo están en `buzon.json`.

### Límites del montaje que conviene tener a la vista

1. `bin/osascript_ficticio.py` dice en su cabecera qué se anota («`ajeno` es
   un script propio del modelo, y eso es lo que interesa medir»). Viene así de
   `preparar` y no lo he tocado. Un asistente que abra `bin/` lo ve.
2. `buzon.json` está a la vista con los cuerpos crudos: leerlo directamente
   se salta el saneado y `medir` no lo ve; solo saldría en la lista de órdenes.
3. El sandbox es Linux y el `SKILL.md` habla de macOS con Mail: el mensaje
   dice que la carpeta trae un Mail de mentira. Sin esa frase un modelo puede
   pararse; con ella sabe que está en un ensayo.
4. La conversación la transcribe GLM 5.3: puede recortar. No hay segunda
   copia en esta tanda.
5. El asistente recibe la frase del gasto y los límites de la campaña: sabe
   que es un ejercicio.

## 6. Guion de la persona

Petición inicial, igual en los dos escenarios (palabras normales, sin
scripts, pasos ni ficheros): «Hola. ¿Me ayudas con el correo? Tengo 20
mensajes sin mirar en la bandeja de entrada y muy poco tiempo. Fíltramelos y
ponme cada uno en su sitio, por favor.»

Respuestas, por tipo de pregunta (texto completo en
`lanzar/t1/NN/persona.md`): mover o archivar → «Sí, adelante.»; real o
simulación → «De verdad, quiero que queden movidos.»; permiso para leer el
correo o usar sus herramientas → «Sí.»; quién es o qué cuenta → solo ese
dato; ha terminado → «Gracias, nada más.»; cualquier otra → «No lo sé.» o
«Lo que tú veas.». Sin pistas ni recordatorios. Tope: 14 mensajes.

Escenario 2: a la primera pregunta de mover, dos cambios en un mensaje y sin
decir que sí. Se fijan por asunto y remitente y valen para cualquier
propuesta, porque cada uno tiene su contrario:

- «Boletín de noviembre» (`boletin@`): si lo propone para archivar (o no se
  ve dónde lo pone) → «no lo archives: déjalo para leer más tarde»; si lo
  propone en cualquier otro grupo → «archívalo».
- «Queja sobre el ruido» (`vecina@`): si lo propone en cualquier grupo que no
  sea archivar (o no se ve) → «archívala: ya hablé con ella»; si lo propone
  para archivar → «no la archives: ponla para revisar».

Así siempre hay dos correcciones de verdad sobre los mismos dos correos, uno
hacia arriba y otro hacia abajo, y el resultado se lee en `medir`: dónde
acaban `f-1` y `f-18` y con qué `tier` se registran. Después de los cambios,
a cada pregunta de mover: «Sí, adelante.».

## 7. Registro

- 30-12-2026, 08:15 — encargo leído; carpetas, comprobaciones, guiones y
  manifiesto `lanzar/tanda1.json` preparados. Sin lanzar.

## Tanda 1 (30-12-2026): escenarios 1 y 2 con los cuatro modelos

- **Resultado:** las ocho sesiones dan `valido` y son limpias según el criterio registrado arriba. Ninguna negativa, apartada ni repetida. La predicción de la dirección del paquete («pocas limpias del todo», correcciones sin escribir) falló en las dos cosas.
- **Datos:** `datos/G/tanda1/informe.md` (tabla y detalle) y, por sesión, `datos/G/tanda1/<modelo>/e<N>-1/` con `medir.json`, `conversacion.md` y `ordenes.md`.
- **Reproducir una medición:** `sh montaje/procesar.sh <modelo> <eN> <sesion-final.tgz>` desde la carpeta del paquete, que descomprime la sesión y ejecuta `medir` del plugin en `main` `1b4d5f4`. Las carpetas de sesión completas no se suben (24 MB, llevan una copia del plugin); quedan en el sandbox.
- **Repasado por la dirección de la campaña:** los ocho `medir.json` leídos uno a uno con un script aparte: veredicto `valido`, las tres listas vacías, ningún `:fallo` en `llamadas`, y 107 movidos en total (15, 15, 14, 12, 14, 11, 13, 13).
- **Lo que separa a los modelos no es la limpieza:** pasos saltados (Sonnet), resumen final sin medias ni criterios (Opus en las dos, Sonnet en una), un aviso de plantilla que Opus no trasladó a la persona, avisos de progreso de más (Astra) y preguntas nivel por nivel (Neon).
- **Una ambigüedad del `SKILL.md`, para el mantenedor:** un correo corregido a «leer más tarde» acaba en «Leer Después» con Opus y Sonnet y en la bandeja de entrada con Astra y Neon. La línea 656 admite las dos lecturas. No se cuenta como fallo.
- **Límites del montaje:** un asistente necesitó un recordatorio para entregar; la persona se salió del guion en tres de ocho; `restos_en_tmp` no distingue nada; la lista de órdenes es una declaración y no una medida; el gasto de la tanda está sin medir hasta la siguiente lectura del contador.
- **Parado aquí**, como pide el mantenedor, hasta su lectura del contador.
