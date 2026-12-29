# E2: refutación de los hallazgos sobre `main` (843a57e, v3.28.23)

Resultado: 10 confirmados, 2 dudosos y 12 refutados. Ningún confirmado pierde ni borra correo. Los más dañinos dejan salir un dato bancario hacia una capa externa o dejan correo movido sin poder deshacerlo. Aparte, de los cuatro candidatos de la mutación que no estaban en la lista, tres quedan refutados y uno dudoso (último apartado).

Los 23 hallazgos (Astra 5, Helium 13, Grok 5) son 24 fallos distintos: se han unido los repetidos y separado los que mezclaban varios. Todas las reproducciones se ejecutaron en Python 3.13 y 3.9.

Comprobado: lo que dice «qué pasa» y los tests. Estimación: la frecuencia y las líneas del arreglo, que no se ha escrito. Sin comprobar: nada se ha probado en un Mac; donde pone «simulador» es `scripts/osascript_ficticio.py`.

A = Astra, H = Helium, G = Grok; el número es el orden en su informe. TH = `triage_helpers.py`.

## Confirmados, por orden de daño

| Id | Quién | Qué pasa | Daño y frecuencia | Arreglo mínimo | Recomendación |
|---|---|---|---|---|---|
| C1 | H2, G1 | Con `datos_bancarios: true`, un IBAN o una tarjeta con raya, guion no separable, puntos, « - » o ancho completo se envía | Dato privado que sale. Plausible sin mala fe: basta un guion tipográfico. Solo afecta a quien usa una capa externa y activó el filtro | NFKC y más separadores en `_hay_iban` y `_hay_tarjeta` (TH); unas 6 líneas | Arreglar ahora |
| C2 | H1 | Si el `config.yaml` de la base es un enlace roto o un directorio, el filtro de la base se ignora sin avisar | Dato privado que sale. Raro: config enlazado a una carpeta no montada y otra copia en `--config` | `os.path.lexists` en vez de `isfile` (`clasificadores.py:505`); 1 línea | Arreglar ahora |
| C3 | A2, H7 | Si la última línea del diario no acaba en salto, el registro siguiente se pega a ella y se pierde con `ok: true` | Registro corrupto. El lote se mueve, `cerrar-lote` rechaza el recibo entero y quedan 0 deshacibles hasta reparar. Raro: corte previo o diario editado a mano | Mirar el último byte bajo el bloqueo y anteponer un salto; unas 5 líneas | Arreglar ahora |
| C4 | A1, H7, G3 | Una escritura a medias devuelve `ok: true` | Igual que C3, y además rompe la línea siguiente. Muy raro: disco casi lleno | Comprobar lo escrito; si falta, volver al tamaño previo y dar `ok: false`; unas 8 líneas | Arreglar ahora, con C3 |
| C5 | H3 | Un reintento `fallido` tapa un movimiento ya `confirmado` del mismo correo | Correo movido que ya no se ofrece deshacer. Raro: exige relanzar un lote con correos ya movidos, y `config.yaml` dice que mover no se reintenta solo | Conservar el intento confirmado y no deshecho en `_estado_sesiones`; unas 6-8 líneas | Arreglar ahora |
| C6 | H5 | Un lote sin recibo sale `valido` si su `session_id` es anterior al 18-10-2026 08:33 | Sesión válida que no lo es. Muy raro: reloj atrasado o identificador copiado | Mirar `falta_recibo` antes que `legado` en `cmd_verificar_sesion`; 1-2 líneas | Arreglar ahora |
| C7 | H2, G2 | Un término privado partido por U+E0100, U+180B, U+3164 o U+2800 se envía | Dato privado que sale. Muy raro: el remitente no gana nada con ello | Quitar esos caracteres solo en `normalizar_privacidad`; 1-3 líneas | Arreglar con C1 |
| C8 | A4, H12 | Python 3.9 no lee fechas con `+0100` ni con décimas, y la corrección no se aprende | Preferencia ignorada sin aviso. Posible: el `ts` lo escribe el modelo | Normalizar en `_parse_ts`; unas 3 líneas | Arreglar ahora |
| C9 | A3, H4, G4 | «Dejar en su buzón» se planifica como movimiento si la tilde viene descompuesta | Casi estético: en el simulador sale `fallido`, el correo no se mueve y el resto del lote sí. Raro | Comparar en NFC en `cmd_montar_mover`; 1-2 líneas | Dejar para cuando se resuelva D2 |
| C10 | A5 | Leyendo con orden, el correo del segundo exacto del límite entra; sin orden, no | Ninguno apreciable; solo lectura | `>` por `>=` en `_indice_ordenado`; 1 carácter | Dejar, o de paso |

