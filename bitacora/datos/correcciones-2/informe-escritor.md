# Correcciones 2 (v3.28.25)

Rama local `perplexity/correcciones-2`, desde `main` 1b4d5f4. Sin push.

## Commits

| Hash | Título |
|---|---|
| b9a0b6f | fix(saneado): lee un correo corto con al menos tres palabras con letras |
| 0c31c03 | fix(sesion_ficticia): medir cuenta intentos distintos, no identificadores |
| 31b3973 | fix(lector): distingue la falta de permiso de automatización |
| 0f68e9f | Mueve la línea base i18n al commit de la segunda tanda de correcciones |
| 375fa77 | v3.28.25: correo corto, permiso del lector y medir por intentos |

Segunda ronda, tras la revisión:

| Hash | Título |
|---|---|
| 3f110cb | fix(saneado): un texto corto con etiquetas no pasa por texto limpio |
| dd52db6 | fix(sesion_ficticia): un identificador roto no cuenta como otro intento |
| a2c7d40 | docs: acota mailapp_inaccesible y no reintentar sin permiso |
| 1e6458f | Mueve la línea base i18n al arreglo del texto corto con etiquetas |
| 18fa005 | test(saneado): fija que un párrafo HTML corto conserva su etiqueta |

Entre 3f110cb y a2c7d40, y antes entre b9a0b6f y 0f68e9f, la suite falla solo por la línea base, que `CLAUDE.md` pide mover en commit propio.

## Ficheros (sin tests): 15, +75 −12

| Fichero | + | − |
|---|---|---|
| `scripts/triage_helpers.py` (incluye la versión: +1 −1) | 8 | 2 |
| `references/sanitizacion-manual.md` | 5 | 1 |
| `scripts/leer_mailapp.applescript` | 13 | 1 |
| `scripts/leer_mailapp.py` | 1 | 0 |
| `references/manejo-errores.md` (bloque i18n) | 12 | 0 |
| `scripts/osascript_ficticio.py` | 3 | 0 |
| `scripts/sesion_ficticia.py` | 11 | 1 |
| `scripts/i18n_baseline.py` | 1 | 1 |
| `CHANGELOG.md` | 15 | 0 |
| Versión: dos `plugin.json` de Claude, el portable, `marketplace.json`, README, SKILL.md | 6 | 6 |

`tests/i18n/linea_base.json` cuenta como test. Pruebas nuevas: `test_correo_corto.py` (10), `test_lector_permiso.py` (7) y `test_medir_reintento.py` (5). No se ha editado ninguna prueba que ya estuviera en main. En `SKILL.md` solo cambia la versión, con el script.

## Comprobado

| | Pruebas | Omitidas | Fallos esperados | Resultado |
|---|---|---|---|---|
| `venv` (Python 3.13.16) | 1922 | 3 | 0 | OK |
| `venv39` (Python 3.9.25) | 1922 | 3 | 0 | OK |

- `i18n_validar.py`: «OK: catálogos válidos» con los dos.
- La suite se pasó sobre el último commit, 18fa005, con el árbol limpio.
- Salidas: `logs/corr2-suite2-venv.txt` y `logs/corr2-suite2-venv39.txt`. Fallos previos al arreglo: `logs/corr2-rojo.txt` y, de la segunda ronda, `logs/corr2-rojo-2.txt`.
- `venv312` no se ha usado.

## Arreglo 1: correo corto

«Palabra con letras» es un trozo entre espacios con algún carácter `isalpha()`. El orden de las ramas no cambia.

- La excepción no vale si el texto lleva algo con forma de etiqueta: `<` seguido de una letra ASCII, `/`, `!` o `?`. `_RE_HTML` y los textos de 30 caracteres o más no cambian.
- «Llego en < 5 min, vale?» y «Os quiero mucho <3» se leen: ese `<` no abre una etiqueta. Tienen su prueba.
- Un texto corto con una dirección entre ángulos (`<ana@example.invalid>`) tiene forma de etiqueta y no se lee, como en main.

- Un texto de menos de 30 caracteres, con tres palabras y más de un 40 % de símbolos, sale ahora `[cuerpo corrupto]` en vez de `[cuerpo no legible]`. Sigue sin texto.
- Un idioma que no separa palabras con espacios sigue saliendo no legible.
- Al tener texto, estos correos pueden llegar a la evaluación completa y a las capas delegadas o externas que estén activas. No he medido el efecto en los tiers.

