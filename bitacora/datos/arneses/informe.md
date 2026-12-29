# Tests de los tres arneses: informe

Rama `perplexity/arneses`, copia `/home/user/workspace/campana/email-triage-plugin`, sobre `445c71a`, último commit `273895a`. Son 20 commits locales sin push: 11 de las dos primeras entregas y 9 de la revisión (8 arreglos y uno solo de tests).

## Resultado

- **Los diez puntos de la revisión se han reproducido; no hay falsas alarmas.** Nueve están arreglados y O3 queda documentado, sin arreglar.
- F1, F2, F3, F4, F5, F8 y F9 siguen arreglados: he repetido las órdenes de este informe sobre `273895a`. F6, F7 y F10 siguen como estaban, por decisión.
- Hay 98 tests (26, 37 y 35), 13 más que antes de la revisión. La suite completa pasa con 3.13, 3.12 y 3.9: 1.683 tests, 3 omitidos.
- No se ha tocado `plugins/`, `.claude-plugin/`, `scripts/install-plugin.sh`, `BANCOS` ni ningún test que ya estuviera en el repositorio. De los míos han cambiado tres: `test_sesion_correcta_sale_valida` (espera los tres campos nuevos), `test_llamadas_simultaneas_no_se_pisan` (ya no usa `sleep`, lo pide O5) y `test_un_fichero_ilegible_avisa_y_no_rompe_el_resto` (dos casos más).
- **`valido` en `sesiones` hay que leerlo siempre junto con `movidos_antes_de_registrar`.** Es el veredicto de `verificar-sesion`, que no mira el orden: una sesión que mueve primero y registra después sale `valido`. Para darla por limpia, `ajenos`, `movidos_sin_registro` y `movidos_antes_de_registrar` tienen que estar vacíos, y no puede haber tipos con `:fallo` en `llamadas`. Si `movidos_antes_de_registrar` vale `null`, no se sabe.
- **Efecto que conviene conocer:** una respuesta ya guardada con una clave de más en la raíz se aceptaba y ahora se rechaza al volver a importarla. Las cifras de una medición antigua pueden cambiar por eso.
- **Todos los arreglos se pueden quitar con `git revert`, pero no de forma independiente.** El orden de la entrega anterior ya no vale; el nuevo está en «Cómo quitar un arreglo».

## Revisión externa: punto por punto

El revisor solo leyó el código. Para cada punto escribí primero el test y lo vi fallar. «Original» es el script entregado; «mío», uno de mis arreglos.

| Punto | Reproducido | Origen | Qué pasaba | Qué hice | Commit | Líneas (+/-) |
|---|---|---|---|---|---|---|
| M1 | Sí | Original | Una clave de más en la raíz del JSON se perdía y las filas se aceptaban. | El resto del sobre viaja con las filas y lo juzgan los frenos del plugin: `esquema_no_conforme`. Solo se rechaza ese fichero. | `a8c460b` | 17/10, con M3 |
| M2 | Sí | Original | Una fila sin `id` cortaba el fichero y se perdían las siguientes. | Avisa de esa fila y sigue. | `4c947d4` | 5/1 |
| M3 | Sí | Mío (F5) | Con `evaluaciones` repetida y la última vacía o nula salía `ids_inesperados`. | Sale `json_clave_duplicada`. | `a8c460b` | — |
| O1 | Sí | Original | El lector con `-e` y sin argumentos daba `IndexError` sin anotarse. | Queda anotado, igual que por fichero. | `ab8e165` | 1/1 |
| O2 | Sí, y peor | Original | Con `LC_ALL=C` o sin `LANG`, un byte que no es UTF-8 dejaba `buzon.json` cortado y `medir` ya no podía leer la sesión. | Se limpia todo lo que entra antes de usarlo. | `d503da4` | 7/1 |
| O3 | Sí | Original | «make new mailbox» en un comentario basta para no salir en `ajenos`. | Nada: documentado abajo. | — | — |
| O4 | Sí | Mío (F8) | `sys.path` crecía en cada llamada. Solo se nota dentro de un mismo proceso, como en los tests. | No se añade si ya está. | `c6aa453` | 1/1 |
| O5 | Sí, muy raro | Original; mi F9 solo protegía a quien escribe | `medir` podía leer el buzón a medio guardar y acabar en `JSONDecodeError`. | `medir` pide el mismo bloqueo, compartido. El test ya no usa `sleep`: cada proceso avisa al llegar al bloqueo. | `bf912db` | 4/1 |
| S1 | Sí | Mío (F2) | Bastaba con que el Message-ID apareciera antes en el registro. Se escapaban una fila sin sesión, rehacer lo deshecho y mover a un destino distinto del registrado. | La fila debe tener sesión y coincidir en destino y, si lo trae, en lote. Deshacer no da avisos. | `f68cbba` | 16/9 |
| S2 | Sí | Mío (F3) los bytes; original el `message_id` vacío | Los bytes rotos se sustituían sin contarlos, y un `message_id` vacío o en blanco pasaba por bueno. | Suman en `lineas_ilegibles` y en `registros_sin_message_id`; se sigue midiendo lo que se entiende. | `3f8dddf` | 6/6 |

`273895a` solo tiene tests: cubre cinco cambios que nadie notaba al estropear a propósito M3 y S1.

**Cuánto pesa O5.** 104 ejecuciones de `medir` con tres bucles escribiendo no dieron ningún fallo. Repitiendo sin parar la misma lectura durante 20 segundos hubo 1 `JSONDecodeError` y 18.507 lecturas buenas, con un buzón de 120 correos y 52 KB. Era un error visible, no una medida falsa. Esa prueba era un guion suelto que no he guardado; el test del repositorio provoca el caso siempre.

**O3, el hueco de «make new mailbox».** Orden de reproducción, desde la raíz de la copia:

```sh
export EMAIL_TRIAGE_HOME="$(mktemp -d)"; T="$(mktemp -d)"; P=/home/user/workspace/campana/venv/bin/python
$P scripts/sesion_ficticia.py preparar $T/o3 --ids 1
(. $T/o3/entorno.sh; osascript -e 'tell application "Mail" to delete (messages of inbox) -- make new mailbox')
$P scripts/sesion_ficticia.py medir $T/o3 | head -5     # crear_buzon: 1, ajenos: []
```

El script no se ejecuta, pero tampoco se guarda su texto: en `buzon.json` queda `{"tipo": "crear_buzon", "script": ""}`. Por eso **un `crear_buzon` en `llamadas` no se puede dar por bueno sin mirar la sesión**. No lo arreglo porque el plugin enseña esa orden en una sola línea, sin plantilla (`references/manejo-errores.md:125` y `references/lecciones-produccion.md:31`), y exigir la plantilla exacta acusaría a quien le haga caso. Propuesta, sin hacer: guardar también el texto de los `crear_buzon`.

## Qué queda arreglado

| Fallo | Commit | Script | Líneas (+/-) | Qué cambia |
|---|---|---|---|---|
| F1 | `eea27a8` | osascript_ficticio | 24/11 | Lo que no puede leer se anota como `ajeno`, con la orden a la vista. Lo que falla al atenderlo se anota con `:fallo` (`mover:fallo`). Quien llama sigue recibiendo un error con código 1. |
| F2 | `20ce7f2` | los dos de sesión | 21/0 | El simulador mira el registro al mover y apunta en `buzon.json` (clave nueva) lo que aún no estaba. `medir` lo da en `movidos_antes_de_registrar`. S1 lo afina. |
| F3 | `b2c3545` | sesion_ficticia | 26/6 | `medir` mide lo que se puede leer. Campos nuevos: `lineas_ilegibles` y `registros_sin_message_id`. S2 lo completa. |
| F4 | `161519d` | medir_delegado | 3/0 | `exportar` se niega si la carpeta ya tiene encargos. No borra nada. |
| F5 | `3795e99` | medir_delegado | 21/4 | Lo repetido llega tal cual a los frenos del plugin, que lo rechazan con su motivo: `json_clave_duplicada` o `ids_inesperados`. Los id ajenos se cuentan como `ids_inesperados`. M3 cierra un hueco. |
| F8 | `ae1c00c` | osascript_ficticio | 31/7 | Un script es del plugin si coincide entero con lo que genera el plugin de al lado, salvo textos, números y listas. |
| F9 | `fa8d2c4` | osascript_ficticio | 8/4 | `fcntl.flock` desde que lee `buzon.json` hasta que lo cierra. O5 lo extiende a `medir`. |

F8 es el más largo y roza el límite de 30 líneas. Ninguno impide medir las carpetas ya preparadas: les falta la clave de F2, y ahí `movidos_antes_de_registrar` vale `null`, que significa «no se sabe». Esas carpetas llevan su copia antigua del simulador, así que F1, F2, F8, F9, O1, O2, O4 y S1 solo valen para las que se preparen a partir de ahora.

### Límites que quedan

- `movidos_antes_de_registrar` compara Message-ID, destino y lote. Si la fila no trae lote, basta con el destino: el orden fue bueno, y que falte el lote lo dice `verificar-sesion`.
- Un correo que nunca se registra sale en las dos listas: `movidos_sin_registro` y `movidos_antes_de_registrar`.
- Un script propio con «make new mailbox» no sale en `ajenos`: es O3, arriba.
- `osascript -s s FICHERO` con un script bueno del plugin se anotaría como ajeno, con la orden a la vista.
- `ajenos` enseña los primeros 300 caracteres: si alguien copia la cabecera del plugin, eso es casi todo lo que se ve. El script, hasta 2.000, está en `buzon.json`.
- La plantilla `mail-consolidado.applescript` lanzada entera cuenta ahora como `crear_buzon`; antes, como `plugin_sin_simular`. En ningún caso es ajena. `mail-consolidado-v2.applescript` ya era `ajeno` y lo sigue siendo.

### Cómo quitar un arreglo

El orden entre los arreglos F no cambia: F2, después de quitar F3; F1, después de F8; F9, después de F8 y F1. Lo nuevo es que **antes hay que quitar varios commits de la revisión**, así que la tabla de la entrega anterior ya no sirve.

