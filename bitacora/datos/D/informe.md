# Informe D · El saneado reduce las pérdidas de texto (v3.28.23)

Está corregido todo lo señalado en las dos vueltas de revisión (D1 a D6, D8 a D13 y el reenvío con
«FYI»), salvo D7, que queda documentado. No he probado nada en macOS ni con correo real.

- Rama `perplexity/saneado`, cuatro commits locales sobre `main` `59456ad`. Sin push. Los de las
  entregas anteriores (puntas `72252d6` y `48b23eb`) se han rehecho.
- 398 líneas cambiadas sin contar tests (328 añadidas y 70 quitadas), por debajo de 400 pero sin
  sitio para más. Orden: `git diff --shortstat main -- . ':!tests'`.

| Commit | Contenido |
|---|---|
| `0bd91ba` | Tests nuevos, que fallan |
| `a593b65` | El arreglo, `SKILL.md` y `sanitizacion-manual.md` |
| `fcf3621` | Versión y changelog |
| `7379930` | Línea base de i18n, sola y la última; `COMMIT_BASE` es `a593b65` |

## Respuesta a la revisión

Los tests de esta tabla están en `0bd91ba`.

| Hallazgo | Qué he hecho | Commit |
|---|---|---|
| D1, plazo encima de la cita | Dos líneas ya no se unen si la segunda es una atribución completa o la primera acaba en punto, salvo que la segunda empiece por la dirección o el verbo (ver D12) | `a593b65` |
| D2, respuesta bajo una cabecera de Outlook con `>` | Si debajo de la cabecera hay `>`, se quitan ella y las líneas marcadas, y se conserva la respuesta | `a593b65` |
| D3, `>` que cierra etiquetas en HTML | En HTML con líneas que empiezan por `>`, S1 espera a la pasada que ya existía tras S2. Fuera la regla de los tres cierres | `a593b65` |
| D4, la firma se lleva un reenvío o una frase | `--` no es firma si detrás hay una marca de reenvío o cita, o una frase de tres o más palabras con punto. Tras la firma del móvil solo cabe el modelo | `a593b65` |
| D5, el aviso legal se lleva lo siguiente | Acaba con su frase o su párrafo; solo lo siguen fórmulas legales del mismo párrafo. Cubre también el HTML, porque S2 deja un hueco entre bloques | `a593b65` |
| D6, una o dos líneas con `>` | Se conservan si no llevan atribución, como dice la guía. El coste está en la duda 1 | `a593b65` |
| D7, correo que acaba en ` [truncado]` | Sin arreglar. Límite conocido, escrito en la guía | `a593b65` |
| D8, cabeceras con sangría | Se admiten hasta tres blancos delante | `a593b65` |
| D9, `<SCRİPT>` con i turca | Corregido al arreglar D10: el resultado vuelve a ser el de `main`, y el test ya lo compara con esas letras | `a593b65` |
| Reenvío con «FYI» | Si lo propio no llega a los 30 caracteres de S5, se conserva el reenvío. Unas cuatro líneas; ver D11. Decisión del mantenedor | `a593b65` |
| **D10, `<SCRİPT>…</SCRİPT>` lanzaba una excepción** | «İ» en minúscula son dos letras y el cierre no se encontraba. Ahora se busca con la misma clave con que se anotó, así que siempre aparece. El test prueba 3.000 correos con İ, ı, ß, ſ y K (kelvin) dentro de etiquetas | `a593b65` |
| D11, el reenvío con «FYI» arrastraba el hilo anterior | Acotado: si lo reenviado trae texto propio, sus citas se quitan como siempre y se conserva la respuesta de debajo. Si es solo una cita, esa cita es el mensaje y se conserva. Vale también para Apple Mail | `a593b65` |
| D12, atribución partida antes del nombre | Se unen las dos líneas si la primera acaba en coma, o si la segunda lleva la dirección y la primera no acaba en punto. Nunca si la segunda ya está completa (D1) | `a593b65` |
| D13, 29 caracteres y un espacio invisible | El comentario se mide ya limpio, como en S5 | `a593b65` |
| Test de tiempo | Un caso que pase de 1 s se repite hasta tres veces y vale el mejor. El umbral no cambia | `0bd91ba` |
| Tiempo | Ver «Tiempos». El umbral no cambia | `a593b65` |
| Piezas sobrantes | Fuera el comodín de 30 caracteres y la continuación legal por una palabra suelta | `a593b65` |
| Palabras | Guía, changelog y commits dicen «reduce las pérdidas» y qué casos cubre | `a593b65`, `fcf3621` |

**Órdenes del revisor**, repetidas desde mi copia sobre `7379930`:

- **A:** el dato se conserva en 1, 1b, 2, 3, 4, 4b, 4c, 4d, 5, 5b, 5c, 6 y FYI. El 7 (D7) sigue como
  estaba y en el 8 (D9) «prueba» ya no pasa.
- **B:** `12 12 12 0` en S0, los mismos recuentos en los 18 ejemplos y ninguna cabecera deja pasar
  texto antiguo, con sangría o sin ella.
