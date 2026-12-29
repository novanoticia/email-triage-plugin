# Revisión de PR 8 — correcciones (v3.28.24, `843a57e..636e794`)

1. Veredicto: se puede publicar con arreglos (el filtro de privacidad supera 1 s con 100.000 caracteres hostiles y eleva falsos positivos hasta el 22,7 % en referencias con año).

## 2. Hallazgos confirmados

- **H1 (grave — tiempo > 1 s en C1/C7, `contiene_dato_privado`).** Con 100.000 caracteres, `'２\u3164' + '2.2.' * 24999` tarda **5,635 s** (mín. de 3, `process_time`); `'2.2.\u3164'` **1,599 s**; `'4.4\u28004.'` **1,334 s**; `'2.2.'` **0,935 s** (antes `0,068 s`; 1× `_hay_tarjeta`: `0,939 s` frente a `0,040 s`, mientras `'2-2-'` es `0,022 s`). Causa: con `.` como separador, `_hay_tarjeta` recorre cada ventana de dígitos ejecutando `all`, `set`, `"-".join` y `_GRUPOS_TARJETA.fullmatch` en cada acierto Luhn, y `_lecturas_privacidad` × (`plano`, `NFKC`) llega a lanzar 6 pasadas completas.
  - Orden (desde `rev-corr`): `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python -c "import sys,time; sys.path.insert(0,'plugins/email-triage/skills/email-triage/scripts'); import triage_helpers as th; s=('２\u3164'+'2.2.'*24999)[:100000]; t=time.process_time(); th.contiene_dato_privado((s,),('lucia',),True); print(round(time.process_time()-t,3))"`
  - Salida: `5.635` (debería ser < 1,0 s). Arreglo mínimo: validar uniformidad de separador y longitudes de grupo de forma incremental sin construir `set`/`"-".join`/regex en cada ventana, y no repetir pasadas de `_hay_tarjeta` cuando no cambia ningún carácter bancario.

- **H2 (medio — falsos positivos en C1 con `datos_bancarios: true`).** El informe cita ~5 % en `4.6.4` (primer dígito `0–9`). Con prefijo de año (`2020–2029`) o dígito inicial `2–6`, sobre 10.000 muestras cada una: `4.4.4.4.2`/`.3` suben de **0 a 2.216 / 2.274 (22,2–22,7 %)** (coinciden `4-4-4-4` y `4-4-4-4-[23]`); `4.6.4`, `4.6.5`, `4.4.4.4` (puntos o raya), `4.4.5`, `4.4.4.2`, `4·6·4`, `4 - 6 - 4` y `tel int 4.4.4.4` de **0 a 970–1.034 (~10 %)**; `dos tel ES 4.4` con puntos **0 → 511 (5,1 %)**; `pedido 6.13` con puntos **515 → 967 (+452)**. Solo desvía al modelo principal si `datos_bancarios: true`.
  - Orden: `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python /tmp/rev_corr_adv.py priv` (muestra la tabla completa frente a `843a57e`).
  - Salida: `ref 4.4.4.4.2 antes=0 ahora=2216`, `ref 4.4.4.4.3 antes=0 ahora=2274`, `ref 4.6.4 (puntos) antes=0 ahora=980`. Arreglo mínimo: documentar la tasa real en el changelog/límite (o que el mantenedor decida si exige contexto adicional).

- **H3 (bajo — `&amp;gt;` literal en HTML, `031901f`).** Con `&gt;` simple se conserva la respuesta en los 5 idiomas, Outlook y `Mensaje original`. Con doble escape `&amp;gt;` (el literal mencionado en el encargo de revisión), se pierde la respuesta en los 5 idiomas (con y sin hora) y en 4/4 reenvíos explícitos (`old=False, new=False`), porque `_visible` desescapa una sola vez y `&amp;gt;` se renderiza como texto literal `&gt;`.
  - Orden: `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python /tmp/rev_corr_adv.py san`
  - Salida: `es con_hora: old_R=False new_R=False` (igual en `en/fr/de/it`, Outlook y `Mensaje original`); `reenvios perdidos: 4` (todos `&amp;gt;`). Arreglo mínimo: aclarar en notas que solo aplica a `&gt;`, no a doble escape `&amp;gt;`.

