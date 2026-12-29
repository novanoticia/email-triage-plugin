# Informe F · CI en macOS y Python 3.9

El CI queda preparado para probar Python 3.9 y macOS, en dos commits locales. En Linux está
todo en verde. **Nada de macOS se ha ejecutado**: ni la suite ni la compilación real de los
AppleScript. Eso se verá por primera vez en el PR.

- Rama: `perplexity/ci-macos-39`, commits `4aef04d` y `491470d`, sobre `main` `59456ad` (v3.28.22).
- Sin push, PR ni workflows lanzados. No se ha tocado `plugins/` ni `.claude-plugin/`, ni subido versión.

## Respuesta a la revisión

La revisión está en `revision-F.md`. Los tests se escribieron antes que el arreglo; el fallo está
en `/tmp/f/rojo-revision.txt`. Los de F3 pasaban ya, porque el YAML no tenía el defecto: su prueba
son las mutaciones del revisor.

| Hallazgo | Qué he hecho | Commit |
|---|---|---|
| F1: verde sin compilar | Falla con el inventario vacío, con una salida vacía o ausente y si el control no es un rechazo expreso. Un cuelgue, una señal o un 0 sin fichero ya no cuentan como rechazo | `491470d` |
| F2: los tests no notan que falte `montar-mover` | El compilador falso apunta lo que recibe y el test lo compara, una a una, con el inventario. El resumen cuenta compilaciones reales | `491470d` |
| F2: solo dos de cinco variantes salían de la CLI | Las cinco salen ahora de la CLI | `491470d` |
| F3: tests del YAML permisivos | Comparan los pasos enteros de `macos.yml`, el Python de cada pata de `unittest` y los permisos efectivos de cada trabajo | `491470d` |
| Comentario sobre Python en ARM | Retirado; queda el motivo real de usar 3.13 | `491470d` |
| Tamaño del script | 197 líneas, 2 más que antes. Fuera `os`, un recorrido doble de los huecos y las variantes por nombre; dentro, las guardas de F1 y la llamada a la CLI | `491470d` |

**Las variantes de `montar-mover`.** Tres de las cinco buscaban la cuenta por nombre y se montaban
llamando a la función interna. La CLI las rechaza con `falta instancias_mail`, así que nadie puede
obtener esos scripts con la orden. Las he sustituido por cinco que la CLI sí emite: carpeta de
archivo y archivo nativo, cada una con y sin respuesta pendiente, y listas vacías. **Se pierde** la
compilación de la forma antigua, por nombre, que solo queda al alcance de quien llame a la función.

**Órdenes del revisor, repetidas con los arreglos:**

| Orden | Antes | Ahora |
|---|---|---|
| F1, `.scpt` de cero bytes | 0, «14 de 14» | 1 |
| F1, lista vacía | 0, «0 de 0» | 1 |
| F1, control con 0 y sin fichero | 0, «14 de 14» | 1 |
| F2, saltarse `montar-mover` | tests en verde, código 0 | un test falla, código 1, «9 de 14» |
| F3, las cuatro mutaciones | tests en verde | tests en rojo en las cuatro |

La orden de F1 imprime 0 en su primera línea, «normal (scpt vacío)». Es correcto: reutiliza el
compilador falso de los tests, que ahora sí escribe datos. El caso de cero bytes se repitió con uno
que deja el fichero vacío (`/tmp/f/rev-f1-vacio.sh`).

Sobre la duración, que el revisor deja como sospecha: cada resultado se imprime al momento, de modo
que un corte del trabajo conserva los nombres anteriores. No he bajado el tope de 120 s por script
sin tener tiempos reales de macOS.

## Qué he cambiado

| Fichero | Cambio |
|---|---|
| `.github/workflows/tests.yml` | `unittest` suma Python 3.9; `fail-fast: false`; `permissions: contents: read` en la raíz |
| `.github/workflows/macos.yml` (nuevo) | Pasa la suite en macOS con Python 3.13 y compila los AppleScript |
| `scripts/compilar_applescript.py` (nuevo) | Compila 14 scripts con `osacompile`, sin ejecutarlos |
| `tests/test_ci_macos.py`, `tests/test_compilar_applescript.py` (nuevos) | 30 tests |