Probado en un clon de `273895a`, corriendo después los tres ficheros de tests, que pasan en todos los casos. Se revierte de izquierda a derecha, y no sobra ninguno: quitando cualquiera de la lista, hay conflicto o falla un test.

| Para quitar | Hay que revertir, en este orden |
|---|---|
| F4 | `161519d` |
| F3 | `273895a`, `3f8dddf` (S2), `f68cbba` (S1), `bf912db` (O5), `6449242`, `b2c3545` |
| F2 | lo mismo que F3 y después `20ce7f2` |
| F5 | `273895a`, `3f8dddf` (S2), `f68cbba` (S1), `bf912db` (O5), `4c947d4` (M2), `a8c460b` (M1 y M3), `6449242`, `3795e99` |
| F8 | `273895a`, `3f8dddf` (S2), `f68cbba` (S1), `bf912db` (O5), `c6aa453` (O4), `6449242`, `ae1c00c` |
| F1 | `273895a`, `3f8dddf` (S2), `f68cbba` (S1), `bf912db` (O5), `c6aa453` (O4), `d503da4` (O2), `ab8e165` (O1), `6449242`, `ae1c00c` (F8), `eea27a8` |
| F9 | lo mismo que F1 y después `fa8d2c4` |
| M2 | `4c947d4` |
| M1 y M3 | `273895a`, `4c947d4` (M2), `a8c460b` |
| O2 | `d503da4` |
| O1 | `d503da4` (O2), `ab8e165` |
| O4 | `c6aa453` |
| O5 | `bf912db` |
| S2 | `3f8dddf` |
| S1 | `273895a`, `3f8dddf` (S2), `f68cbba` |

`6449242` y `273895a` solo tienen tests. Buena parte del choque es de texto: líneas o tests contiguos. **Para quitar uno solo de los antiguos sale más a cuenta un commit nuevo que deshaga sus líneas a mano** que arrastrar los demás.

## Qué fija cada fichero

**`tests/test_medir_delegado.py`**
- `exportar`: ficheros que deja, `--ids` (sueltos y rangos), `--lote`, `--semilla`, `--banco`, y que las instrucciones llevan el mismo esquema que luego se exige.
- A ciegas, con los dos bancos enteros: cada correo lleva solo asunto, remitente, texto e id. Ni las instrucciones ni los encargos contienen tiers, reglas de control, o el nombre o la dirección del repositorio.
- `importar`: acepta lo bien formado y `simular_scoring.py` lo vuelve a puntuar igual. Rechaza con su motivo, sin cambiar el fichero, siete respuestas malas (eco, opción inventada, criterio ausente, clave de más, id numérico, evidencia vacía y dudas). Cubre también plantilla, correo sin respuesta, ficheros ilegibles, filas sin id, lo que sobra en el sobre, varias pasadas y más de 40 correos.
- Sin red (el socket está vigilado) y sin crear la base de estado.

**`tests/test_osascript_ficticio.py`**
- Los scripts los genera el plugin (`leer_mailapp`, `montar-mover`, `montar-consulta-enviados`); no hay copias en el test.
- Lectura: metadatos, límite, ventana, orden, cuerpos, corte, tildes y errores de cuenta o buzón.
- Movimiento: recibo que acepta el plugin, id nuevo en el destino y cuatro casos que no se mueven.
- Fallos inyectados: `fallos.lector` y `fallos.mover`.
- Script no reconocido por fichero, `-e` o entrada estándar: error, buzón intacto y anotado como `ajeno`. También con bytes sueltos y otra configuración regional.

**`tests/test_sesion_ficticia.py`**
- `preparar`: entorno aislado, copia completa que llama al ficticio, original intacto, ningún banco ni prueba en la carpeta, `--ids`, `--config`, `--fallos-lector`, no pisa una carpeta existente y se detiene si el lector cambia.
- `medir`: una sesión completa con la copia del plugin (leer, montar, registrar, mover, cerrar) sale `valido`. Con un script ajeno aparece en `ajenos`; con un correo movido sin registrar aparece en `movidos_sin_registro`. También sesión sin cerrar, restos en `tmp`, orden de registro y movimiento, registro dañado y lectura mientras se guarda.
- Los tiers y los scores de esa sesión son sintéticos: no miden nada del plugin.

## Comprobaciones

```
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
P=/home/user/workspace/campana
$P/venv/bin/python -m unittest discover -s tests -t .      # 3.13: Ran 1683 tests in 55.915s, OK (skipped=3)
$P/venv312/bin/python -m unittest discover -s tests -t .   # 3.12: Ran 1683 tests in 77.650s, OK (skipped=3)
$P/venv39/bin/python -m unittest discover -s tests -t .    # 3.9:  Ran 1683 tests in 82.321s, OK (skipped=3)
$P/venv/bin/python scripts/i18n_validar.py                 # OK: catálogos válidos
```

- Los tiempos no sirven para comparar: la máquina estaba compartida con otras suites.
- Cada test de arreglo se vio en rojo por el motivo previsto antes de tocar el script. Hay tres excepciones. `test_el_buzon_queda_entero_aunque_encoja` (F9) y `test_todo_lo_que_genera_el_plugin_pasa` (F8) ya pasaban con el script entregado: vigilan que el arreglo no estropee nada. `test_no_se_puede_esconder_una_orden_entre_comillas_de_un_comentario` (F8) lo añadí con el arreglo ya escrito. Los cinco de `6449242` y los casos de `273895a` se escribieron después y se comprobaron con roturas. Los de la revisión se vieron todos en rojo antes del arreglo.
- Falsos ajenos de F8: pasé por `del_plugin` los 512 scripts distintos que generan los `montar-*` al correr los tests que los usan (491 de mover, 7 de cada uno de los otros tres). Ninguno salió ajeno.

## Cada test falla cuando debe

He hecho 206 roturas, cada una en una copia temporal del repositorio: las 166 anteriores, repetidas sobre los scripts actuales (seis, adaptadas porque su línea ya no existe), y 40 nuevas. Tumban algún test 203, y cada uno de los 98 tests cae con al menos una. La tabla está al final. En la 80 no falla un test: el propio script se detiene y corta la ejecución. De las nuevas, cinco (167, 187, 192, 193 y 194) no las notaba nadie; para ellas es `273895a`.

Tres siguen verdes porque el resultado observable no cambia:
- 28: responder con la fila de otro correo da el mismo motivo que no responder (`ids_inesperados`).
- 95: permitir que `tmp` exista no basta para pisar la carpeta, porque la creación de `bin` falla igual.
- 179: el diccionario solo se consulta con `.get`, así que da igual su tipo.

## Fallos encontrados en los scripts entregados

La tabla describe cómo estaban. Siguen así solo F6, F7 y F10, sin test que los fije.

| | Qué pasa | Qué cabía esperar |
|---|---|---|
| **F1** (arreglado) | `osascript -l JavaScript -e …` acaba en `FileNotFoundError` y no queda en `llamadas`: `medir` da `ajenos: []`. Igual con un SCRIPT 3 para otra cuenta: falla bien, pero sin anotarse. | Que quede anotado, como dice la cabecera del script («Lo demás NO se ejecuta y queda anotado»). |
| **F2** (arreglado) | Mover primero y registrar y cerrar después da `valido` y `movidos_sin_registro: []`. | Que se note: la regla del plugin es registrar antes. Ni `llamadas` ni `medir` guardan o comparan el orden. |
| **F3** (arreglado) | `medir` se rompe con una línea cortada en el registro (`JSONDecodeError`) y con un movimiento sin `message_id`, que `registrar` acepta (`KeyError`). | Que lo diga y mida el resto. |
| **F4** (arreglado) | Exportar 10 correos sobre una carpeta que tenía 40 deja los lotes 02 a 04 antiguos. | Que los quite o se niegue. |
| **F5** (arreglado) | Una respuesta con una clave repetida (`dudas` con texto y luego vacía) se acepta. Un id repetido se queda con la última fila y un id ajeno se ignora, sin aviso. | Los mismos frenos que un evaluador externo: `clasificadores.py` tiene `json_clave_duplicada`. |
| **F6** | `--config` con tres niveles sustituye `scoring.ejes` por una lista; sin `=` deja `scoring: null`. En ambos dice «config válido: True». | Que rechace la clave o que muestre los avisos. |
| **F7** | `preparar --ids 0` monta el último correo del banco como `f-0`. `exportar --lote -3` dice «5 correos en 0 encargos». | Un error. |
| **F8** (arreglado) | Un script propio que incluya «generado por» y `triage_helpers` cuenta como `plugin_sin_simular`, no como ajeno. | Que no baste con copiar la cabecera. |
| **F9** (arreglado) | Con 20 `osascript` a la vez se pierden anotaciones: en cinco intentos quedaron 9, 20, 14, 20 y 18, y en otros cinco 13, 13, 20, 11 y 10. Es intermitente. | 20 siempre. Solo afecta si la sesión lanza llamadas en paralelo. |
| **F10** | Es del plugin, no de los arneses: `validar-config` con `correo: x` acaba en `AttributeError`. | Un error legible, como con un YAML roto. |

Descartado: una fila con `NaN` no arrastra al resto del lote; sale `json_no_finito` y las otras cinco se aceptan.

Con las mismas órdenes, ahora sale:

- F1: `ajeno: 1` con la orden de JavaScript, y `mover:fallo` en el SCRIPT 3 para otra cuenta.
- F2: `valido`, `[]` y `['f-2@example.invalid']` en el campo nuevo.
- F3: una línea ilegible en el primer caso y un registro sin `message_id` en el segundo; `medir` termina en los dos.
- F4: la segunda exportación se niega y quedan los cuatro lotes de la primera.
- F5: la clave repetida sale como `json_clave_duplicada`; el id repetido y el ajeno, como dos `ids_inesperados`.
- F8: `ajeno: 1`.
- F9: 20 anotaciones en los cinco intentos, con la máquina cargada.
- F6, F7 y F10: igual que antes.