- **D10:** `True` en las dos etiquetas con 3.13 y 3.9.
- **E:** S0 coincide en los 48 controles. «corta», «partida» y «partida-en» ya no dejan pasar
  `ANTIGUO`; «resp» conserva «Firma mañana.» y «29+marca» conserva el reenvío.

## Tiempos

Dominaba el coste el trabajo por línea y por carácter, no un patrón: se probaban cinco patrones de
cita en cada línea, S0 repasaba cuatro vistas casi siempre idénticas y se clasificaba cada carácter
por separado. Ahora un solo patrón descarta las líneas que no pueden ser marca, S0 no repite vistas
iguales y cada carácter distinto se clasifica una vez. Comparé con y sin ese descarte 60.000 correos
aleatorios: 0 diferencias. Fue en la segunda vuelta, sobre `48b23eb`.

`cmd_sanitizar` con 100.000 caracteres y Python 3.9, en segundos. La última columna es el peor tiempo
de reloj de siete medidas con la máquina muy cargada (carga de 9 con 2 núcleos): tres casos pasan de
1 s aunque su CPU no llega a 0,21 s, y por eso el test reintenta. Con poca carga, la versión `48b23eb`
no pasó de 0,34 s de reloj; no he podido repetir esa medida con la versión final.

| Caso repetido | CPU, `72252d6` | CPU, `48b23eb` | CPU, final | Reloj, peor de 7, final |
|---|---|---|---|---|
| `\n` | 0,409 | 0,093 | 0,090 | 0,612 |
| `\n \n` | 0,317 | 0,082 | 0,080 | 0,499 |
| espacio | 0,131 | 0,053 | 0,054 | 0,364 |
| `\t\n` | 0,272 | 0,075 | 0,074 | 0,473 |
| `\r\n` | 0,263 | 0,066 | 0,066 | 0,584 |
| `\u2028\n` | 0,290 | 0,094 | 0,095 | 0,833 |
| `--\n` | 0,308 | 0,183 | 0,205 | 1,388 |
| `_____\n` | 0,231 | 0,141 | 0,142 | 1,049 |
| `> \n` | 0,315 | 0,104 | 0,109 | 0,687 |
| `<` | 0,143 | 0,064 | 0,064 | 0,695 |
| `De: a\n` | 0,290 | 0,173 | 0,173 | 0,990 |
| `El 1\n` | 0,326 | 0,156 | 0,169 | 1,152 |
| `On 1 ` | 0,235 | 0,063 | 0,064 | 0,449 |
| `Am 1 schrieb ` | 0,159 | 0,053 | 0,053 | 0,341 |
| `Este mensaje ` | 0,144 | 0,048 | 0,048 | 0,299 |
| `Enviado desde mi iPhone ` | 0,324 | 0,062 | 0,062 | 0,344 |
| `-----Mensaje original-----\n` | 0,173 | 0,064 | 0,064 | 0,197 |
| 76 `A` y tres saltos | 0,119 | 0,037 | 0,037 | 0,303 |
| `system` | 0,100 | 0,033 | 0,034 | 0,221 |
| `\n syst` | 0,251 | 0,080 | 0,081 | 0,436 |
| `Le 1, a écrit :\n` | 0,268 | 0,117 | 0,126 | 0,623 |
| `<style` | 0,139 | 0,051 | 0,054 | 0,246 |
| `<script>` | 0,060 | 0,044 | 0,045 | 0,268 |
| `<br><style>` | 0,034 | 0,037 | 0,039 | 0,318 |

## Qué ha cambiado y por qué

Antes S1 y S4 cortaban en la primera marca y tiraban todo lo que seguía.

- **Citas con `>` (S1).** Se quitan esas líneas y su «El … escribió:», y se conserva lo escrito
  debajo o en medio.
- **Citas sin `>`, como las de Outlook (S1).** No se distinguen de lo nuevo: se corta ahí y se avisa
  con `cita_sin_marcar`. Se reconocen en español, inglés, francés, alemán e italiano. Una cabecera
  `De:` necesita al menos dos de fecha, destinatario y asunto; un `_____` suelto ya no corta.
- **Reenvíos (S1).** Sin comentario encima, o con uno de menos de 30 caracteres, se conserva el
  reenvío, sin el hilo anterior que arrastre.
  Con uno más largo, el de Gmail se corta y se avisa con `reenvio`.
- **Firmas y avisos legales (S4).** La firma del móvil exige un dispositivo conocido y se quita solo
  esa frase. El aviso legal exige vocabulario legal. `--` corta solo si es único y le siguen un
  nombre y líneas cortas sin frases.
- **Campo `cortes`.** `{"caracteres": N, "tipos": {tipo: n}}`, sin texto del correo.
  `leer_mailapp.py` lo devuelve sin haberlo tocado, y un test lo fija.
- **Tiempo.** Los dos patrones de S0 usan `[^\S\n]*`. También eran cuadráticos los `<` y los
  `<style`/`<script` sin cerrar (21 s con 100.000 caracteres de `<style`). Ahora son lineales y un
  test comprueba que el resultado de `<style`/`<script` es el mismo que con el patrón anterior.
