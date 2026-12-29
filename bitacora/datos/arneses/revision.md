# Revisión de la rama de los arneses (GPT-6.3 Astra) — solo estática

Transcrito por la dirección a partir de los dos mensajes del revisor. El
revisor **no ejecutó código del repositorio ni creó copia de trabajo**: leyó
`445c71a..6449242` con `git show`, `git diff` y `git grep`, y probó dos
comportamientos de la biblioteca estándar con Python 3.13 y 3.9. Por tanto,
**ningún punto está reproducido de extremo a extremo**: son sospechas con su
línea. Cada una pasa a hallazgo solo si un test la demuestra.

Los números de línea son de `6449242`; «:a→b» indica línea en `445c71a` →
línea en `6449242`.

## Sospechas, por script

### scripts/medir_delegado.py

- **M1 (preexistente, :91-94,111 → :105-112,129).** `importar` reconstruye el
  sobre sin las claves extra. Una respuesta con una fila buena y una clave
  adicional en la raíz pierde el motivo `esquema_no_conforme` que exigen
  `esquema.py:40,103,168` y `evaluadores.py:357`. Propuesta: validar el sobre
  antes de separar filas.
- **M2 (preexistente).** La excepción es por fichero, no por fila: una fila
  sin `id` interrumpe el fichero, conserva las buenas anteriores y omite las
  posteriores. Comparar `[buena, {}]` con `[{}, buena]`. Propuesta: aislar el
  error por fila.
- **M3 (arreglo F5 incompleto, :108).** Si `evaluaciones` aparece dos veces y
  la última lista está vacía, no se entra en la comprobación y se pierde
  `json_clave_duplicada`. Prueba de biblioteca estándar del revisor:
  `len(dict(json.loads('{"evaluaciones":[1],"evaluaciones":[]}', object_pairs_hook=list))["evaluaciones"])` da 0.

### scripts/osascript_ficticio.py

- **O1 (preexistente, :119 → :179; :43).** Con `-e`, `args` vale `[]` y se
  consulta `args[0]` antes de anotar: el lector completo sin argumentos puede
  no quedar anotado. Propuesta: normalizar igual que cuando el script llega
  por fichero.
- **O2 (preexistente, :44,138 → :46,196).** La entrada estándar usa
  `surrogateescape`: un byte que no es UTF-8 provoca `UnicodeEncodeError` al
  volcar el JSON sin escapes. Probado por el revisor con 3.9 y 3.13:
  `printf '\377' | python -IBc 'import sys,json;json.dumps(sys.stdin.read(),ensure_ascii=False).encode()'`.
  El test `:406` impone `strict`. Propuesta: normalizar todas las entradas
  antes de volcar y usar `with`.
- **O3 (arreglo F8, :177; preexistente :132).** Sigue clasificando por mera
  subcadena; «make new mailbox» cuenta como `crear_buzon`. Propuesta:
  distinguir la creación por plantilla.
- **O4 (arreglo F8, :74).** Inserción en `sys.path` que no se restaura y se
  acumula.
- **O5 (arreglo F9, :173; test :442).** El bloqueo cubre a los escritores, no
  a `medir` cuando lee. El test usa `sleep(0.5)` y no prueba que se llegue al
  bloqueo. El revisor no demuestra un fallo de concurrencia.

### scripts/sesion_ficticia.py

- **S1 (arreglo F2, osascript_ficticio.py:164 frente a sesion_ficticia.py:108).**
  Criterios distintos: una fila con destino e id pero sin sesión cuenta como
  registro previo en un sitio y luego desaparece en el otro. Propuesta:
  unificar criterios y cotejar lote, instancia y destino, separando deshacer.
- **S2 (arreglo F3, :91,109).** Sustituye bytes inválidos dentro de cadenas
  sin contarlos (`errors="replace"`), y admite `message_id` vacío o de
  espacios en el contador.

## Lo que el revisor da por bueno (estático)

- 24 + 34 + 27 tests en los tres ficheros; `git diff --check` limpio; 6
  ficheros tocados.
- Por AST: las 7 claves de la salida de `medir` y las 5 anidadas se
  conservan; solo hay 3 nuevas.
- No ve controles explícitos en los mensajes que recibe el evaluador. Matiz:
  el test busca nombres de reglas, no letras sueltas dentro del texto.
- Tabla de 166 roturas del autor: 2 en verde y 2 fallos de carga.

## Sin datos

macOS, tiempos, suite repetida, mutaciones repetidas.