No se ha modificado ningún test existente.

### Decisiones

- **macOS va en un fichero aparte.** `tests/test_i18n_paquete.py` fija que `tests.yml` tiene
  exactamente tres trabajos. Un cuarto habría obligado a cambiar ese test.
- **3.9 corre en `ubuntu-24.04`; 3.12 y 3.13 siguen en `ubuntu-latest`.** Según las fuentes
  consultadas, `ubuntu-latest` pasa a Ubuntu 26.04, para la que no hay Python 3.9
  ([aviso de runner-images](https://github.com/actions/runner-images/issues/14748),
  [caso descrito](https://nilaykabariya.blog/deploy/setup-python-version-not-found-ubuntu-26-04)).
  La copia de la documentación de GitHub que leí aún la enlazaba a 24.04. El cambio sirve en
  ambos casos y no altera los nombres de los checks.
- **`fail-fast: false`.** Por defecto, un fallo en 3.9 cancelaría 3.12 y 3.13, que son
  obligatorios, y 3.9 lo sería también de hecho.
- **macOS usa una sola versión, 3.13**, la más nueva de la matriz: ahí se prueba el sistema. La
  versión anterior de este informe decía que las imágenes con ARM no traen Python anterior a 3.11.
  No está confirmado, y hay
  [un análisis](https://lesstep.com/github-actions/errors/python-version-not-found/) que cita un
  3.9.13 descargable para Apple Silicon. macOS con 3.9 queda sin probar por elección, no porque sea
  imposible.
- **Coste.** Los runners estándar son gratuitos en repositorios públicos
  ([documentación de GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)).

### Permisos (añadido del mantenedor)

- El bloque está en la raíz de `tests.yml`, justo antes de `jobs:`. El de `i18n` no cambia.
- **No cubre el trabajo de macOS**, porque vive en otro fichero: `macos.yml` lleva su propio
  bloque, igual, en la raíz.
- Ningún trabajo de esos dos ficheros necesita más que leer. Lo he comprobado leyendo sus pasos:
  descargan el código, instalan Python y ejecutan órdenes locales, sin `gh`, tokens ni secretos.
- El cierre de los dos avisos de CodeQL solo se puede confirmar en GitHub.

### Qué compila el script

`python3 scripts/compilar_applescript.py --listar` da los 14 nombres, también en Linux:

- los tres ficheros `.applescript`; la plantilla consolidada, dividida en sus cuatro scripts;
- los dos bloques `applescript` de la documentación;
- el AppleScript de `scripts/sonda_vip.py`;
- cinco variantes de `montar-mover`, obtenidas de la CLI (véase arriba). Los datos son inventados,
  con comillas, barras y tildes.

Si algo no compila, el trabajo falla e imprime `NO COMPILA: <nombre>`, el error y la fuente
numerada; sigue con los demás y termina con la lista de los que fallan. Antes comprueba que
`osacompile` compila un script mínimo y rechaza el mismo sin su `end if`. Si no, falla, porque su
visto bueno no valdría. Sin `osacompile` sale con código 2, no con 0.

## Comprobaciones locales

`V` es `/home/user/workspace/campana/`. Todo se ejecutó sobre un clon limpio de `491470d`, salvo
donde se indica, con `EMAIL_TRIAGE_HOME` en una carpeta temporal.

| Comprobación | Orden | Resultado | Salida |
|---|---|---|---|
| Suite con 3.9 | `V/venv39/bin/python -B -m unittest discover -s tests -t .` | 1.615 tests, OK, 3 omitidos | `/tmp/f/final2-venv39.txt` |
| Suite con 3.12 | igual con `venv312` | 1.615, OK, 3 omitidos | `/tmp/f/final2-venv312.txt` |
| Suite con 3.13 | igual con `venv` | 1.615, OK, 3 omitidos | `/tmp/f/final2-venv.txt` |
| Partida, en `main` | la misma, con las tres versiones | 1.585, OK, 3 omitidos | `/tmp/f/base-venv*.txt` |
| Demás pasos de `unittest`, con 3.9 y 3.13 | `python3 /tmp/f/pasos.py unittest "Tests de triage"` | 6 de 6 bien en cada versión, incluido el fuzz | `/tmp/f/todo2.log` |
| Pasos de `sincronia-con-release` e `i18n`, con 3.12 | `python3 /tmp/f/pasos.py <trabajo>` | todos bien | `/tmp/f/todo2.log` |
| Mutador i18n | `python3 scripts/i18n_mutar.py`, con 3.12 | 59 mutantes, 59 detectados, código 0 | `/tmp/f/mutar2.txt` |
| Sintaxis de los workflows (copia de trabajo, mismo contenido) | `/tmp/f/lint/bin/actionlint -shellcheck= .github/workflows/tests.yml .github/workflows/macos.yml` | sin avisos; shellcheck desactivado | — |

`pasos.py` extrae los pasos de `tests.yml` y los ejecuta con `bash -e`; se salta la instalación de
dependencias. Las salidas están en `/tmp/f` y no se conservan con el repositorio.

Los tests nuevos se vieron fallar antes de escribir el código (`/tmp/f/rojo.txt`) y, el de
permisos, antes de añadir el bloque (`/tmp/f/rojo-permisos.txt`). En Linux el compilador es uno
falso: esos tests prueban el script, **no que los AppleScript compilen**.

## Checks en el PR

| Check | Estado |
|---|---|
| `unittest (3.9)` | **nuevo**, no obligatorio |
| `macos` | **nuevo**, no obligatorio |
| `unittest (3.12)`, `unittest (3.13)`, `i18n`, `sincronia-con-release` | los obligatorios de siempre, mismo nombre |

Aparecerá además el de la revisión de Mistral, que viene de otro workflow y no he tocado; no he
comprobado su nombre exacto. CodeQL puede añadir los suyos. Los nombres de la tabla se deducen del
YAML y un test los fija; falta verlos en el PR.

## Qué queda sin probar

1. La suite en macOS. Puede destapar fallos reales; serían hallazgos.
2. La compilación real de los 14 scripts, incluidos los que genera `montar-mover`.
3. Que el runner instale Python 3.9 en `ubuntu-24.04`.
4. macOS con Python 3.9.
5. Que los scripts hagan lo que deben: compilar solo revisa sintaxis y términos.

### Si el runner no encuentra Mail

Casi todos los scripts nombran `application "Mail"`, y compilar exige leer su diccionario. No está
resuelto. Hay terceros que informan de que, en macOS 27.2 y con Mail cerrado, no compila por nombre
(error -2741) y sí por identificador
([apple-mail-mcp](https://github.com/sweetrb/apple-mail-mcp/pull/285),
[macos-apps-mcp](https://github.com/elfensky/macos-apps-mcp/blob/develop/docs/mail-applescript-facts.md)).

Si algún script no compila, el trabajo prueba las dos formas y dice cuál funciona. Haría esto:

1. Mirar qué forma falla: por nombre, por identificador o ambas.
2. Si falla solo por nombre, proponer abrir Mail en el runner antes de compilar, o que los scripts
   usen `application id "com.apple.mail"`. Lo segundo toca `plugins/` y es otro encargo.
3. Si fallan las dos, comprobar si existe `/System/Applications/Mail.app` en la imagen.

En ningún caso marcaría el paso como opcional para que salga en verde.

## Propuestas fuera de este encargo

- Añadir Python 3.9 al trabajo de macOS, si se confirma que el runner puede instalarlo.
- Compilar también `montar-leer-metadatos`, `montar-leer-cuerpos` y `montar-consulta-enviados`. El
  encargo solo nombraba `montar-mover`. El último lleva fechas literales, que dependen del idioma
  del sistema al compilar.
- Actualizar `CLAUDE.md` y `AGENTS.md`, que describen los checks y no mencionan los nuevos.

## Cómo revertir

`git revert 491470d 4aef04d`. Los checks obligatorios conservan su nombre, así que no hay que tocar los
ajustes de `main`.