## Arreglo 2: error del lector (opción B)

El manejador envuelve la lectura: si el número es −1743 devuelve `permiso_automatizacion_denegado` por stdout, como `sin_cuenta`; si no, relanza el mismo mensaje y número. stderr sigue en `DEVNULL`. El cuerpo de `on run` pasa a un manejador `leer`, sin cambiar sus líneas.

- **Consumidores.** Ningún script ni documento interpretaba `mailapp_inaccesible`; solo lo citan `test_osascript_ficticio.py` y `test_sesion_ficticia.py`, que pasan. `SKILL.md` y `paso-1-doctrina-ejecucion.md` solo tratan `tiempo_agotado`. El código nuevo no rompe a nadie.
- **Pruebas que miran el `.applescript`.** `test_leer_mailapp.py` (rama del índice y comparación de nombres) y `test_osascript_ficticio.py` (compara el texto entero con el del plugin). Pasan sin tocarlas.
- **CI de macOS.** `compilar_applescript.py --listar` incluye `leer_mailapp.applescript`.
- **Simulador.** `fallos.permiso` hace que el lector ficticio conteste el código nuevo. Tiene su prueba.

### Lo que solo se puede comprobar en un Mac

AppleScript no se ejecuta en Linux. Aquí queda comprobado el camino de Python y la forma del texto.

- Que compila: lo dirá el CI de macOS al abrir el PR.
- Que macOS da −1743 al negar el permiso, que lo da en la primera orden a Mail y que el manejador lo captura: solo con un Mail real.
- Si el permiso se retira a mitad de una lectura, los `try` que ya existían pueden tragarse el error en un campo suelto, como hoy.

Prueba propuesta, no ejecutada: negar Mail a la aplicación que lanza `osascript` en Privacidad → Automatización, leer un buzón y ver el código. Después, volver a dar el permiso.

### Opción A, no hecha

1. Capturar stderr en un pipe propio, guardar en memoria los últimos 4096 bytes y buscar ahí `(-1743)` al final del mensaje.
2. A favor: casi todo se prueba en Linux con un proceso real; mis pruebas de esa versión pasaban.
3. En contra: `test_leer_mailapp.py`, línea 76, exige `stderr == DEVNULL`, y habría que cambiar esa prueba de seguridad.
4. La dirección la descartó porque ese cambio le corresponde al mantenedor.
5. Código y pruebas, por si la elige: `logs/corr2-opcion-A.diff` y `logs/corr2-opcion-A-test.py`.

## Arreglo 3: `medir`

`esperados` cuenta ternas (`lote_id`, `message_id`, `mail_id`) distintas; los tres campos existen con ese nombre en `session_log.jsonl`. Lote e identificador solo cuentan con la forma que escribe el plugin: `lote_id` de 32 cifras hexadecimales, `mail_id` entero positivo dentro de rango y carpetas de origen y destino no vacías. Si algo no la tiene, solo cuenta el `message_id` y la fila es un duplicado.

- Los casos del revisor dan `incompleto`. También uno que no estaba en su informe: un `mail_id` válido sin lote, que daba `valido`.

- Filas antiguas sin `lote_id`: un reintento sigue saliendo `incompleto`, aunque cambie el `mail_id`, porque no se distingue de un duplicado.

## Límites conocidos, sin arreglar

1. Hay caracteres que Unicode considera letra y no se ven (relleno hangul, U+3164): cuentan como palabras. En main ya pasaba con 30 caracteres o más.
2. Los controles U+001C a U+001F separan palabras y se conservan, como ya pasaba en textos largos.
3. Un Base64 repartido en líneas diminutas queda por debajo del umbral de S3 y ahora puede leerse si son tres trozos o más.
4. Las filas antiguas sin `lote_id` siguen dando `incompleto` con un reintento.

Ninguno me parece grave.

## Para el mantenedor

1. ¿Opción B, como está, o la A?
2. La tabla de etiquetas de `SKILL.md` define `[cuerpo no legible]` como «HTML sin texto plano extraíble». Ya era incompleto antes y no lo he tocado. ¿Se corrige?
