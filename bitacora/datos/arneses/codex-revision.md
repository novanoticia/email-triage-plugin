# Revisión arn2 — tres arreglos de Codex en arneses (`843a57e..54175e6`)

## 1. Veredicto
Se puede publicar: corrige los tres hallazgos sin regresiones ni cambios en `plugins/`, tests previos ni campos de `medir`. Los puntos de abajo son huecos menores o preexistentes para un PR aparte, no bloqueantes.

## 2. Hallazgos confirmados (del más grave al menos)
1. **Preexistente — `sesion_ficticia.py preparar --ids 0` cuela `CORREOS[-1]` como `f-0` (`rc=0`).**
   Orden: `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 /home/user/workspace/campana/venv/bin/python scripts/sesion_ficticia.py preparar /tmp/r0 --ids 0` (y `--ids 0-2`).
   Salida: `1 correos en /tmp/r0 | config válido: True`, `mid: f-0@example.invalid`, `id: 1000`, asunto idéntico al correo 120. En `843a57e` ya ocurría; `medir_delegado.py` sí lo rechaza (`ErrorClasificador: id_no_ordinal`).
   Arreglo mínimo: en `rangos()`, exigir `desde >= 1` y `hasta >= 1` (y solo dígitos).
2. **Preexistente — `--ids 1-` se interpreta silenciosamente como `[1]` en ambos scripts.**
   Orden: `... scripts/medir_delegado.py exportar /tmp/r1 --ids 1-` y `... scripts/sesion_ficticia.py preparar /tmp/s1 --ids 1-`.
   Salida: `rc=0`, `1 correos en 1 encargos` / `1 correos en /tmp/s1 | config válido: True`. También pasaba en `843a57e`.
   Arreglo mínimo: con guion presente (`sep == "-"`), exigir `hasta` no vacío.
3. **Preexistente — duplicados y fuera de rango sin validar antes de crear carpetas.**
   Orden: `... scripts/sesion_ficticia.py preparar /tmp/rd --ids 1-3,3`, `... scripts/medir_delegado.py exportar /tmp/rm --ids 1-40,1` y `... scripts/sesion_ficticia.py preparar /tmp/r9 --ids 999`.
   Salida: `sf 1-3,3` da `rc=0` con 4 correos (`f-3` repetido); `md 1-40,1` da `rc=0` con 41 correos (`id 1` repetido porque `POR_INVOCACION=40`); `sf 999` da `IndexError` pero deja `bin`, `hogar` y `plugin` creados. Igual en `843a57e`.
   Arreglo mínimo: en `rangos()` o al inicio de `preparar`/`exportar`, rechazar duplicados e ids `> len(CORREOS)`.
4. **Límite ya documentado — `del_plugin` no cruza concordancia entre datos del script.**
   Orden: en `montar_mover(mail_account_id="CUENTA-FICTICIA-1", ...)` cambiar `mail_account_id` solo en el `return` del recibo a `"OTRA-CUENTA"`, o cambiar `set instanciastoReview to {1001}` a `{}`.
   Salida: ambos dan `rc=0`, `tipos=['mover']`; el primero mueve el correo y devuelve `"mail_account_id": "CUENTA-FICTICIA-1"`, el segundo devuelve `"resultados": []` sin mover nada.
   Arreglo mínimo: en `mover()`, comparar también el `mail_account_id` del recibo y las longitudes de `to*`/`instancias*`/`recibos*`.
5. **Menor — `LITERAL`/`EN_JSON` admiten controles Unicode (`U+2028`, `U+2029`, `U+0085`, `NUL`) y escapes `\\[a-z]` no JSON (`\x`, `\a`).**
   Orden: en un script de `montar_mover` con instancias, insertar `\u2028` o `\\x41` en un dato de `recibostoReview` y llamar a `of.del_plugin(s)`.
   Salida: `True` en ambos (no permite cerrar comillas ni inyectar código: `cierre json estado`, `cierre as con shell`, `salto real` y `CR real` dan `False`).
   Arreglo mínimo: excluir `\u2028\u2029\x85\x00` en `LITERAL`/`EN_JSON` y acotar `[a-z]` a `[bfnrtu]` (y validar `mail_id < 2**31` si interesa).

## 3. Sospechas sin demostrar
- `osascript_ficticio.py`: `enviados` devuelve `rc=0` y `out='0'` incluso con una cuenta inexistente o con el `id` en vez del `name`; no se comprobó si alguna prueba de campaña espera que falle (ya era así antes del PR).
- macOS y Mail.app real sin probar en este sandbox Linux.

## 4. Falsas alarmas descartadas
- **Selecciones válidas:** `rangos()` coincide con `843a57e` en `1`, `5,49,81-84`, `1-120`, `1,2,3`, `10-15,20`. `5-1`, `1-3,9-7`, `3,5-1`, `,`, `,,`, `""`, `1--3` se rechazan antes de crear nada.
- **Cuenta en `mover()`:** `name` donde pide `id`, minúsculas, espacios inicial/final, `NFD` vs `NFC`, otra cuenta, cuenta inexistente y `whose id`->`whose name` o `considering case`->`ignoring case` se rechazan todos sin mover nada (`mover:fallo` o `ajeno`).
- **25 positivos aparentes en 735 mutaciones de `del_plugin`:** fechas en `enviados` (`1/1/2026`), `limite`/`instancias` cambiados (datos variables), `bad_esc` aplicado fuera del recibo (`LITERAL`) y comentario/cálculo de `ventana_horas` (límite de concordancia ya listado). Ninguna constante, orden, `delete`, `do shell script` ni comentario añadido coló como `del_plugin=True`.
- **1.826 scripts legítimos:** 0 falsos negativos en las 12 variantes de `montar-mover`, los otros 3 generadores y el SCRIPT 3 de la plantilla (comillas, barras, `\n`, `\r`, `\u2028`, tildes NFC/NFD, emojis, listas de 0 a 15 elementos, `float`, `2**31-1`).
- **Rendimiento (100k–270k caracteres en 12 entradas hostiles):** entre `0,013s` y `0,107s` (< 1 s).
- **Tests y contrato:** `git diff 843a57e..54175e6 -- tests/` no borra ni altera ninguna línea existente; nada fuera de los 3 scripts y sus 3 tests cambia.

## 5. Cifras del informe original contrastadas
- **Repro (`arneses-codex-repro.sh`) en `54175e6`:** sale tal cual (5-1 y `,` rechazados; `iCloud` como id -> `mover:fallo`; `Finder` y `1 to 0` -> `ajeno`; plantilla SCRIPT 1/2/4 `False`, SCRIPT 3 extraído `True`).
- **Tests nuevos contra `843a57e`:** salen los **58** fallos (7 en `--ids`, 1 en cuenta, 50 en constantes), y los 2 de regresión legítima pasan.
- **Suite Python 3.9:** `Ran 1770 tests in 185.147s — OK (skipped=3)`. Coincide (Python 3.13 no se repitió por el límite de una sola pasada).
- **`scripts/i18n_validar.py`:** `OK: catálogos válidos`. Coincide.
- **`git diff --check 843a57e..54175e6`:** limpio (salida vacía, `rc=0`). Coincide.