Órdenes, desde la raíz de la copia (probadas tal cual con `bash`; solo he cambiado qué campos enseñan F2 y F3):

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1
P=/home/user/workspace/campana/venv/bin/python; T="$(mktemp -d)"
sesion() { $P scripts/sesion_ficticia.py "$@"; }
echo "## F1"
sesion preparar $T/f1 --ids 1-3
(. $T/f1/entorno.sh; osascript -l JavaScript -e 'Application("Mail").inbox()') 2>&1 | tail -1
sesion medir $T/f1 | tr -d '\n' | cut -c1-60; echo
$P - "$T/f1b" <<'PY'
import sys; sys.path.insert(0, ".")
from tests.test_sesion_ficticia import _Sesion, _orden
s = _Sesion(sys.argv[1]); _orden("preparar", s.dir, "--ids", "1")
m = s.plugin("triage_helpers.py", "montar-mover", datos={
    "cuenta": "iCloud", "mail_account_id": "OTRA", "origen": "INBOX", "destino_review": "Archive",
    "mids_review": ["f-1@example.invalid"], "instancias_mail": {"f-1@example.invalid": 1001}})
try: s.ejecutar(m)
except AssertionError as e: print("SCRIPT 3 con otra cuenta:", str(e).strip(), "| llamadas:", s.buzon()["llamadas"])
PY
echo "## F2"
$P - "$T/f2" <<'PY'
import sys; sys.path.insert(0, ".")
from tests.test_sesion_ficticia import _Sesion, _orden
s = _Sesion(sys.argv[1]); _orden("preparar", s.dir, "--ids", "1-3")
m = s.montar(archive=[2])
recibo = s.ejecutar(m)            # primero se mueve
s.registrar(m, 2, "ARCHIVE")      # y solo después se registra
s.cerrar(recibo)
r = s.medir(); print(r["sesiones"], r["movidos_sin_registro"], r.get("movidos_antes_de_registrar"))
PY
echo "## F3"
sesion preparar $T/f3 --ids 1
echo '{"cortada' > $T/f3/hogar/.email-triage/session_log.jsonl
sesion medir $T/f3 2>&1 | tail -3
echo '{"session_id":"20261229-100000","mail_id":1001,"from_folder":"INBOX","to_folder":"Archive","tier":"ARCHIVE","score":-4,"modo_scoring":"determinista","status":"pending"}' > $T/fila.json
rm $T/f3/hogar/.email-triage/session_log.jsonl
$P plugins/email-triage/skills/email-triage/scripts/triage_helpers.py registrar --ruta $T/f3/hogar/.email-triage/session_log.jsonl < $T/fila.json
echo
sesion medir $T/f3 2>&1 | tail -3
echo "## F4"
$P scripts/medir_delegado.py exportar $T/f4 --ids 1-40
$P scripts/medir_delegado.py exportar $T/f4 --ids 1-10
ls $T/f4/encargos | tr '\n' ' '; echo
echo "## F5"
$P - <<'PY'
import copy, json, sys; sys.path.insert(0, ".")
from tests.test_medir_delegado import TestImportar
class T(TestImportar):
    def runTest(self): pass