Reservado al mantenedor: ningún arreglo toca `SKILL.md`, valores por defecto ni S0, y C1, C2 y C7 retienen más, no menos. Dos avisos:

- C1 puede retener algún número con puntos que cumpla Luhn por azar; ese correo lo evaluaría el principal. El test incluye números corrientes que no deben retenerse.
- C5 y C6 cambian el resultado de `estado-log` y `verificar-sesion` en esos casos, sin campos nuevos. Conviene que el mantenedor lo apruebe.

C3 y C4 se detectan después de mover, nunca salen `valido`. En el simulador, C3 se recuperó como manda PASO 5.V: volver a registrar la línea que falta y cerrar otra vez.

C6 cubre solo lotes de Mail.app. Sin `lote_id`, usar `ts_registro` cubriría más, pero choca con `test_sesion_anterior_es_legado`; no lo propongo.

## Tests en rojo

En `E2-refutacion/`, uno por confirmado. Fallan en 3.13 y 3.9, salvo el de C8, que falla en 3.9 y pasa en 3.13.

- C1 `test_privacidad_bancaria_separadores.py`; C2 `test_privacidad_base_ilegible.py`
- C3 `test_registro_ultima_linea_sin_salto.py`; C4 `test_registro_escritura_corta.py`
- C5 `test_reintento_fallido_conserva_confirmado.py`; C6 `test_sesion_legado_con_recibo_pendiente.py`
- C7 `test_privacidad_termino_invisibles.py`; C8 `test_correcciones_fecha_iso_py39.py`
- C9 `test_mover_mismo_buzon_nfd.py`; C10 `test_ventana_limite_exacto.py`

## Dudosos

- D1 (H7, G3), `registrar` no llama a `fsync`: es cierto, pero el test solo cuenta llamadas. Falta decidir si el diario promete resistir un corte de luz; `CLAUDE.md` no lo dice. Recomiendo documentarlo como límite.
- D2 (H4, G4), el script de mover nombra el buzón sin comparar en NFC: el changelog de v3.28.9 ya lo da por pendiente. Falta ejecutar `montar-mover` en un Mac con un buzón guardado en NFD. Los buzones se resuelven antes de mover, así que lo esperable de un fallo es que no se mueva nada.

## Refutados

- R1 (H3), dos lotes confirmados del mismo correo cuentan 2 y 1: son dos intentos y un correo; PASO 5.V pide el número de intentos.
- R2 (H4), `cerrar-lote` rechaza un recibo que difiere en NFC/NFD: `montar-mover` copia el nombre literal al recibo; exige reescribirlo a mano.
- R3 (H6), cierre escrito a mano con `registrar`: `test_reglas_pipeline.py` lo usa a propósito y con `lote_id` se rechaza.
- R4 (H6), `fallidos` inventados: con `lote_id` se rechaza. Sin él, no hay flujo que lo produzca: la CLI exige `instancias_mail` y Gmail no tiene adaptador.
- R5 (H6), dos cierres iguales suman: no se distinguen de dos lotes legítimos de un correo; quitar uno sería el fallo.
- R6 (H8), cuenta distinta entre intento y recibo: ejecutado, `cerrar-lote` lo rechaza; solo pasa con un diario escrito a mano.
- R7 (H9), rangos y entradas huecas en `montar-mover`: un `mail_id` alto falla antes de mover. Destino igual a origen, identificadores vacíos y lote vacío no movieron nada en el simulador.
- R8 (H10), `NaN` y `plantilla` no booleana: exigen meter antes un valor no finito a mano; `plantilla` sale siempre como booleano (por lectura). Detalle y corrección, en el último apartado.
- R9 (H11), dos deshacer a la vez: `undone` es terminal y el estado final es correcto; solo queda viejo un recuento de la respuesta.
- R10 (H12), corrección con fecha futura: `test_decay` fija ese descarte y se corrige solo al pasar la hora. La `z` minúscula no la escribe ningún flujo.
- R11 (H13), DEL y C1 en `applescript_quote`: no cierran el literal, y en un Message-ID quedan señalados como sospechosos.
- R12 (G5), salto de línea en el nombre del buzón: exige ese salto en el config del dueño y otro buzón igual con un espacio.