- **H4 (bajo — C2, `base_estado()` como enlace simbólico roto).** Si el directorio padre `base_estado()` es un enlace roto (volumen no montado), `os.lstat(ruta)` lanza `FileNotFoundError` y `privacidad_de_base` devuelve `cfg` sin detener el envío. (Fichero `config.yaml` roto, directorio, FIFO, `000` padre, UTF-8 inválido, lista YAML o `base_estado()` fichero regular sí detienen.)
  - Orden: `EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python /tmp/rev_corr_adv.py priv`
  - Salida: `base_estado es symlink roto (config.yaml bajo el): NO DETIENE (devuelve cfg)`. Arreglo mínimo: distinguir `os.path.islink(base)` de una carpeta nueva inexistente si se quiere cubrir este caso.

## 3. Sospechas sin demostrar y código sobrante

- **C4 (`partial+OSError`):** si `os.write` escribiese 15 bytes y luego lanzase `OSError` (simulado), `_escribir_entero` no recorta (`ok=False, intacto=False, size=23`); en Linux/POSIX sobre fichero regular `write(2)` devuelve recuento corto o falla sin escribir.
- **C3 (`0200` solo escritura):** con línea previa cortada, `_abrir_diario` cae a `O_WRONLY` y `_linea_a_medias` devuelve `False`, pegando la línea nueva (`ok=True`, última ilegible). Coherente con el comentario de `_abrir_diario`.
- **C8 (diferencias nativas):** `'2026-12-29T09:30:05.Z'` da fecha en Python 3.9 y `None` en 3.13 (mismo resultado que `843a57e`); `'2026-W52-1'` da fecha en 3.13 y `None` en 3.9 (límite #6 del informe); `'2026-12-29T09:30:05z'` da `None` en ambos.
- **Lo que sobra (+143 −22 en `triage_helpers.py`, +9 −1 en `clasificadores.py`; 126 `+` y 23 `−` sin comentarios ni vacías):** C8 añade formato básico (`20261229`), hora sola (`T10`), coma decimal y espacio antes del huso más allá de `+0100` y décimas (~12 líneas evitables); `_abrir_diario`, `_linea_a_medias` y `_escribir_entero` son limpias pero podrían compactarse en menos líneas.

## 4. Falsas alarmas descartadas

- **C5, «revivir confirmado tras `undone` entre intento B y recibo B»:** descartada. `cmd_registrar` rechaza `event: "undone"` (`ok=False`) y `cmd_cerrar_deshacer` rechaza cerrar mientras `lote b` está abierto (`ok=False`, estado `registrado`).
- **C3, `0200 + cierre=True` devolviendo `ok=True`:** error propio al usar `"lote_cerrado"` en vez de `EVENTO_CIERRE = "move_batch_done"`; con el evento real devuelve `ok=False` (`Permission denied`).
- **Regresión en privacidad (monotonicidad):** en 50.000 entradas generadas (IBAN, tarjeta, términos, NFKC, invisibles), `retenia=4537, MENOS=0, MAS=11207`.
- **C3/C4 en concurrencia y rutas raras:** 8 procesos a la vez (4 con escrituras cortas) → `ok=240, buenas=240, malas=0`; 2 procesos con línea truncada → `ok=40, buenas=40, malas=1` (la truncada previa). Directorio, symlink a dir, `0400`, `ENOSPC`, vacío e inexistente devuelven sin lanzar.
- **C8 y `compactar --dias 30`:** resultado idéntico en Python 3.13 y 3.9 (`eliminadas=5`, conserva `rec_*`, `old_ts_rec_reg`, `unparseable`, `future`, `old_z_lower`).
- **Reversión independiente de C5 y C6:** `git revert --no-commit` de C6 (`2863ca2 46d18f8`), C5 (`e080de1 2dfa7f5`) y ambos juntos limpios sin conflictos; `tests.test_estado_log` + `tests.test_reglas_pipeline` pasan (`61 tests, OK`).
- **C1, `IBAN con 4 espacios`:** da `True` porque `plano` colapsa espacios antes de `_hay_iban`.
- **Debilitamiento de tests:** ningún test existente borrado o debilitado (`test_saneado_cortes.py` solo añade 31 líneas; único `skip` añadido es `@skipIf(geteuid() == 0)` en `test_privacidad_base_ilegible.py`).

## 5. Cifras del informe original repetidas

| Afirmación del informe | Resultado repetido |
|---|---|
| Suite 3.13: `1.808 tests, 0 fallos, 3 omitidos` | Sale (`Ran 1808 tests in 242.600s, OK (skipped=3)`) |
| Suite 3.9: `1.808 tests, 0 fallos, 3 omitidos` | Sale (`Ran 1808 tests in 223.703s, OK (skipped=3)`) |
| `scripts/i18n_validar.py`: válidos | Sale (`OK: catálogos válidos`) |
| Versión `3.28.24` en todos los ficheros | Sale (8 ficheros + entrada `CHANGELOG.md`) |
| Bancos: 132 correos (264 textos), 0 cambian saneado, 0/0 retenidos | Sale (`comparar.py` y script propio) |
| S0: 0 pérdidas en 72 controles y 20.000 al azar; resaneado 0 | Sale (`comparar.py`) |
| Huella `fbf2b22f12dc2a2c434d` | Sin comprobar (`A/herramientas/huella.py` está fuera de límites) |
| `respuesta_html.py` (5 idiomas × 5 marcas × 5 formatos) | Sale (idéntico) |
| `revision-D6` `sin-br` pasa a conservar respuesta | Sale (diff verificado en los `.txt` de `informes/correcciones/`) |
| Rojos sin cada arreglo (clon en `/tmp`) | Sale exacto: saneado `100`, C1+C7 `110`, C2 `6`, C3+C4 `20`, C8 (3.9) `18`, C5 `9`, C6 `2` |
| Peor tiempo saneado 100.000 chars (`0,48 s`) | Sale (`0,352 s` mín. de 3, antes `0,104 s`) |
| Peor tiempo privacidad 100.000 chars (`0,50 s`) | No sale: `'4 - '` da `0,486 s`, pero `'2.2.'` da `0,935 s`, `'2.2.\u3164'` `1,599 s` y `'２\u3164'+'2.2.'*24999` **`5,635 s`** (H1) |
| Líneas scripts segundo bloque (`+140 −19`) | Sale (total `843a57e..636e794`: `clasificadores.py +9 −1`, `triage_helpers.py +143 −22`, incluye `+11 −3` de `031901f` y `±1` de versión) |

## Ronda 2

Veredicto: se puede publicar con un ajuste menor en H1 (los seis puntos previos quedan resueltos, pero una entrada hostil de 100.000 caracteres con `U+FDFA` y un hueco/invisible sigue superando 1 s en 3.13 y 3.9).

- **1. H1 (tiempo, 100.000 chars, mín. de 3 `process_time`):** las entradas de ronda 1 bajan claramente de 1 s: `'２\u3164'+'2.2.'*24999` **0,147 s** (3.13) / **0,186 s** (3.9), `'2.2.\u3164'` **0,143 / 0,182 s**, `'4.4\u28004.'` **0,133 / 0,177 s**. `'\ufdfa'*100000` da **0,541 / 0,629 s** (coincide con 0,59 / 0,66 s del escritor).
  - **Sigue superando 1 s:** `'４\u3164' + '\ufdfa'*99998` (sin términos) **1,647 s** (3.13; corridas 1,647–1,732) / **1,889 s** (3.9; 1,889–1,923); `'\ufdfa\u200b\u3164' + '\ufdfa'*99997` (sin términos) **1,630 / 1,897 s**; y con 10 términos presentes que no casan `\b`, **2,693 / 3,055 s**.
  - Causa: `U+FDFA` se expande 18× en NFKC (1,8 MB) y al mezclarse con un carácter de hueco/invisible se normaliza varias veces en `t` y `normalizar_privacidad`. Arreglo mínimo: normalizar `NFKC(_sin_marcas(...))` antes o deduplicar antes de expandir cuando no hay cambio real.
- **2. H2 (falsos positivos, de 10.000 muestras):** todas las referencias con año vuelven a **0** (4.6.4, 4·6·4, 4 - 6 - 4, 4.6.5, 4.4.4.4 puntos/raya, 4.4.5, 4.4.4.2, 4.4.4.4.2, 4.4.4.4.3 y 4—4—4—4).
  - Coinciden con el escritor: `pedido 4.4.4.4` **346** (antes 0; escritor 342), `dos tel ES 4.4` puntos **493** (4,9 %; escritor 495), `tel int 4.4.4.4` puntos **695** (escritor 711), `4.6.4 (2-6)` **73** (escritor 72), `pedido 6.13` **527 → 539** (+12).
  - Otras formas corrientes (prefijos de red reales): `4.4.4.4` con `4xxx` (**1.003**), `35xx` (**1.025**), `22xx` (**973**); `4.6.5` `37xx` (**982**); `4.4.5` `56xx` (**1.008**); `62xxxx.13` (**514 → 1.485**, +971). Coherente con Luhn (~10 %) sobre prefijos admitidos.
- **3. Monotonía y C1/C7:** frente a `843a57e`, `50k_r1` da `retenia=4484, MENOS=0, MAS=9606` y `50k_nueva` `retenia=4433, MENOS=0, MAS=9560`. De 21 casos dirigidos (ajustando el ejemplo Mir a dígito Luhn válido `2200.7000.0000.0009`), pasan 20/21; el único fallo frente a `636e794` es `'4111\u31641111\u31641111\u31641111²'` (`843a57e=False, 636e794=True, 29e2555=False`) porque se dejaron de incluir `planos[1]` y `planos[2]` sin NFKC (`²` pasa a `2`).
- **4. H4 (`base_estado()` enlace roto):** symlink roto en `base_estado()`, en carpeta superior y en cadena de symlinks detienen todos con `privacidad_base_invalida` sin lanzar; carpeta nueva inexistente y symlink válido sin `config.yaml` devuelven `cfg`.
- **5. C8 (3.13 vs 3.9):** difieren solo en `2026-12-29T10+0100`, `20261229T103005Z`, `20261229T103005+0100`, `20261229`, `2026-W52-1`, `2026-12-29T10:30:05.5+01:00:00` (fecha en 3.13, `None` en 3.9) y `2026-12-29T09:30:05.Z` (`None` en 3.13, fecha en 3.9). Los 6 llamadores de `_parse_ts` consumen sellos internos (`ts`, `ts_registro`, `generado_en`); no afecta al formato normal del plugin.
- **6. Reversión y rojos sin arreglo (`29e2555`):** C6 (`fc3ae47 4f43b6f`), C5 (`3a77ff4 e39563a`) y ambos juntos se revierten sin conflictos (`61 tests, OK`). Rojos exactos al revertir solo el arreglo: `dea8d17` (`414` fallos en 13 tests), `0cbf8af` (`8`/10), `783bf0b` (`20`/8), `c98908b` en 3.9 (`14`/3), `3a77ff4` (`9`/8), `fc3ae47` (`2`/4).

## Ronda 3

Veredicto: se puede publicar (`6e22b67` cierra H1 en Python 3.13 y 3.9, mantiene `MENOS=0` frente a `843a57e`, recupera 21/21 casos dirigidos C1/C7 y deja intacta la tabla H2 frente a `29e2555`).

- **1. Tiempos (`contiene_dato_privado`, 100.000 chars, mín. de 3 `process_time`, 0 / 1 / 10 términos):**
  - Entradas previas en 3.13 (frente a `843a57e`): `'２\u3164'+'2.2.'*24999` **0,032/0,054/0,055 s** (`main` 0,066/0,067/0,083); `'４\u3164'+'\ufdfa'*99998` **0,035/0,179/0,177 s** (`main` 0,354/0,390/0,708); `'\ufdfa\u200b\u3164'+'\ufdfa'*99997` **0,035/0,182/0,181 s** (`main` 0,379/0,395/0,707); `dense_2_3_sp_6x` **0,198/0,197/0,197 s** (`main` 0,017/0,018/0,017).
  - En 3.9 (`main` entre paréntesis): `'２\u3164'+'2.2.'*24999` **0,031/0,045/0,046 s** (0,087/0,088/0,104); `'４\u3164'+'\ufdfa'*99998` **0,035/0,186/0,190 s** (0,457/0,498/0,836); `comb_only_50k` **0,028/0,043/0,042 s** (7,612/7,610/7,608).
  - Búsqueda de casos > 1 s (45+ entradas hostiles: 100.000 caracteres BMP distintos, SMP, Hangul, `U+FDFA` con términos sin `\b` y `\u3164` dentro de términos, dígitos densos, ligaduras): **0** superan 1 s; peores `bmp_mix_uFDFA_10t` **0,484 s** (3.13, `main` 0,426) / **0,517 s** (3.9, `main` 0,510) y `all_distinct_BMP+` **0,443 s** (`main` 0,069) / **0,464 s** (`main` 0,076).
- **2. Monotonía y C1/C7:** `50k_r1` `retenia=4809, MENOS=0, MAS=12709`; `50k_nueva` `retenia=4757, MENOS=0, MAS=12750`; casos dirigidos C1/C7 **21/21 OK** (incluye `'4111\u31641111\u31641111\u31641111²'`, que fallaba en `29e2555`).
- **3. Tabla H2 vs `29e2555`:** **0 diferencias** en las 22 filas de 10.000 muestras (`Total diff vs 29e2555: +0`).