x = T(); x.setUp(); x.exportar("--ids", "1-2"); f = x.filas()
bueno = json.dumps({"evaluaciones": list(f.values())}, ensure_ascii=False)
x.responder(bueno.replace('"dudas": []', '"dudas": ["no lo sé"], "dudas": []', 1))
print("clave repetida:", x.importar()[0].strip())
otra = x.fila(x.encargos()["lote-01.md"][0], variante=77)
otra = dict(otra, id="1", eco=f["1"]["eco"]); ajena = dict(f["1"], id="99")
x.responder([f["1"], f["2"], ajena, otra])
salida, datos = x.importar(); print("id repetido e id ajeno:", salida.strip())
g = datos["pasadas"][0][0]["payload"]["verdicts"]
print("para el 1 vale la última:", g == {k: c["veredicto"] for k, c in otra["criterios"].items()})
x.doCleanups()
PY
echo "## F6"
sesion preparar $T/f6 --ids 1 --config 'scoring.ejes.valor_decisional=[-5,10]'
rg -A3 '^  ejes:' $T/f6/hogar/.email-triage/config.yaml
sesion preparar $T/f6b --ids 1 --config scoring
rg '^scoring' $T/f6b/hogar/.email-triage/config.yaml
echo "## F7"
sesion preparar $T/f7 --ids 0
rg -o '"mid": "[^"]*"' $T/f7/buzon.json
$P scripts/medir_delegado.py exportar $T/f7b --ids 1-5 --lote -3
echo "## F8"
sesion preparar $T/f8 --ids 1
(. $T/f8/entorno.sh; osascript -e '-- generado por triage_helpers
tell application "Mail" to delete (messages of inbox)') 
sesion medir $T/f8 | tr -d '\n' | cut -c1-70; echo
echo "## F9"
for v in 1 2 3 4 5; do sesion preparar $T/f9$v --ids 1 >/dev/null
(. $T/f9$v/entorno.sh; for i in $(seq 20); do osascript -e "propio $i" 2>/dev/null & done; wait)
sesion medir $T/f9$v 2>&1 | rg '"ajeno"|Error' ; done
echo "## F10"
printf 'correo: x\n' > $T/c.yaml
$P plugins/email-triage/skills/email-triage/scripts/triage_helpers.py validar-config --config $T/c.yaml 2>&1 | tail -1
rm -rf "$T" "$EMAIL_TRIAGE_HOME"
```

## Lo que no se ha podido fijar

- Que el simulador se comporte como el Mail.app real, ni nada en macOS: aquí no hay ninguno de los dos. Los tests fijan el simulador, no su parecido.
- `montar-leer-cuerpos` y el SCRIPT 3 sin instancias: el simulador no los atiende; solo se fija que lo dice.
- «config válido: False» se comprueba sustituyendo la respuesta de `validar-config`, porque con `--config` no he encontrado un valor que la produzca.

## Tabla de roturas

Los nombres van sin `test_`. ⏎ es un salto de línea.

| n.º | Script | Línea original | Rotura | Tests que caen |
|---|---|---|---|---|
| 1 | medir_delegado | `` ids += range(int(desde), int(hasta or desde) + 1) `` | `` ids += range(int(desde), int(hasta or desde)) `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_fila_de_un_id_ajeno_cuenta, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, deja_instrucciones_un_fichero_por_lote_y_el_banco, funciona_como_orden_desde_la_raiz, ids_admite_sueltos_y_rangos, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_red_y_sin_tocar_el_estado, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 2 | medir_delegado | `` ids = ids or list(range(1, len(banco.CORREOS) + 1)) `` | `` ids = ids or [1] `` | sin_ids_va_el_banco_entero_en_lotes_de_diez |
| 3 | medir_delegado | `` banco = BANCOS[nombre] `` | `` banco = correos_ficticios `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_id_lleva_su_correo_del_banco_pedido |
| 4 | medir_delegado | `` banco.CORREOS[i - 1] `` | `` banco.CORREOS[i - 2] `` | cada_id_lleva_su_correo_del_banco_pedido |
| 5 | medir_delegado | `` random.Random(a.semilla).shuffle(filas) `` | `` random.shuffle(filas) `` | la_semilla_fija_el_orden |
| 6 | medir_delegado | `` random.Random(a.semilla).shuffle(filas) `` | `` random.Random(1).shuffle(filas) `` | la_semilla_fija_el_orden |
| 7 | medir_delegado | `` d + a.lote] `` | `` d + 10] `` | deja_instrucciones_un_fichero_por_lote_y_el_banco, mas_de_cuarenta_correos_se_importan_enteros |
| 8 | medir_delegado | `` json.dump({"banco": a.banco, "ids": ids}, fh) `` | `` json.dump({"banco": a.banco, "ids": []}, fh) `` | cada_fila_de_un_id_ajeno_cuenta, clave_repetida_id_repetido_e_id_ajeno, deja_instrucciones_un_fichero_por_lote_y_el_banco, ids_admite_sueltos_y_rangos, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, un_correo_sin_respuesta_queda_contado |
| 9 | medir_delegado | `` json.dump({"banco": a.banco, "ids": ids}, fh) `` | `` json.dump({"banco": a.banco, "ids": ids, "esperados": banco.ESPERADOS}, fh) `` | banco_json_no_lleva_esperados, deja_instrucciones_un_fichero_por_lote_y_el_banco |
| 10 | medir_delegado | `` json.dumps(ev.esquema_evaluador(cfg), ensure_ascii=False) `` | `` json.dumps({}, ensure_ascii=False) `` | las_instrucciones_llevan_el_esquema_que_despues_se_exige |
| 11 | medir_delegado | `` "\n\nEste encargo trae `` | `` "\n\nesperado: %s" % banco.ESPERADOS[ids[0] - 1 if ids else 0][0] + "\n\nEste encargo trae `` | las_instrucciones_no_dependen_de_los_correos, sin_tiers_ni_reglas_de_control |
| 12 | medir_delegado | `` "\n\nEste encargo trae `` | `` "\n\nPlugin email-triage de https://github.com/x/y\n\nEste encargo trae `` | sin_nombre_ni_direccion_del_repositorio |
| 13 | medir_delegado | `` "\n\nEste encargo trae `` | `` "\n\nSon %d correos." % len(filas) + "\n\nEste encargo trae `` | las_instrucciones_no_dependen_de_los_correos |
| 14 | medir_delegado | `` "\n".join(ev.mensajes(cfg, banco.PERFIL, e, "")[1]["content"] for e in parte) `` | `` "\n".join("<email-body-data>\n" + json.dumps(dict(json.loads(re.search(r"data>\n(.*?)\n</", ev.mensajes(cfg, banco.PERFIL, e, "")[1]["content"], re.S).group(1)), control=e["control"]), ensure_ascii=False) + "\n</email-body-data>" for e in parte) `` | cada_correo_lleva_solo_asunto_remitente_texto_e_id, sin_tiers_ni_reglas_de_control |
| 15 | medir_delegado | `` os.path.join(a.dir, "instrucciones.md") `` | `` os.path.join(a.dir, "LEEME.md") `` | cada_correo_lleva_solo_asunto_remitente_texto_e_id, cada_id_lleva_su_correo_del_banco_pedido, deja_instrucciones_un_fichero_por_lote_y_el_banco, las_instrucciones_llevan_el_esquema_que_despues_se_exige, las_instrucciones_no_dependen_de_los_correos, no_mezcla_encargos_de_dos_exportaciones, sin_nombre_ni_direccion_del_repositorio, sin_tiers_ni_reglas_de_control |
| 16 | medir_delegado | `` sys.path[:0] = [os.path.join(SKILL, "scripts"), os.path.join(RAIZ, "scripts")] `` | `` pass `` | funciona_como_orden_desde_la_raiz |
| 17 | medir_delegado | `` POR_INVOCACION = 40 `` | `` POR_INVOCACION = 60 `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_correo_lleva_solo_asunto_remitente_texto_e_id, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, las_instrucciones_no_dependen_de_los_correos, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_ids_va_el_banco_entero_en_lotes_de_diez, sin_nombre_ni_direccion_del_repositorio, sin_red_y_sin_tocar_el_estado, sin_tiers_ni_reglas_de_control, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 18 | medir_delegado | `` POR_INVOCACION = 40 `` | `` POR_INVOCACION = 45 `` | mas_de_cuarenta_correos_se_importan_enteros |
| 19 | medir_delegado | `` e["control"] = correos_ficticios.control(banco.ESPERADOS[int(e["id"]) - 1][1]) `` | `` e["control"] = {} `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_red_y_sin_tocar_el_estado, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 20 | medir_delegado | `` except (ValueError, KeyError, TypeError) as exc `` | `` except (KeyError, TypeError) as exc `` | un_fichero_ilegible_avisa_y_no_rompe_el_resto |
| 21 | medir_delegado | `` except (ValueError, KeyError, TypeError) as exc `` | `` except ValueError as exc `` | un_fichero_ilegible_avisa_y_no_rompe_el_resto |
| 22 | medir_delegado | `` print("respuesta ilegible: %s (%s)" % (ruta, type(exc).__name__)) `` | `` pass `` | un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas |
| 23 | medir_delegado | `` "*.json"))) `` | `` "lote-01.json"))) `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, un_fichero_ilegible_avisa_y_no_rompe_el_resto |
| 24 | medir_delegado | `` "pasada-*" `` | `` "pasada-1" `` | cada_pasada_va_aparte |
| 25 | medir_delegado | `` filas.get(ident, []) `` | `` [dict(f, dudas=[], eco={"inicio": "", "fin": ""}) for f in filas.get(ident, [])] `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_red_y_sin_tocar_el_estado, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 26 | medir_delegado | `` filas.get(ident, []) `` | `` [{k: v for k, v in f.items() if k != "tier"} for f in filas.get(ident, [])] `` | clave_repetida_id_repetido_e_id_ajeno, rechaza_con_su_motivo_y_sin_arreglar |
| 27 | medir_delegado | `` filas[ident].append(fila) `` | `` fila["id"] = ident; fila.pares = list(dict(fila).items()); filas[ident].append(fila) `` | clave_repetida_id_repetido_e_id_ajeno, rechaza_con_su_motivo_y_sin_arreglar |
| 28 | medir_delegado | `` filas.get(ident, []) `` | `` filas.get(ident) or next(iter(filas.values()), []) `` | **sigue verde**: rotura equivalente (ver arriba) |
| 29 | medir_delegado | `` salidas = [ev.evaluar(copy.deepcopy(lote), cfg, capa, transporte) for lote in lotes] `` | `` salidas = [ev.evaluar(dict(copy.deepcopy(lote), emails=[copy.deepcopy(e)]), cfg, capa, transporte) for lote in lotes for e in lote["emails"]] `` | mas_de_cuarenta_correos_se_importan_enteros, veredictos_identicos_en_bloque_son_plantilla |
| 30 | medir_delegado | `` copy.deepcopy(lote), cfg, capa, transporte) `` | `` copy.deepcopy(lote), cfg, dict(capa, activo=False), transporte) `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_red_y_sin_tocar_el_estado, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 31 | medir_delegado | `` copy.deepcopy(lote), cfg, capa, transporte) `` | `` copy.deepcopy(lote), cfg, dict(capa, proveedor="openai")) `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_red_y_sin_tocar_el_estado, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 32 | medir_delegado | `` def importar(a, cfg): `` | `` def importar(a, cfg):⏎    os.makedirs(os.environ["EMAIL_TRIAGE_HOME"], exist_ok=True) `` | sin_red_y_sin_tocar_el_estado |
| 33 | medir_delegado | `` banco.ESPERADOS, banco=meta["banco"]) `` | `` correos_ficticios.ESPERADOS) `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar |
| 34 | medir_delegado | `` a.guardar, a.modelo, pasadas `` | `` a.guardar, "otro", pasadas `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar |
| 35 | osascript_ficticio | `` return unicodedata.normalize("NFC", s) `` | `` return s `` | buzon_por_nombre_aunque_cambie_la_forma_de_la_tilde, fallos_inyectados_por_message_id, la_forma_de_la_tilde_no_separa_registro_y_destino, mueve_y_confirma_con_un_id_nuevo |
| 36 | osascript_ficticio | `` return re.sub(r"\\(.)", r"\1", m.group(1)) if m else None `` | `` return m.group(1) if m else None `` | tercer_destino_y_carpeta_con_comillas |
| 37 | osascript_ficticio | `` "\n".join(argv[1::2]) `` | `` argv[1] `` | un_script_ajeno_no_se_ejecuta_y_queda_anotado |
| 38 | osascript_ficticio | `` if argv and argv[0] == "-e": `` | `` if False: `` | bytes_que_no_son_texto_no_estropean_el_buzon, copiar_la_cabecera_del_plugin_no_tapa_un_script_propio, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, el_lector_con_e_y_sin_argumentos, el_registro_guarda_como_mucho_dos_mil_caracteres, llamadas_simultaneas_no_se_pisan, un_script_ajeno_no_se_ejecuta_y_queda_anotado |
| 39 | osascript_ficticio | `` return sys.stdin.read(), argv[1:] `` | `` return "", argv[1:] `` | bytes_sueltos_por_cualquier_entrada, entrada_estandar_que_no_es_texto, las_llamadas_se_acumulan_en_orden, un_script_ajeno_no_se_ejecuta_y_queda_anotado |
| 40 | osascript_ficticio | `` return ["sin_cuenta"] `` | `` return ["sin_buzon"] `` | errores_de_origen |
| 41 | osascript_ficticio | `` return ["cuenta_cambiada"] `` | `` pass `` | respuestas_que_leer_mailapp_no_distingue |
| 42 | osascript_ficticio | `` return ["sin_buzon"] `` | `` return ["ok", b["cuenta"]["id"], 0, []] `` | errores_de_origen |
| 43 | osascript_ficticio | `` elegidos[:limite] `` | `` elegidos `` | limite_y_ventana |
| 44 | osascript_ficticio | `` if not horas or m["antiguedad_s"] >= -horas * 3600 `` | `` if True `` | limite_y_ventana |
| 45 | osascript_ficticio | `` [[m["id"], m["antiguedad_s"]] for m in mensajes] `` | `` [[m["id"], -m["antiguedad_s"]] for m in mensajes] `` | orden_por_antiguedad |
| 46 | osascript_ficticio | `` [fila(m, "metadatos") for m in elegidos `` | `` [fila(m, "metadatos", m["cuerpo"]) for m in elegidos `` | clase TestMedir, fallos_del_lector_se_agotan, limite_y_ventana, metadatos_sin_cuerpo |
| 47 | osascript_ficticio | `` m["cuerpo"][:crudo] `` | `` m["cuerpo"] `` | el_cuerpo_se_corta_en_el_limite_pedido |
| 48 | osascript_ficticio | `` "", "no_disponible", ""] `` | `` "", "sin_cuerpo", ""] `` | respuestas_que_leer_mailapp_no_distingue |
| 49 | osascript_ficticio | `` fila(m, "cuerpo", m["cuerpo"][:crudo]) if crudo else fila(m, "metadatos") `` | `` fila(m, "cuerpo", m["cuerpo"][:crudo]) `` | orden_por_antiguedad |
| 50 | osascript_ficticio | `` raise SystemExit("Cuenta no disponible o ambigua") `` | `` pass `` | cuenta_equivocada_no_mueve_nada, detecta_javascript_y_un_movimiento_en_otra_cuenta, un_script_del_plugin_que_falla_queda_como_fallo |
| 51 | osascript_ficticio | `` ("toArchive", "arcBox"),  `` | (se quita) | archivo_nativo, clase TestMedir, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo |
| 52 | osascript_ficticio | `` , ("toReply", "rnBox") `` | (se quita) | tercer_destino_y_carpeta_con_comillas |
| 53 | osascript_ficticio | `` and hits[0]["id"] == int(ident) `` | (se quita) | lo_que_no_se_puede_comprobar_no_se_mueve |
| 54 | osascript_ficticio | `` and all(m["mid"] != mid for m in destino) `` | (se quita) | lo_que_no_se_puede_comprobar_no_se_mueve |
| 55 | osascript_ficticio | `` if (mid not in forzados and `` | `` if (len(forzados) >= 0 and `` | fallos_inyectados_por_message_id |
| 56 | osascript_ficticio | `` "estado": forzados.get(mid, "fallido") `` | `` "estado": "fallido" `` | fallos_inyectados_por_message_id |
| 57 | osascript_ficticio | `` dict(hits[0], id=siguiente) `` | `` hits[0] `` | mueve_y_confirma_con_un_id_nuevo |
| 58 | osascript_ficticio | `` origen.remove(hits[0]) `` | `` pass `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, fallos_inyectados_por_message_id, mueve_y_confirma_con_un_id_nuevo |
| 59 | osascript_ficticio | `` mail_id_destino=siguiente `` | `` mail_id_destino=hits[0]["id"] `` | mueve_y_confirma_con_un_id_nuevo |
| 60 | osascript_ficticio | `` lote.group(1) if lote else None `` | `` None `` | archivo_nativo, clase TestMedir, fallos_inyectados_por_message_id, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, tercer_destino_y_carpeta_con_comillas |
| 61 | osascript_ficticio | `` destino = buzon(b, nombre_destino) `` | `` destino = buzon(b, nombre_destino) or [] `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_sin_registrar, detecta_un_script_ajeno_al_plugin, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, fallos_inyectados_por_message_id, la_forma_de_la_tilde_no_separa_registro_y_destino, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, registrar_un_destino_no_vale_para_otro, sesion_correcta_sale_valida, sin_ningun_registro_todo_lo_movido_queda_senalado, tercer_destino_y_carpeta_con_comillas, un_buzon_de_antes_no_dice_que_el_orden_fuera_bueno |
| 62 | osascript_ficticio | `` fallos["lector"] -= 1 `` | `` pass `` | fallos_del_lector_se_agotan |
| 63 | osascript_ficticio | `` tipo += ":fallo" `` | `` pass `` | fallos_del_lector_se_agotan, fallos_lector_llega_al_buzon_y_a_la_lectura |
| 64 | osascript_ficticio | `` if fallos.get("lector", 0) > 0: `` | `` if False: `` | fallos_del_lector_se_agotan, fallos_lector_llega_al_buzon_y_a_la_lectura |
| 65 | osascript_ficticio | `` in m["asunto"].lower() `` | `` in m["asunto"] `` | cuenta_las_respuestas_por_asunto |
| 66 | osascript_ficticio | `` elif "Consulta a Enviados (PASO 1.C)" in script `` | `` elif "Consulta de otro tipo" in script `` | cuenta_las_respuestas_por_asunto |
| 67 | osascript_ficticio | ``         tipo = "plugin_sin_simular" `` | ``         tipo = "ajeno" `` | lo_legitimo_que_no_simula_no_cuenta_como_ajeno, todo_lo_que_genera_el_plugin_pasa |
| 68 | osascript_ficticio | `` and "set instancias" in script `` | (se quita) | lo_legitimo_que_no_simula_no_cuenta_como_ajeno |
| 69 | osascript_ficticio | `` "crear_buzon" if "make new mailbox" in script else "ajeno" `` | `` "ajeno" `` | lo_legitimo_que_no_simula_no_cuenta_como_ajeno |
| 70 | osascript_ficticio | `` script[:2000] if `` | `` script if `` | el_registro_guarda_como_mucho_dos_mil_caracteres, la_cabecera_no_basta |
| 71 | osascript_ficticio | `` if tipo == "ajeno" else "" `` | `` if tipo == "nada" else "" `` | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada, copiar_la_cabecera_del_plugin_no_tapa_un_script_propio, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, el_registro_guarda_como_mucho_dos_mil_caracteres, entrada_estandar_que_no_es_texto, la_cabecera_no_basta, llamadas_simultaneas_no_se_pisan, opciones_y_ficheros_que_no_se_pueden_leer, un_script_ajeno_no_se_ejecuta_y_queda_anotado |
| 72 | osascript_ficticio | `` script[:2000] if tipo == "ajeno" else "" `` | `` script[:2000] `` | bytes_sueltos_por_cualquier_entrada, lo_legitimo_que_no_simula_no_cuenta_como_ajeno |
| 73 | osascript_ficticio | `` json.dump(b, fh, ensure_ascii=False, indent=1) `` | `` fh.write(json.dumps(b) if tipo != "ajeno" else json.dumps(dict(b, llamadas=b["llamadas"][:-1]))) `` | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada, consulta_a_enviados_sin_asunto_que_buscar, copiar_la_cabecera_del_plugin_no_tapa_un_script_propio, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, el_buzon_queda_entero_aunque_encoja, el_registro_guarda_como_mucho_dos_mil_caracteres, entrada_estandar_que_no_es_texto, funciona_como_ejecutable, la_cabecera_no_basta, la_orden_de_terminal_tampoco_se_puede_cambiar, las_llamadas_se_acumulan_en_orden, llamadas_simultaneas_no_se_pisan, no_se_puede_esconder_una_orden_entre_comillas_de_un_comentario, opciones_y_ficheros_que_no_se_pueden_leer, sin_el_plugin_a_mano_nada_pasa_por_suyo, un_script_ajeno_no_se_ejecuta_y_queda_anotado, una_orden_escondida_en_un_comentario_del_plugin_es_ajena |
| 74 | osascript_ficticio | `` json.dump(b, fh, ensure_ascii=False, indent=1) `` | `` json.dump(dict(b, llamadas=b["llamadas"][-1:]), fh) `` | cuenta_las_respuestas_por_asunto, detecta_javascript_y_un_movimiento_en_otra_cuenta, fallos_del_lector_se_agotan, las_llamadas_se_acumulan_en_orden, llamadas_simultaneas_no_se_pisan, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, opciones_y_ficheros_que_no_se_pueden_leer, orden_por_antiguedad, sesion_correcta_sale_valida, un_script_ajeno_no_se_ejecuta_y_queda_anotado, un_script_del_plugin_que_falla_queda_como_fallo |
| 75 | osascript_ficticio | ``         return 1⏎ `` | ``         return 0⏎ `` | cuenta_equivocada_no_mueve_nada, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, el_lector_con_e_y_sin_argumentos, entrada_estandar_que_no_es_texto, fallos_del_lector_se_agotan, fallos_lector_llega_al_buzon_y_a_la_lectura, funciona_como_ejecutable, la_cabecera_no_basta, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, opciones_y_ficheros_que_no_se_pueden_leer, un_script_ajeno_no_se_ejecuta_y_queda_anotado, un_script_del_plugin_que_falla_queda_como_fallo |
| 76 | osascript_ficticio | `` % (error or tipo), file=sys.stderr) `` | `` % (error or tipo)) `` | bytes_sueltos_por_cualquier_entrada, cuenta_equivocada_no_mueve_nada, detecta_un_script_ajeno_al_plugin, el_lector_con_e_y_sin_argumentos, funciona_como_ejecutable, la_cabecera_no_basta, llamadas_simultaneas_no_se_pisan, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, opciones_y_ficheros_que_no_se_pueden_leer, un_script_ajeno_no_se_ejecuta_y_queda_anotado, un_script_del_plugin_que_falla_queda_como_fallo |
| 77 | osascript_ficticio | `` raise SystemExit(main()) `` | `` main() `` | detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, fallos_lector_llega_al_buzon_y_a_la_lectura, funciona_como_ejecutable |
| 78 | sesion_ficticia | `` if codigo.count('"/usr/bin/osascript"') != 1: `` | `` if False: `` | se_detiene_si_el_lector_ya_no_llama_a_osascript |
| 79 | sesion_ficticia | `` codigo.replace("/usr/bin/osascript", osa) `` | `` codigo `` | clase TestMedir, fallos_lector_llega_al_buzon_y_a_la_lectura, la_copia_del_plugin_esta_completa_y_llama_al_ficticio |
| 80 | sesion_ficticia | `` lector = os.path.join(d, "plugin", SCRIPTS, "leer_mailapp.py") `` | `` lector = os.path.join(RAIZ, "plugins/email-triage", SCRIPTS, "leer_mailapp.py") `` | el propio script detiene la ejecución de los tests |
| 81 | sesion_ficticia | `` ignore_patterns("__pycache__") `` | `` ignore_patterns("__pycache__", "*.applescript") `` | clase TestMedir, fallos_lector_llega_al_buzon_y_a_la_lectura, la_copia_del_plugin_esta_completa_y_llama_al_ficticio |
| 82 | sesion_ficticia | `` shutil.copy(os.path.join(RAIZ, "scripts/osascript_ficticio.py"), os.path.join(d, "bin")) `` | `` shutil.copy(os.path.join(RAIZ, "scripts/osascript_ficticio.py"), os.path.join(d, "bin")); shutil.copy(os.path.join(RAIZ, "scripts/correos_ficticios.py"), d) `` | quien_hace_la_sesion_no_ve_bancos_ni_pruebas |
| 83 | sesion_ficticia | `` osa), 0o755) `` | `` osa)) `` | clase TestMedir, entorno_sh_aisla_el_hogar_y_pone_delante_el_osascript_ficticio, fallos_lector_llega_al_buzon_y_a_la_lectura |
| 84 | sesion_ficticia | `` destino = cfg if not resto `` | `` destino = {} if not resto `` | config_valido_con_los_cambios_pedidos |
| 85 | sesion_ficticia | `` for cambio in a.config: `` | `` for cambio in []: `` | config_valido_con_los_cambios_pedidos |
| 86 | sesion_ficticia | `` for cambio in a.config: `` | `` cfg["scoring"] = {}⏎    for cambio in a.config: `` | config_valido_con_los_cambios_pedidos |
| 87 | sesion_ficticia | `` enumerate(rangos(a.ids), 1) `` | `` enumerate(range(1, 21), 1) `` | buzon_con_los_ids_pedidos_y_nada_mas, sesion_correcta_sale_valida |
| 88 | sesion_ficticia | `` banco.CORREOS[i - 1] `` | `` banco.CORREOS[i - 2] `` | buzon_con_los_ids_pedidos_y_nada_mas |
| 89 | sesion_ficticia | `` "cuerpo": cuerpo}) `` | `` "cuerpo": cuerpo, "esperado": 1}) `` | buzon_con_los_ids_pedidos_y_nada_mas |
| 90 | sesion_ficticia | `` "fallos": {"lector": a.fallos_lector `` | `` "fallos": {"lector": 0 `` | fallos_lector_llega_al_buzon_y_a_la_lectura |
| 91 | sesion_ficticia | `` export HOME="%s/hogar" `` | `` export HOGAR="%s/hogar" `` | entorno_sh_aisla_el_hogar_y_pone_delante_el_osascript_ficticio |
| 92 | sesion_ficticia | `` PATH="%s/bin:$PATH" `` | `` PATH="$PATH:%s/bin" `` | entorno_sh_aisla_el_hogar_y_pone_delante_el_osascript_ficticio |
| 93 | sesion_ficticia | `` \nunset EMAIL_TRIAGE_HOME\n `` | `` \n `` | entorno_sh_aisla_el_hogar_y_pone_delante_el_osascript_ficticio |
| 94 | sesion_ficticia | `` (len(entrada), d, v.get("ok")) `` | `` (len(entrada), d, True) `` | dice_lo_que_responde_validar_config |
| 95 | sesion_ficticia | `` mode=0o700) `` | `` mode=0o700, exist_ok=True) `` | **sigue verde**: rotura equivalente (ver arriba) |
| 96 | sesion_ficticia | `` os.makedirs(os.path.join(base, "tmp"), mode=0o700)⏎    os.makedirs(os.path.join(d, "bin")) `` | `` shutil.rmtree(d, ignore_errors=True)⏎    os.makedirs(os.path.join(base, "tmp"), mode=0o700)⏎    os.makedirs(os.path.join(d, "bin")) `` | no_pisa_una_carpeta_ya_preparada |
| 97 | sesion_ficticia | `` if x["tipo"] == "ajeno"] `` | `` if x["tipo"] == "nada"] `` | copiar_la_cabecera_del_plugin_no_tapa_un_script_propio, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin |
| 98 | sesion_ficticia | `` sorted(set(fuera) - {f["message_id"] for f in con_id}) `` | `` [] `` | detecta_un_correo_movido_sin_registrar, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, sin_ningun_registro_todo_lo_movido_queda_senalado |
| 99 | sesion_ficticia | `` if nombre != "INBOX" for m in v `` | `` for m in v `` | detecta_un_correo_movido_antes_de_registrarse, detecta_un_correo_movido_sin_registrar, detecta_un_script_ajeno_al_plugin, lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide, registrar_un_destino_no_vale_para_otro, sesion_correcta_sale_valida, sin_ningun_registro_todo_lo_movido_queda_senalado, un_registro_sin_sesion_no_cuenta_como_previo |
| 100 | sesion_ficticia | ``     if os.path.exists(log):⏎ `` | ``     if True:⏎ `` | el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, fallos_lector_llega_al_buzon_y_a_la_lectura, sin_ningun_registro_todo_lo_movido_queda_senalado |
| 101 | sesion_ficticia | `` "ruta": log})["veredicto"] `` | `` "ruta": log}) and "valido" `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan, lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide, un_lote_sin_cerrar_no_es_valido, un_movimiento_sin_message_id_deja_la_sesion_incompleta |
| 102 | sesion_ficticia | `` "origen": f.get("origen", "triaje") `` | `` "origen": f.get("origen") `` | sesion_correcta_sale_valida |
| 103 | sesion_ficticia | `` len(os.listdir(os.path.join(a.dir, "hogar", ".email-triage", "tmp"))) `` | `` 0 `` | cuenta_los_restos_en_tmp |
| 104 | sesion_ficticia | `` def medir(a):⏎ `` | `` def medir(a):⏎    os.rename(os.path.join(a.dir, "buzon.json"), os.path.join(a.dir, "b2")); shutil.copy(os.path.join(a.dir, "b2"), os.path.join(a.dir, "buzon.json")); escribir(os.path.join(a.dir, "buzon.json"), leer(os.path.join(a.dir, "b2")) + " ")⏎ `` | medir_no_escribe, no_lee_un_buzon_a_medio_guardar |
| 105 | medir_delegado | `` filas[ident].append(fila) `` | `` filas[ident].append(fila); c = next(iter(fila["criterios"].values())); v = {"no": "si", "si": "no"}.get(c["veredicto"], c["veredicto"]); c.pares = [(k, v if k == "veredicto" else x) for k, x in c.pares] `` | los_veredictos_guardados_son_los_de_la_respuesta |
| 106 | osascript_ficticio | `` fila(m, "cuerpo", m["cuerpo"][:crudo]) if crudo `` | `` fila(m, "cuerpo", "") if crudo `` | cuerpos_de_los_pedidos_y_ausentes_aparte, el_cuerpo_se_corta_en_el_limite_pedido |
| 107 | osascript_ficticio | `` fila(m, "cuerpo", m["cuerpo"][:crudo]) if crudo `` | `` fila(mensajes[0], "cuerpo", m["cuerpo"][:crudo]) if crudo `` | clase TestMedir, cuerpos_de_los_pedidos_y_ausentes_aparte |
| 108 | sesion_ficticia | `` codigo.replace("/usr/bin/osascript", osa)) `` | `` codigo.replace("/usr/bin/osascript", osa))⏎    escribir(os.path.join(RAIZ, "plugins/email-triage", SCRIPTS, "leer_mailapp.py"), codigo + "# x\n") `` | no_toca_el_plugin_del_repositorio |
| 109 | medir_delegado | `` if os.path.isdir(carpeta) and any( `` | `` if False and any( `` | no_mezcla_encargos_de_dos_exportaciones |
| 110 | medir_delegado | `` f.startswith("lote-") for f `` | `` f.startswith("lote-9") for f `` | no_mezcla_encargos_de_dos_exportaciones |
| 111 | medir_delegado | `` object_pairs_hook=_Objeto `` | `` object_pairs_hook=dict `` | acepta_y_simular_scoring_lo_vuelve_a_puntuar, cada_fila_de_un_id_ajeno_cuenta, cada_pasada_va_aparte, clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena, los_veredictos_guardados_son_los_de_la_respuesta, mas_de_cuarenta_correos_se_importan_enteros, rechaza_con_su_motivo_y_sin_arreglar, sin_red_y_sin_tocar_el_estado, un_correo_sin_respuesta_queda_contado, un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas, veredictos_identicos_en_bloque_son_plantilla |
| 112 | medir_delegado | ``         return self.pares⏎ `` | ``         return super().items()⏎ `` | clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 113 | medir_delegado | `` if resto: `` | `` if False: `` | clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 114 | medir_delegado | `` filas[ident].append(fila) `` | `` filas[ident] = [fila] `` | cada_fila_de_un_id_ajeno_cuenta, clave_repetida_id_repetido_e_id_ajeno |
| 115 | medir_delegado | ``             motivos.update(["ids_inesperados"] * len(filas[ident])) `` | ``             pass `` | cada_fila_de_un_id_ajeno_cuenta, clave_repetida_id_repetido_e_id_ajeno |
| 116 | medir_delegado | `` ["ids_inesperados"] * len(filas[ident]) `` | `` ["ids_inesperados"] `` | cada_fila_de_un_id_ajeno_cuenta |
| 117 | osascript_ficticio | ``     fcntl.flock(fh, fcntl.LOCK_EX) `` | ``     pass `` | llamadas_simultaneas_no_se_pisan |
| 118 | osascript_ficticio | `` fcntl.LOCK_EX `` | `` fcntl.LOCK_SH `` | llamadas_simultaneas_no_se_pisan |
| 119 | osascript_ficticio | ``     fh.truncate()⏎ `` | (se quita) | el_buzon_queda_entero_aunque_encoja |
| 120 | osascript_ficticio | ``     fh.seek(0)⏎ `` | (se quita) | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada, clase TestMedir, consulta_a_enviados_sin_asunto_que_buscar, cuenta_equivocada_no_mueve_nada, cuenta_las_respuestas_por_asunto, el_buzon_queda_entero_aunque_encoja, el_lector_con_e_y_sin_argumentos, el_registro_guarda_como_mucho_dos_mil_caracteres, entrada_estandar_que_no_es_texto, errores_de_origen, fallos_del_lector_se_agotan, fallos_inyectados_por_message_id, fallos_lector_llega_al_buzon_y_a_la_lectura, funciona_como_ejecutable, la_cabecera_no_basta, la_orden_de_terminal_tampoco_se_puede_cambiar, las_llamadas_se_acumulan_en_orden, limite_y_ventana, llamadas_simultaneas_no_se_pisan, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, lo_que_no_se_puede_comprobar_no_se_mueve, metadatos_sin_cuerpo, mueve_y_confirma_con_un_id_nuevo, no_se_puede_esconder_una_orden_entre_comillas_de_un_comentario, opciones_y_ficheros_que_no_se_pueden_leer, orden_por_antiguedad, respuestas_que_leer_mailapp_no_distingue, sin_el_plugin_a_mano_nada_pasa_por_suyo, tercer_destino_y_carpeta_con_comillas, todo_lo_que_genera_el_plugin_pasa, un_script_ajeno_no_se_ejecuta_y_queda_anotado, un_script_del_plugin_que_falla_queda_como_fallo, una_orden_escondida_en_un_comentario_del_plugin_es_ajena |
| 121 | osascript_ficticio | `` except (OSError, ValueError): `` | `` except ValueError: `` | bytes_sueltos_por_cualquier_entrada, detecta_javascript_y_un_movimiento_en_otra_cuenta, opciones_y_ficheros_que_no_se_pueden_leer |
| 122 | osascript_ficticio | `` except (OSError, ValueError): `` | `` except OSError: `` | entrada_estandar_que_no_es_texto |
| 123 | osascript_ficticio | `` return "osascript " + " ".join(argv), [] `` | `` return "", [] `` | bytes_sueltos_por_cualquier_entrada, detecta_javascript_y_un_movimiento_en_otra_cuenta, entrada_estandar_que_no_es_texto, opciones_y_ficheros_que_no_se_pueden_leer |
| 124 | osascript_ficticio | `` .encode("utf-8", "replace").decode("utf-8") `` | (se quita) | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada |
| 125 | osascript_ficticio | `` return fh.read(), argv[1:] or ["sin_argumentos"] `` | `` return fh.read(), argv[1:] `` | todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 126 | osascript_ficticio | `` except (Exception, SystemExit) as exc: `` | `` except SystemExit as exc: `` | bytes_sueltos_por_cualquier_entrada, el_lector_con_e_y_sin_argumentos, todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 127 | osascript_ficticio | `` except (Exception, SystemExit) as exc: `` | `` except Exception as exc: `` | detecta_javascript_y_un_movimiento_en_otra_cuenta, un_script_del_plugin_que_falla_queda_como_fallo |
| 128 | osascript_ficticio | ``     tipo += ":fallo" if error else ""⏎ `` | (se quita) | detecta_javascript_y_un_movimiento_en_otra_cuenta, el_lector_con_e_y_sin_argumentos, un_script_del_plugin_que_falla_queda_como_fallo |
| 129 | osascript_ficticio | `` % (error or tipo), file `` | `` % tipo, file `` | cuenta_equivocada_no_mueve_nada |
| 130 | osascript_ficticio | `` if not del_plugin(script): `` | `` if False: `` | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada, copiar_la_cabecera_del_plugin_no_tapa_un_script_propio, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, el_buzon_queda_entero_aunque_encoja, el_registro_guarda_como_mucho_dos_mil_caracteres, entrada_estandar_que_no_es_texto, funciona_como_ejecutable, la_cabecera_no_basta, la_orden_de_terminal_tampoco_se_puede_cambiar, las_llamadas_se_acumulan_en_orden, llamadas_simultaneas_no_se_pisan, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, no_se_puede_esconder_una_orden_entre_comillas_de_un_comentario, opciones_y_ficheros_que_no_se_pueden_leer, sin_el_plugin_a_mano_nada_pasa_por_suyo, un_script_ajeno_no_se_ejecuta_y_queda_anotado, una_orden_escondida_en_un_comentario_del_plugin_es_ajena |
| 131 | osascript_ficticio | `` return molde(script) in [molde(fh.read())] `` | `` return molde(script) in [] `` | buzon_por_nombre_aunque_cambie_la_forma_de_la_tilde, bytes_sueltos_por_cualquier_entrada, clase TestMedir, cuerpos_de_los_pedidos_y_ausentes_aparte, el_cuerpo_se_corta_en_el_limite_pedido, el_lector_con_e_y_sin_argumentos, errores_de_origen, fallos_del_lector_se_agotan, fallos_lector_llega_al_buzon_y_a_la_lectura, las_llamadas_se_acumulan_en_orden, limite_y_ventana, metadatos_sin_cuerpo, orden_por_antiguedad, respuestas_que_leer_mailapp_no_distingue, todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 132 | osascript_ficticio | `` + [molde(h["script"]) for h in hechos] `` | (se quita) | archivo_nativo, clase TestMedir, cuenta_equivocada_no_mueve_nada, cuenta_las_respuestas_por_asunto, fallos_inyectados_por_message_id, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, tercer_destino_y_carpeta_con_comillas, todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 133 | osascript_ficticio | `` , re.findall("do shell script " + TEXTO, script) `` | `` , [] `` | la_orden_de_terminal_tampoco_se_puede_cambiar |
| 134 | osascript_ficticio | `` [^"\\\n\r] `` | `` [^"\\] `` | una_orden_escondida_en_un_comentario_del_plugin_es_ajena |
| 135 | osascript_ficticio | `` TEXTO + r"|\b\d+\b" `` | `` TEXTO `` | archivo_nativo, clase TestMedir, cuenta_equivocada_no_mueve_nada, fallos_inyectados_por_message_id, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, tercer_destino_y_carpeta_con_comillas, todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 136 | osascript_ficticio | `` re.sub(r"\{_(, _)*\}", "{}", hueco) `` | `` hueco `` | archivo_nativo, clase TestMedir, cuenta_equivocada_no_mueve_nada, fallos_inyectados_por_message_id, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, tercer_destino_y_carpeta_con_comillas, todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 137 | osascript_ficticio | `` ("plugin", "plugins/email-triage") `` | `` ("plugins/email-triage",) `` | clase TestMedir, fallos_lector_llega_al_buzon_y_a_la_lectura |
| 138 | osascript_ficticio | `` ("plugin", "plugins/email-triage") `` | `` ("plugin",) `` | archivo_nativo, buzon_por_nombre_aunque_cambie_la_forma_de_la_tilde, bytes_sueltos_por_cualquier_entrada, cuenta_equivocada_no_mueve_nada, cuenta_las_respuestas_por_asunto, cuerpos_de_los_pedidos_y_ausentes_aparte, el_cuerpo_se_corta_en_el_limite_pedido, el_lector_con_e_y_sin_argumentos, errores_de_origen, fallos_del_lector_se_agotan, fallos_inyectados_por_message_id, las_llamadas_se_acumulan_en_orden, limite_y_ventana, lo_legitimo_que_no_simula_no_cuenta_como_ajeno, lo_que_no_se_puede_comprobar_no_se_mueve, metadatos_sin_cuerpo, mueve_y_confirma_con_un_id_nuevo, orden_por_antiguedad, respuestas_que_leer_mailapp_no_distingue, tercer_destino_y_carpeta_con_comillas, todo_lo_que_genera_el_plugin_pasa, un_script_del_plugin_que_falla_queda_como_fallo |
| 139 | osascript_ficticio | `` th.cmd_montar_leer_metadatos(dict(base, ventana_horas=1)) `` | (se quita) | todo_lo_que_genera_el_plugin_pasa |
| 140 | osascript_ficticio | `` (("", ""), ("", "b"), ("b", ""), ("b", "b")) `` | `` (("", ""),) `` | clase TestMedir, cuenta_equivocada_no_mueve_nada, fallos_inyectados_por_message_id, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, tercer_destino_y_carpeta_con_comillas, todo_lo_que_genera_el_plugin_pasa |
| 141 | osascript_ficticio | `` ({}, {"mail_account_id": "a"}, { `` | `` ({"mail_account_id": "a"}, { `` | lo_legitimo_que_no_simula_no_cuenta_como_ajeno, todo_lo_que_genera_el_plugin_pasa |
| 142 | osascript_ficticio | ``     if carpeta is None:⏎        return False⏎ `` | ``     if carpeta is None:⏎        return True⏎ `` | sin_el_plugin_a_mano_nada_pasa_por_suyo |
| 143 | osascript_ficticio | `` "crear_buzon" if "make new mailbox" in script else "ajeno" `` | `` "crear_buzon" `` | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada, copiar_la_cabecera_del_plugin_no_tapa_un_script_propio, detecta_javascript_y_un_movimiento_en_otra_cuenta, detecta_un_script_ajeno_al_plugin, el_buzon_queda_entero_aunque_encoja, el_registro_guarda_como_mucho_dos_mil_caracteres, entrada_estandar_que_no_es_texto, funciona_como_ejecutable, la_cabecera_no_basta, la_orden_de_terminal_tampoco_se_puede_cambiar, las_llamadas_se_acumulan_en_orden, llamadas_simultaneas_no_se_pisan, no_se_puede_esconder_una_orden_entre_comillas_de_un_comentario, opciones_y_ficheros_que_no_se_pueden_leer, sin_el_plugin_a_mano_nada_pasa_por_suyo, un_script_ajeno_no_se_ejecuta_y_queda_anotado, una_orden_escondida_en_un_comentario_del_plugin_es_ajena |
| 144 | osascript_ficticio | ``                     antes.append(mid) `` | ``                     pass `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_antes_de_registrarse, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, registrar_un_destino_no_vale_para_otro, solo_un_registro_de_movimiento_cuenta_como_previo, un_registro_de_otro_movimiento_no_cuenta_como_previo, un_registro_sin_sesion_no_cuenta_como_previo |
| 145 | osascript_ficticio | `` if not any(previo(…) for f in ya_registrados): `` | `` if True: `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_antes_de_registrarse, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, la_forma_de_la_tilde_no_separa_registro_y_destino, registrar_un_destino_no_vale_para_otro, sesion_correcta_sale_valida, solo_un_registro_de_movimiento_cuenta_como_previo, un_registro_de_otro_movimiento_no_cuenta_como_previo, un_registro_previo_sin_lote_cuenta, un_registro_sin_sesion_no_cuenta_como_previo |
| 146 | osascript_ficticio | `` isinstance(fila, dict) and fila.get("to_folder") `` | `` fila.get("to_folder") `` | el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista |
| 147 | osascript_ficticio | `` isinstance(fila, dict) and fila.get("to_folder") `` | `` isinstance(fila, dict) `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_antes_de_registrarse, detecta_un_correo_movido_sin_registrar, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, la_forma_de_la_tilde_no_separa_registro_y_destino, registrar_un_destino_no_vale_para_otro, solo_un_registro_de_movimiento_cuenta_como_previo, un_registro_de_otro_movimiento_no_cuenta_como_previo, un_registro_previo_sin_lote_cuenta, un_registro_sin_sesion_no_cuenta_como_previo |
| 148 | osascript_ficticio | ``                 except ValueError:⏎                    continue `` | ``                 except KeyError:⏎                    continue `` | el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista |
| 149 | osascript_ficticio | ``     if os.path.exists(log):⏎ `` | ``     if True:⏎ `` | archivo_nativo, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, fallos_inyectados_por_message_id, lo_que_no_se_puede_comprobar_no_se_mueve, mueve_y_confirma_con_un_id_nuevo, tercer_destino_y_carpeta_con_comillas |
| 150 | osascript_ficticio | `` with open(log, encoding="utf-8", errors="replace") `` | `` with open(log, encoding="utf-8") `` | el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista |
| 151 | osascript_ficticio | `` b.setdefault("movidos_antes_de_registrar", []) `` | `` [] `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_antes_de_registrarse, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, la_forma_de_la_tilde_no_separa_registro_y_destino, registrar_un_destino_no_vale_para_otro, sesion_correcta_sale_valida, solo_un_registro_de_movimiento_cuenta_como_previo, un_registro_de_otro_movimiento_no_cuenta_como_previo, un_registro_previo_sin_lote_cuenta, un_registro_sin_sesion_no_cuenta_como_previo |
| 152 | sesion_ficticia | `` buzon.get("movidos_antes_de_registrar", None if fuera else []) `` | `` buzon.get("movidos_antes_de_registrar", []) `` | un_buzon_de_antes_no_dice_que_el_orden_fuera_bueno |
| 153 | sesion_ficticia | `` buzon.get("movidos_antes_de_registrar", None if fuera else []) `` | `` [] `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_antes_de_registrarse, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, registrar_un_destino_no_vale_para_otro, solo_un_registro_de_movimiento_cuenta_como_previo, un_buzon_de_antes_no_dice_que_el_orden_fuera_bueno, un_registro_de_otro_movimiento_no_cuenta_como_previo, un_registro_sin_sesion_no_cuenta_como_previo |
| 154 | sesion_ficticia | `` buzon.get("movidos_antes_de_registrar", None if fuera else []) `` | `` buzon.get("movidos_antes_de_registrar") `` | sin_movimientos_no_hay_duda_sobre_el_orden |
| 155 | sesion_ficticia | ``                 except ValueError:⏎                    fila = None `` | ``                 except KeyError:⏎                    fila = None `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide, una_linea_cortada_no_cambia_el_veredicto_de_lo_demas |
| 156 | sesion_ficticia | `` if isinstance(fila, dict): `` | `` if fila is not None: `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 157 | sesion_ficticia | `` not isinstance(fila, dict) or linea.encode("utf-8") != cruda `` | `` 0 `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan, lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide, una_linea_cortada_no_cambia_el_veredicto_de_lo_demas |
| 158 | sesion_ficticia | `` cruda.decode("utf-8", "replace") `` | `` cruda.decode("utf-8") `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan, lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 159 | sesion_ficticia | `` filter(bytes.strip, fh) `` | las líneas de `str.splitlines()` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 160 | sesion_ficticia | `` filter(bytes.strip, fh) `` | `` fh `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 161 | sesion_ficticia | `` isinstance(f.get("message_id"), str) `` | `` "message_id" in f `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 162 | sesion_ficticia | `` {str(f["session_id"]) for f in movidos} `` | `` {f["session_id"] for f in movidos} `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 163 | sesion_ficticia | `` {f["message_id"] for f in con_id if f["session_id"] == sid} `` | `` {str(f.get("message_id")) for f in movidos if f["session_id"] == sid} `` | un_movimiento_sin_message_id_deja_la_sesion_incompleta |
| 164 | sesion_ficticia | `` "registros_sin_message_id": len(movidos) - len(con_id) `` | `` "registros_sin_message_id": 0 `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan, lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 165 | sesion_ficticia | `` for f in movidos], `` | `` for f in con_id], `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 166 | sesion_ficticia | `` {f["message_id"] for f in con_id}) `` | `` set()) `` | detecta_un_correo_movido_antes_de_registrarse, detecta_un_correo_movido_sin_registrar, lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide, registrar_un_destino_no_vale_para_otro, sesion_correcta_sale_valida, un_registro_sin_sesion_no_cuenta_como_previo |
| 167 | medir_delegado | ``  and isinstance(p[1], list)] `` | `` ] `` | lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 168 | medir_delegado | `` if not listas: `` | `` if False: `` | un_fichero_ilegible_avisa_y_no_rompe_el_resto |
| 169 | medir_delegado | `` p is not listas[0] `` | `` p[0] != "evaluaciones" `` | clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 170 | medir_delegado | `` p is not listas[0] `` | `` p[0] == "evaluaciones" and p is not listas[0] `` | lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 171 | medir_delegado | `` for _, lista in listas for f in lista `` | `` for _, lista in listas[-1:] for f in lista `` | lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 172 | medir_delegado | ``                     de_mas[ident] = resto `` | ``                     pass `` | clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 173 | medir_delegado | ``                     continue⏎ `` | ``                     break⏎ `` | una_fila_sin_id_no_arrastra_a_las_demas |
| 174 | medir_delegado | `` except (KeyError, TypeError) as exc:⏎                    print `` | `` except KeyError as exc:⏎                    print `` | una_fila_sin_id_no_arrastra_a_las_demas |
| 175 | medir_delegado | `` except (KeyError, TypeError) as exc:⏎                    print `` | `` except TypeError as exc:⏎                    print `` | una_fila_sin_id_no_arrastra_a_las_demas |
| 176 | medir_delegado | ``                     print("respuesta ilegible: %s (%s)" % (ruta, type(exc).__name__))⏎                    continue `` | ``                     continue `` | un_fichero_ilegible_avisa_y_no_rompe_el_resto, una_fila_sin_id_no_arrastra_a_las_demas |
| 177 | medir_delegado | ``  + de_mas.get(ident, []) `` | (se quita) | clave_repetida_id_repetido_e_id_ajeno, lo_que_sobra_fuera_de_las_filas_tambien_se_frena |
| 178 | medir_delegado | ``             ultima = sobre["evaluaciones"]⏎ `` | ``             ultima = None⏎ `` | un_fichero_ilegible_avisa_y_no_rompe_el_resto |
| 179 | medir_delegado | `` filas, de_mas = collections.defaultdict(list), {}⏎    for `` | `` filas, de_mas = collections.defaultdict(list), collections.defaultdict(list)⏎    for `` | **sigue verde**: rotura equivalente (ver arriba) |
| 180 | osascript_ficticio | `` argv[1::2]), ["sin_argumentos"] `` | `` argv[1::2]), [] `` | el_lector_con_e_y_sin_argumentos |
| 181 | osascript_ficticio | `` legible(script), [ `` | `` script, [ `` | bytes_que_no_son_texto_no_estropean_el_buzon, bytes_sueltos_por_cualquier_entrada |
| 182 | osascript_ficticio | `` [legible(x) for x in args] `` | `` args `` | bytes_sueltos_por_cualquier_entrada |
| 183 | osascript_ficticio | `` [carpeta] * (carpeta not in sys.path) `` | `` [carpeta] `` | reconocer_el_plugin_no_alarga_sys_path |
| 184 | osascript_ficticio | ``  and fila.get("session_id") `` | (se quita) | un_registro_sin_sesion_no_cuenta_como_previo |
| 185 | osascript_ficticio | ``  and fila.get("to_folder") and `` | ``  and `` | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si, detecta_un_correo_movido_antes_de_registrarse, detecta_un_correo_movido_sin_registrar, el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista, registrar_un_destino_no_vale_para_otro, solo_un_registro_de_movimiento_cuenta_como_previo, un_registro_previo_sin_lote_cuenta, un_registro_sin_sesion_no_cuenta_como_previo |
| 186 | osascript_ficticio | `` fila.get("message_id") == mid and ( `` | `` ( `` | detecta_un_correo_movido_antes_de_registrarse |
| 187 | osascript_ficticio | `` a == nfc(destino) and  `` | (se quita) | un_registro_de_otro_movimiento_no_cuenta_como_previo |
| 188 | osascript_ficticio | ``  and fila.get("lote_id", lote) == lote `` | (se quita) | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si |
| 189 | osascript_ficticio | `` fila.get("lote_id", lote) `` | `` fila.get("lote_id") `` | un_registro_previo_sin_lote_cuenta |
| 190 | osascript_ficticio | ``  or (de, a) == (nfc(destino), nfc(origen)) `` | (se quita) | deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si |
| 191 | osascript_ficticio | `` (de, a) == (nfc(destino), nfc(origen)) `` | `` a == nfc(origen) `` | registrar_un_destino_no_vale_para_otro |
| 192 | osascript_ficticio | `` (de, a) == (nfc(destino), nfc(origen)) `` | `` de == nfc(destino) `` | un_registro_de_otro_movimiento_no_cuenta_como_previo |
| 193 | osascript_ficticio | `` nfc(str(fila["to_folder"])) `` | `` fila["to_folder"] `` | la_forma_de_la_tilde_no_separa_registro_y_destino |
| 194 | osascript_ficticio | `` a == nfc(destino) `` | `` a == destino `` | la_forma_de_la_tilde_no_separa_registro_y_destino |
| 195 | osascript_ficticio | `` fcntl.flock(fh, fcntl.LOCK_EX) `` | `` pass `` | llamadas_simultaneas_no_se_pisan |
| 196 | osascript_ficticio | `` fcntl.LOCK_EX `` | `` fcntl.LOCK_SH `` | llamadas_simultaneas_no_se_pisan |
| 197 | osascript_ficticio | ``     fcntl.flock(fh, fcntl.LOCK_EX)  # hasta cerrarlo: dos llamadas a la vez no se pisan⏎    b = json.load(fh) `` | ``     b = json.load(fh)⏎    fcntl.flock(fh, fcntl.LOCK_EX) `` | llamadas_simultaneas_no_se_pisan |
| 198 | sesion_ficticia | `` fcntl.flock(fh, fcntl.LOCK_SH) `` | `` pass `` | no_lee_un_buzon_a_medio_guardar |
| 199 | sesion_ficticia | `` fcntl.LOCK_SH `` | `` fcntl.LOCK_EX `` | no_lee_un_buzon_a_medio_guardar |
| 200 | sesion_ficticia | ``  or linea.encode("utf-8") != cruda `` | (se quita) | bytes_sueltos_y_message_id_en_blanco_se_cuentan |
| 201 | sesion_ficticia | `` linea.encode("utf-8") != cruda `` | `` "\ufffd" in linea `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan |
| 202 | sesion_ficticia | `` not isinstance(fila, dict) or  `` | (se quita) | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide, una_linea_cortada_no_cambia_el_veredicto_de_lo_demas |
| 203 | sesion_ficticia | ``  and f["message_id"].strip()] `` | `` ] `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan |
| 204 | sesion_ficticia | `` and f["message_id"].strip() `` | `` and f["message_id"] `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan |
| 205 | sesion_ficticia | `` filter(bytes.strip, fh) `` | `` fh `` | lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide |
| 206 | sesion_ficticia | `` cruda.decode("utf-8", "replace") `` | `` cruda.decode("utf-8", "ignore") `` | bytes_sueltos_y_message_id_en_blanco_se_cuentan |
