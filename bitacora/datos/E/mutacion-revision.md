PR 3 · novanoticia/email-triage-plugin v3.28.23 · 843a57e..ed7c0ec: conservar los 80 tests con retoques; ninguno exige C1-C10. Separar el fallo de registro observado en #1013.

## Qué retocaría (coste bajo, sin cambios hechos al PR)
- Alta, tests/test_mutacion_mover.py:74-95. El recibo pasa aunque en el script se sustituya `(resultados as text)` por `""`: el test reconstruye un JSON, no comprueba el retorno. Validar que el retorno concatena las filas y que el cierre admite ese recibo. En :32-39 tolerar espacios entre palabras: duplicar uno en `set resultados to {}` falla sin alterar el significado.
- Alta, tests/test_mutacion_registro.py:159-163. Pasa con `mock.patch.object(th,"cmd_cerrar_lote",return_value={"ok":True})` sin añadir línea. Comprobar una línea más, evento y lote o verificar la sesión. En :178-180 construir la muestra de cierre con literales, no con el mismo normalizador privado que la valida.
- Media, tests/test_mutacion_saneado.py:24-34. El test de diez líneas pasa si se devuelve solo la última línea al conservar y nada al cortar. Comparar con todo el texto de entrada o con CUERPO, respectivamente; mantener el recuento de cortes.
- Baja, tests/test_mutacion_scoring.py:69,87,127. Invertir solo `r["ignorados"]` rompe los tres: usar assertCountEqual y buscar el motivo de «y» por clave. Dos dependen del recorrido de verdicts; es estable, pero no es el contrato.
- Baja, registro:112-116. Quitar solo el conteo exacto de cinco llamadas internas si no se desea prometer cinco intentos; conservar rechazo y diario vacío. tests/test_triage_helpers.py:2020 ya comprueba el error. Dejarían de morir #997 y #998 si no se prueba ese límite.
- Baja, saneado:188-200. Hay 300 s de margen, no una dependencia de zona; fijar datetime.now y los mtime al mismo instante evitaría el riesgo tras una pausa larga. No vi rutas fijas ni dependencia del idioma del sistema.
- Reproducción de los anteriores: aplicar por separado los cambios descritos a la respuesta con mock en una copia y lanzar `$P -m unittest tests.test_mutacion_{mover,registro,saneado,scoring}` en bash. Comprobé las variantes de recibo, espacios, cierre sin escritura, firma y orden; no cambié los tests.
- Contraste con E2-refutacion.md: ni filtros privados, ni diario sin salto, ni escritura parcial (ENOSPC es excepción), ni reintento confirmado seguido de fallo, ni legado (SID posterior al corte), ni fechas ISO, NFD o límite de lectura. No se fija ningún fallo confirmado.

## Supervivientes de E1
- Muestra aleatoria de equivalentes: se sostienen 10/10 para las salidas públicas. #63 dirección y dominio salen juntos o ambos vacíos (no por any); #71 desglose interno de dicts; #449 con tres palabras ya pasa la subsecuencia; #617 [] y None son falsos, aunque cambia el retorno privado.
- #721 sin remitente de lectura la lista está vacía; #776 reasigna el mismo nivel; #1006 close libera el bloqueo sin descriptores duplicados vivos; #1019 JSON escapa CR; #1243 estado con éxito siempre trae ruta; #1271 el filtro posterior convierte LF. Razonamiento, no prueba de los 61.
- Alta, #1013: con rotación real y fallo simulado del bloqueo de registrar, se pierde la fila en la ruta activa pese a ok. En 3.13 y 3.9 quedan dos semillas y cero movimientos. El mutante que comprueba el inodo sin lock mejora el caso de rotación simulada. No fijar el resultado actual: reclamar registro presente o error. Frecuencia desconocida; compactar se omite si falta flock permanentemente.
- Media, #995: en carpeta temporal 0755 `cmd_registrar("datos.jsonl",{"nota":"simulada"})` funciona pero cambia la carpeta actual a 0700. Probar la ruta simple sin consagrar ese cambio de permisos; decidir antes qué directorios se deben proteger.
- Media, #216 y #271: con CUERPO seguido de «El 3 de mayo de 2026 Ana\nPrueba escribió:\nNo hay prórroga», #216 recorta el final; con «-----Mensaje original-----\n    > cita», #271 deja el texto vacío. Probar conservación del extracto; no demuestran movimiento erróneo.
- Baja, #37,40,52 (limpieza), #100,101,131,182,199,200,206 (citas), #521,522 (pasadas), #730 (motivo): sin daño directo de registro, movimiento, sesión o escapado demostrado. No son equivalentes por descarte.

## Reproducción de #1013 en rev-mut (solo directorio temporal)
```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1
P=../venv/bin/python  # repetir con ../venv39/bin/python y otro temporal
"$P" - <<'PY'
from tests import DIR_SCRIPTS
import triage_helpers as th, fcntl, errno, json
from unittest.mock import patch
r=th.ruta_estado("session_log.jsonl")
for i in range(5): assert th.cmd_registrar(r,{"seed":i})["ok"]
real=fcntl.flock; rot=[]
def fallo(fd,op):
    if op==fcntl.LOCK_EX and not rot:
        rot.append(True); assert th.cmd_compactar(r,max_lineas=2)["cambio"]
        raise OSError(errno.ENOLCK,"fallo simulado")
    return real(fd,op)
with patch.object(fcntl,"flock",fallo):
    print(th.cmd_registrar(r,dict(session_id="20261122-101500",message_id="a@example.invalid",from_folder="Entrada",to_folder="Revisión",score=6,modo_scoring="determinista",status="pending"))["ok"])
with open(r) as f: print([json.loads(l).get("message_id") for l in f])
PY
```

## Mediciones y órdenes
- Linux, sin Mail ni Mac. En rev-mut, con el entorno anterior, `$P -m unittest discover -s tests -t .`: 1.844, 3 omitidos, sin fallos, 137,601 s en 3.13 y 169,452 s en 3.9. `$P scripts/i18n_validar.py` correcto en 3.13.
- Añadir `-p 'test_mutacion_*.py'`, LC_ALL=C, PYTHONHASHSEED=1,2,3 y TZ=UTC,Pacific/Auckland,UTC: 80/80 seis veces; 0,134/0,206/0,217 s y 0,277/0,258/0,136 s. Medianas equivalentes al 0,15 % del total; estimación de coste, no diferencia A/B.
- En copia de E, `../venv/bin/python mutar.py resumen` coincide con antes.txt y despues.txt por función. Muertos estrictos: 1.103→1.343 de 1.425 (77,4→94,2 %); 1.107→1.347 y 77,7→94,5 % incluyen 4 agotados. 318→78 vivos. No regeneré toda la campaña.
- Semilla random.Random(20261229), sample de 30 de los 240 en orden de mutantes.json y luego 10 de sorted(equivalentes.json). Sufijos: 31,118,186,295,324,325,326,327,415,622,682,862,865,913,952,1012,1017,1063,1087,1122,1136,1138,1159,1160,1264,1268,1364,1418,1422,1423.
- Copia de E sin resultados previos, MUT_REPO=ruta absoluta a rev-mut, MUT_PROC=1; `$P mutar.py correr FASE --solo muestra30.ids` (ID completo por línea; nuevos, cubre, clase). 30/30 murieron en el mismo test y por la misma causa; 1.399+625 ejecuciones antiguas sin fallos. #1012,1017,1264 sin traza: juntos pasaron 1.763 anteriores con corre.py orden, excluido el comparador textual i18n. No corrí 30 suites completas.