- **Orden.** No cambia: S0 mira el texto entero antes de cortar y otra vez al final.

Dos piezas que quizá extrañen al leer el código:

- **S1 y S4 se repiten hasta que el texto no cambia (máximo 5 veces).** `clasificadores._estado`
  vuelve a sanear el extracto y para el lote con `extracto_no_sanitizado` si no sale idéntico.
- **Un texto que acaba en ` [truncado]` no vuelve a pasar por los cortes**, porque el recorte pudo
  partir una marca. Si un remitente escribe eso al final, solo consigue que no se le quiten citas ni
  firmas: S0 se aplica igual.

## Comprobaciones de «Vale si»

Desde la raíz de la copia, con `EMAIL_TRIAGE_HOME` apuntando a una carpeta temporal.

| Comprobación | Orden | Resultado |
|---|---|---|
| Tests del paquete | `../venv/bin/python -m unittest tests.test_saneado_cortes` | 39 tests, `OK` |
| Suite con 3.13 | `../venv/bin/python -m unittest discover -s tests -t .` | `Ran 1624 tests in 182.132s`, `OK (skipped=3)` |
| Suite con 3.12 | `../venv312/bin/python -m unittest discover -s tests -t .` | `Ran 1624 tests in 150.120s`, `OK (skipped=3)` |
| Suite con 3.9 | `../venv39/bin/python -m unittest discover -s tests -t .` | `Ran 1624 tests in 123.051s`, `OK (skipped=3)` |
| Huella de los 132 correos (3.13, 3.12 y 3.9) | `python /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py` | `132 correos · huella fbf2b22f12dc2a2c434d` |
| Catálogos (3.13, 3.12 y 3.9) | `python scripts/i18n_validar.py` | `OK: catálogos válidos` |

Detalle de los 18 casos:

- **`PERDIDOS`:** los 12 conservan su palabra. Diez no sufren ningún corte; el 5 (73 caracteres) y
  el 12 (65) avisan con `cita_marcada`.
- **`NO_CORTADAS`:** ninguno deja pasar el texto antiguo. Cinco avisan con `cita_sin_marcar` y el 5
  con `firma_movil`.

Además:

- **Fuzz de totalidad del CI** (copiado de `tests.yml`, 20.000 vueltas): `OK` con 3.13, 3.12 y 3.9.
- **Segunda pasada:** 60.000 saneados de correos aleatorios con las semillas 211, 503 y 977, y 0
  cambian al volver a sanearlos. Los trozos incluyen ya atribuciones partidas, «FYI» y `<SCRİPT>`.

**Los tests fallaban antes del arreglo.** Los de la primera ronda, sobre `main`; los de la revisión,
sobre la primera entrega (47 fallos contando subcasos, dos de ellos de tiempo); los de D10 a
D13, sobre `48b23eb` (19 fallos y 3 errores). En `main` no vi
terminar `test_cien_mil_caracteres_hostiles`: lo corté tras varios minutos.

## Tests existentes tocados

Ningún test. Solo se regenera `tests/i18n/linea_base.json`, en su propio commit.

La primera versión de la línea de `SKILL.md` hacía fallar
`test_es_yaml_en_disco_coincide_con_la_extraccion`: desplazaba 45 números de línea de
`i18n/es.yaml`. La frase va ahora dentro de una línea existente, delante de la tabla de etiquetas,
y no hace falta regenerar el catálogo.

## Qué no ha salido o queda fuera

- **Avisos legales solo en español e inglés.** En otros idiomas se conservan enteros.
- **Los evaluadores externos no reciben `cortes`**: `clasificadores.preparar` solo les pasa `estado`.
- **D7**, por decisión tuya: un correo que acaba en ` [truncado]` no pasa por los cortes.
- **El test de 100.000 caracteres mide tiempo de reloj.** Con los tres intentos es menos frágil, pero
  un CI saturado todo el rato aún podría hacerlo fallar.
- **D12 tiene un coste pequeño.** «El 18 vence el plazo,» seguido de «Eva escribió:» se toma por una
  sola atribución y se quita. Si la primera línea acaba en punto, se conserva.

## Dudas para el mantenedor

1. **Una o dos líneas con `>` sin «escribió:» se conservan**, porque pueden ser una lista. El coste es
   que también pasa al modelo una pregunta antigua citada así. ¿Vale?
2. **Reenvío de Gmail con un comentario mínimo («FYI»).** Ahora se conserva, sin el hilo que arrastre; antes quedaba
   `[cuerpo no legible]`. El límite son los 30 caracteres de S5. ¿Lo confirmas?
3. **Gmail y Apple Mail se tratan distinto.** El reenvío de Apple Mail con comentario no se corta.
   En español ya era así; en inglés antes sí se cortaba, por la línea `From:`.
4. **`--` seguido de un nombre y una frase sin punto final aún se toma por firma.** Se avisa con
   `firma`, pero la frase se pierde.
5. **`SKILL.md` no dice cuánto es «buena parte»** de `longitud_original`. No he fijado un umbral
   porque esa decisión es tuya.