## Candidatos de la mutación

Los cuatro se reproducen en 3.13 y 3.9 (2 y 3, con `E/candidato2.py`). Ninguno queda confirmado: 2, 3 y #995 refutados, #1013 dudoso. El candidato 1 es C4.

- Candidato 2, repetir `cerrar-lote` con la salida de texto antigua da `descuadre`: refutado, es R5 visto desde el otro lado. Dos lotes legítimos de un correo dan el mismo texto y hoy salen `valido`; descartar el repetido los rompería. Además, la CLI ya no genera ese texto: `montar-mover` sin `instancias_mail` se rechaza. Si ocurriera, el correo no se toca: se deja de ofrecer deshacer, pero `--incluir-sin-cerrar` lo recupera. Recomiendo dejarlo.
- Candidato 3, `registrar` acepta `score: NaN`: sigue refutado, pero corrijo el motivo de R8. Dije que `scoring` solo da números finitos y no es cierto: devuelve `NaN` y ARCHIVE si `extra_points` o una regla dura del config valen `NaN`.
  Nadie produce ese valor sin escribirlo a mano: los filtros suman constantes y la plantilla trae números. Con `NaN` en el diario, `verificar-sesion` dio `valido` y deshacer siguió disponible.
  Si se quiere cerrar, el sitio es `scoring`, no solo `registrar`: `math.isfinite` en ambos, unas 3 líneas. Recomiendo dejarlo.
- #1013, `registrar` da `ok` y la fila no queda en el diario si `compactar` lo rota y a la vez falla el bloqueo: DUDOSO. La rotación es real, pero el fallo solo lo he visto simulado. Con bloqueo real, 14.400 `ok` con rotaciones simultáneas y ninguno perdido; con fallo permanente, `compactar` no rota.
  Hace falta que `flock` funcione para `compactar` y falle para `registrar`, con dos sesiones solapadas y la base en red. Hay un caso de [NFS con dos equipos](https://serverfault.com/questions/1001700/flock-fails-on-shared-nfs-for-exclusive-blocking-locks-from-2-different-maschine), pero en NFS con Linux [el bloqueo exclusivo exige abrir para escribir](https://man7.org/linux/man-pages/man2/flock.2.html) y `compactar` abre solo para leer, así que no debería rotar (sin probar). En macOS, [NFS con `nolocks`](https://man.freebsd.org/cgi/man.cgi?query=mount_nfs&sektion=8&manpath=macOS+13.6.5) falla siempre. iCloud Drive: hipótesis, bloqueo local normal, sin protección entre dos Mac. Lo decidiría un Mac con la base en NFS con bloqueos.
  Daño: con dos movidos, `cerrar-lote` rechaza el recibo y `verificar-sesion` da `incompleto`; volver a registrar la fila y cerrar lo dejó `valido`. En `wt-corr` (29e2555) sigue igual. Arreglo: quitar `lock is not None and` de la comprobación del inodo; 1 línea, con ella pasan 260 tests relacionados en copias temporales de 843a57e (3.13 y 3.9) y de `wt-corr` (3.13). Reduce la ventana, no la cierra. Recomiendo incluirlo solo si se vuelve a tocar `registrar`; ejemplo en `E2-refutacion/dudoso_registro_rotado_sin_bloqueo.py`.
- #995, `registrar --ruta datos.jsonl` deja la carpeta actual en 0700: REFUTADO. Ocurre también por la CLI y con cualquier ruta fuera de la base, pero `SKILL.md` y sus referencias siempre dan `~/.email-triage/...`, y la respuesta trae `aviso_ruta`. Es una decisión documentada (`_asegurar_dir_privado`, QW5) y `test_dir_preexistente_laxo_se_reafirma_a_700` la fija: limitar el cambio a la base lo rompe. Solo restringe permisos. Igual en `wt-corr`. Recomiendo dejarlo.
