# Arneses: los tres hallazgos del revisor automático

Los tres se reproducen y quedan corregidos. Rama `perplexity/arneses-codex`, seis commits sobre `843a57e`, sin push. Cambian tres ficheros de `scripts/` y sus tres de `tests/`; no cambia `plugins/`, ni la versión, ni ningún test existente, ni los campos de `medir`.

Orden que reproduce los tres: `bash ../informes/arneses-codex-repro.sh`, desde una copia del repositorio. En `843a57e` salen los fallos; en `54175e6`, no.

## 1. `--ids 5-1` exportaba el banco entero
- **Antes:** `medir_delegado.py exportar DIR --ids 5-1` da «120 correos en 12 encargos» y guarda `ids: []`. Con `--ids ,` ocurre lo mismo.
- **`sesion_ficticia.py` tenía el mismo origen con otro efecto:** `preparar DIR --ids 5-1` creaba una sesión con 0 correos y decía «config válido: True».
- **Rojo** `94c71b8` (7 casos). **Verde** `062f735`: los dos dan error antes de crear la carpeta. También se rechaza `--ids ""`, por ejemplo por una variable vacía. Sin `--ids` se exporta el banco entero, como antes.
- **Mediciones guardadas:** los dos `banco.json` que he encontrado son del piloto y llevan los ids del 1 al 10: no les afecta. En otros, `ids: []` no permite saber si se pidió el banco entero o un rango al revés; se siguen importando.

## 2. El nombre de la cuenta valía como id
- **Antes:** con `mail_account_id: "iCloud"`, el simulador mueve el correo y el recibo sale «confirmado» con el id real.
- **Rojo** `1d6ab93` (1 caso). **Verde** `f7d7d21`: se compara solo el campo que pide el script; responde «Cuenta no disponible o ambigua» y no mueve nada.
- **Mediciones guardadas:** la única sesión que he encontrado (`sesiones/prueba0`) solo tiene una lectura: no le afecta. En otras, un `mover` pudo confirmarse con la cuenta mal puesta, y el registro no guarda el script para comprobarlo.

## 3. Un script con las constantes cambiadas pasaba por ser del plugin
- **Antes:** con `"Finder"` en lugar de `"Mail"`, o el bucle de 1 a 0, el movimiento sale «confirmado» y no cuenta como ajeno.
- **Rojo** `dd39e00` (50 casos). **Verde** `54175e6`: solo pueden variar los datos que rellena el generador (cuenta, carpetas, Message-ID, ids, límites pedidos, prefijo, lote); el resto debe ser idéntico. El lector se compara entero, porque no lleva datos.
- **Lo legítimo se sigue reconociendo:** un test nuevo pasa las 12 variantes de `montar-mover` y los otros tres generadores con comillas, barras, tildes, saltos y listas de 0 a 7 correos. Ya pasaba antes del arreglo: es una protección, no un rojo.
- **Límite:** no se comprueba que los datos concuerden entre sí (por ejemplo, la carpeta del recibo y la del movimiento).
- **Mediciones guardadas:** como en el 2. En sesiones antiguas, «cero ajenos» no descarta un script retocado. Cada sesión lleva su copia del simulador: hay que prepararla de nuevo para tener los arreglos 2 y 3.

## Una premisa del encargo que no se cumple
De los cuatro scripts de `mail-consolidado.applescript`, solo el 3 daba `del_plugin=True` en main, y lo sigue dando (con test). El 1, el 2 y el 4 daban False antes y ahora. No lo he cambiado: reconocerlos alteraría lo que se cuenta como ajeno y no es ninguno de los tres hallazgos. **Decisión pendiente:** si deben contar como del plugin, sería otro cambio.

## Comprobaciones
`-m unittest discover -s tests -t .`: 1.770 tests con Python 3.13 y con 3.9, sin fallos y 3 omitidos en cada uno. `scripts/i18n_validar.py`: «OK: catálogos válidos». `git diff --check`: limpio. **Sin probar:** macOS y Mail.app real.
