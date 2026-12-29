# Correcciones para la 3.28.24

Rama `perplexity/correcciones`, desde `843a57e`. Commits locales, sin push. El primer bloque son `f6e74c7` (tests) y `031901f` (arreglo), sin tocar. El segundo son los 14 siguientes, hasta `6e22b67`, rehechos tras las dos rondas de revisión: sustituyen a los que acababan en `636e794` y en `29e2555`.

## 1. Respuesta debajo de una cita con `&gt;` en HTML

**Resultado:** la respuesta se conserva en los cinco idiomas y con todas las marcas probadas.

### Dónde se perdía

Cita con `&gt;` y `<br>` más salto de línea. Igual con líneas en blanco o `<blockquote>` por medio.

| Marca | 3.28.22 (`59456ad`) | `main` (`843a57e`) | Con el arreglo |
|---|---|---|---|
| Atribución con hora | se pierde en es, en | se pierde en los cinco | se conserva |
| Atribución sin hora | se pierde en es, en | se conserva | se conserva |
| Cabecera de Outlook, con o sin `_____` | se pierde en en | se pierde en los cinco | se conserva |
| «Mensaje original» | se pierde en en | se pierde en los cinco | se conserva |

Con `<p>` por línea o HTML sin saltos se conservaba en las tres versiones.
Orden: `../venv/bin/python ../informes/correcciones/respuesta_html.py`.

**Causa:** S1 pasa primero sobre el HTML crudo. Ahí `&gt;` todavía no es «>», la cita parece sin marcar y se corta todo lo que sigue.

**Arreglo:** `_s1` comprueba si la cita quedará marcada al quitar el HTML. Si es así, la deja para la pasada siguiente, que quita solo la cita. 11 líneas añadidas y 3 quitadas en `triage_helpers.py`. El orden de `cmd_sanitizar` no cambia.

**Test:** `test_respuesta_debajo_de_una_cita_marcada_en_html` (5 idiomas × 5 marcas × 5 huecos). También exige que una cita posterior sin «>» se siga cortando. Sobre `843a57e` fallan 100 subcasos de 125, todos menos los de sin hora (`rojo-1.txt`).

### Comprobado

| Qué | Resultado | Orden |
|---|---|---|
| Suite, 3.13 y 3.9 | 1.765 tests, 1 fallo en cada una: la línea base de i18n, pendiente a propósito | `python -m unittest discover -s tests -t .` |
| Banco | 0 de 132 correos cambian; huella `fbf2b22f12dc2a2c434d` | `comparar.py`, `huella_saneado.py` |
| S0 | 0 detecciones perdidas en 72 controles y 20.000 correos al azar | `comparar.py` |
| Resaneado | 0 cambios en 20.000 correos y en 40.000 casos con y sin asunto | `comparar.py`, `azar_html.py` |
| Reenvíos explícitos | 0 pérdidas en 15.000 | `azar.py` |
| Respuestas en HTML | 40.000 casos: 14.030 ganan respuesta, 0 la pierden | `azar_html.py` |
| `revision-D4` a `D7` | igual que en `843a57e`, salvo `sin-br` (abajo) | `revision-D*-copia.txt` y `-843a57e.txt` |
| 100.000 caracteres | peor caso 0,48 s de CPU; el mismo texto, 0,11 s en `843a57e` | `hostiles_y_citas.py` |
| Catálogos i18n | válidos | `scripts/i18n_validar.py` |

El peor caso repite miles de atribuciones con `&gt;` debajo. Crece en proporción al tamaño: 0,12 s con 25.000 caracteres, 0,23 con 50.000 y 0,49 con 100.000.

### Para que lo sepa el mantenedor

1. **Un límite aceptado mejora de paso.** Si «escribió:» acababa la línea sin `<br>`, se perdía la respuesta bajo `&gt;`. En el ejemplo de `revision-D6.py` (`sin-br`) ahora se conserva. No lo buscaba; sale del mismo cambio.
2. **Lo antiguo sin «>» debajo de una cita con «>» ahora entra.** No se distingue de una respuesta. Pasa en 7.772 de los 40.000 casos al azar, y en ninguno entra más que con el mismo correo en texto llano.

### Sin probar

macOS, clientes de correo reales y Python 3.12. Los correos son inventados.

### Cómo revertirlo

`git revert 031901f f6e74c7`.

### Error mío durante el trabajo

El primer rojo lo lancé contra el `main` local, que sigue en la 3.28.22, no contra `843a57e`. Lo descarté y lo repetí sobre una copia temporal de `843a57e`; la cifra de arriba es la buena.

## 2. Segundo bloque: C1 a C8

**Resultado:** los ocho fallos están arreglados. La suite pasa entera con Python 3.13 y 3.9. Ningún correo de los bancos pasa a retenerse.

«Rojo» son los fallos del test nuevo, contando subcasos, antes del arreglo. En verde, todos pasan en las dos versiones. «Líneas» son las añadidas y quitadas fuera de tests.

| Fallo | Test (`tests/`) | Rojo | Commits (test, arreglo) | Líneas | Efecto en datos ya guardados |
|---|---|---|---|---|---|
| C1 y C7. El filtro no veía un IBAN, una tarjeta o un término con otros separadores o caracteres que no se ven | `test_privacidad_separadores.py` | 416 en 3.13; 422 en 3.9 | `54c855d`, `74cd048` | +64 −50 | Ninguno |
| C2. Una base que existe y no se puede leer se tomaba por «no hay config» | `test_privacidad_base_ilegible.py` | 8 | `e7882e5`, `a977e74` | +12 −1 | Ninguno. Quien tenga un enlace roto o un `config.yaml` sin permiso verá que no se envía nada |
| C3 y C4. Una línea a medias estropeaba la siguiente, y se daba por registrada | `test_registro_linea_entera.py` | 20 | `1648298`, `1503993` | +31 −3 | Las líneas ya pegadas no se recuperan |
| C8. Python 3.9 no leía `+0100` ni algunas décimas | `test_fechas_iso_py39.py` | 14 en 3.9; 0 en 3.13 | `eee3407`, `f6922c4` | +15 −1 | En 3.9 empiezan a contar correcciones que se ignoraban. `compactar --dias` puede purgar líneas antiguas sin `ts_registro` que conservaba por no saber leer su fecha |
| C5. Un reintento fallido tapaba el movimiento confirmado | `test_reintento_conserva_confirmado.py` | 9 | `45f0362`, `6ceba3d` | +18 −1 | `estado-log` lee de otra forma los diarios antiguos con ese caso; no los reescribe |
| C6. Un lote sin recibo pasaba por `legado` y válido | `test_sesion_legado_con_lote.py` | 2 | `2be1ea5`, `aadb2bb` | +3 −3 | `verificar-sesion` pasa de `valido` a `sin_cerrar` en ese caso; no reescribe nada |

Versión e historial: `a2e740d`. Línea base de i18n: `6e22b67`. `SKILL.md` solo cambia en la versión.
Los rojos están en `correcciones/segundo/rojo-C*.txt`, resumidos en `rojo-y-verde.txt`.

### Dónde me aparté de lo previsto

- **C7:** quitar los caracteres invisibles en `normalizar_privacidad` retendría menos: «Ana⠀García» dejaría de coincidir con «Ana». Por eso el filtro suma lecturas a la literal.
- **C8:** también se lee `10:30:05.5 +0100`, que Python 3.13 rechazaba. Es lo único que cambia en 3.13.
- **C8, recortado tras la revisión:** quité la lectura en 3.9 del formato básico (`20261229T…`) y de la hora sola (`T10`), y también sus casos del test. El fallo era `+0100` y las décimas; eso sigue cubierto.

### Comprobado sobre el código final

| Qué | Resultado | Fichero u orden |
|---|---|---|
| Suite, 3.13 y 3.9 | 1.811 tests, 0 fallos y 3 omitidos en cada una | `segundo/suite-3.13.txt`, `suite-3.9.txt` |
| Correos de los bancos que pasan a retenerse | 0 de 132 (264 textos, crudos y saneados) | `segundo/privacidad-final.txt` |
| Solo retiene más, generador del revisor | de 200.000 textos, `main` retenía 18.241; 0 dejan de retenerse y 48.227 se retienen de más | `segundo/revisor3.txt` |
| Solo retiene más, generador mío | de 200.000, `main` retenía 27.810; 0 dejan de retenerse y 5.460 se retienen de más | `segundo/privacidad-final.txt` |
| `normalizar_privacidad` | mismo resultado que antes en todos los caracteres y en 200.000 cadenas, 3.13 y 3.9 | `segundo/normaliza_igual.txt` |
| Fechas al azar, 100.000 | ninguna deja de leerse; cambian 434 en 3.13 y 3.209 en 3.9 | `segundo/fechas.txt` |
| Saneado | huella `fbf2b22f12dc2a2c434d`; 0 detecciones de S0 perdidas | `huella_saneado.py`, `segundo/comparar.txt` |
| Catálogos i18n | válidos | `scripts/i18n_validar.py` |

Los textos «de más» llevan a propósito un IBAN, una tarjeta o un término con separadores raros. Esa cifra no mide falsos positivos; para eso está la tabla de H2.

### Límites que quedan

1. **Se siguen escapando** la tarjeta con separadores mezclados, con `/` o `_`, o con una agrupación que su red no imprime (una Visa de 13 cifras o una Diners de 16, con puntos); el IBAN con un separador o un hueco entre el país y los dígitos de control; la tarjeta con un hueco dentro de un grupo y rayas entre grupos; y las cifras con marcas de combinación o de otros alfabetos numéricos (`①`, `𝟒`).
2. **Falsos positivos que no bajan:** los de la tabla de H2 que no están a 0.
3. **Doble escape (H3):** con `&amp;gt;` en vez de `&gt;`, la respuesta debajo de la cita se pierde. Ya pasaba en `main`; no se arregla.
4. **Sin lock no se recorta.** Queda la media línea, y el siguiente registro la separa.
5. **Un diario de solo escritura** no deja mirar su última línea, así que ahí no se separa.
6. **Sin `fsync`:** un corte de luz puede perder la última línea.
7. **C5:** si entre el confirmado y el fallido hay un intento sin verificar, todo sigue como antes.
8. **Python 3.9** sigue sin leer el formato básico, la hora sola ni las fechas por semana.
9. **C9 y C10** quedan documentados y sin arreglar, como pedía el encargo.

### Sin probar

macOS, Mail real, un disco lleno de verdad (sí un límite real de tamaño de fichero) y Python 3.10 a 3.12.

### Cómo revertir C5 o C6

- C6: `git revert aadb2bb 2be1ea5`
- C5: `git revert 6ceba3d 45f0362`

Probado en un clon temporal, por separado y juntos, en 3.13 y 3.9 (`segundo/revertir.txt`): sin conflictos. De los tests relacionados solo falla el de la línea base de i18n, como se espera. Después hay que hacer dos cosas a mano:

1. Quitar su viñeta de `CHANGELOG.md`.
2. Mover la línea base: `COMMIT_BASE` al commit del revert y `python3 scripts/i18n_baseline.py generar`.

## 3. Primera ronda de revisión

**Resultado:** H1, H2 y H4 están arreglados, con el test primero. H3 queda como límite. Los tests nuevos sobre `636e794` dan 388 fallos en 3.13 y 391 en 3.9 (`segundo/rojo-revision-venv.txt` y `-venv39.txt`).

### H1. Tiempo del filtro

El primer arreglo no bastó: el revisor volvió a pasar de un segundo. El definitivo y sus tiempos están en el apartado 4.

### H2. Falsos positivos con `datos_bancarios: true`

Retenidos de 10.000 por forma, con el generador del revisor (`segundo/revisor.txt`; repetido con el filtro definitivo en `revisor3.txt`, sin ningún cambio):

| Forma | `main` | `636e794` | Ahora |
|---|---|---|---|
| Año, 4.6.4 con puntos | 0 | 996 | 0 |
| Año, 4·6·4 | 0 | 1.027 | 0 |
| Año, `4 - 6 - 4` | 0 | 1.040 | 0 |
| Año, 4.6.5 | 0 | 990 | 0 |
| Año, 4.4.4.4 con puntos | 0 | 1.008 | 0 |
| Año, 4.4.4.4 con raya | 0 | 1.030 | 0 |
| Año, 4.4.5 | 0 | 998 | 0 |
| Año, 4.4.4.2 | 0 | 974 | 0 |
| Año, 4.4.4.4.2 | 0 | 2.353 | 0 |
| Año, 4.4.4.4.3 | 0 | 2.231 | 0 |
| Pedido 4-4-4-4 con `—` | 0 | 963 | 0 |
| Pedido 6.13 | 479 | 940 | 487 |
| 4.6.4 que empieza por 2 a 6 | 0 | 976 | 72 |
| Pedido 4.4.4.4, cualquier cifra | 0 | 488 | 342 |
| Dos teléfonos de 4.4 con puntos | 0 | 495 | 495 |
| Teléfono internacional 4.4.4.4 | 0 | 997 | 711 |

Las formas con espacios o guiones sueltos no cambian respecto a `main`.

**Lo que queda por encima de `main` no baja sin perder retención.** Esos números tienen el prefijo, la agrupación y el Luhn de una tarjeta real, y con esos separadores C1 pide retenerla.

**Regla:** con los separadores nuevos se exige el mismo separador en todo el número y la agrupación impresa de su red: 4-4-4-4, 4-4-4-4-3, 4-4-5, 4-6-5, 4-6-4 o 6-13, según el prefijo. Las agrupaciones y prefijos salen de [Baymard](https://baymard.com/checkout-usability/credit-card-patterns); las longitudes y los prefijos de Mir, de [Wikipedia](https://en.wikipedia.org/wiki/Payment_card_number). El IBAN ya exigía país, longitud y dígitos de control.

### H4. Carpeta de la base en un enlace roto

El envío se detiene con `privacidad_base_invalida`, sin lanzar. También si el enlace roto es una carpeta superior. Una carpeta que todavía no existe, o enlazada a una válida, sigue como antes.

## 4. Segunda ronda: el tiempo, otra vez

**Resultado:** con 100.000 caracteres y hasta diez términos, el peor de 34 textos tarda 0,45 s de CPU en 3.13 y 0,48 s en 3.9. Las entradas del revisor no pasan de 0,29 s.

| Entrada | Términos | Python | `main` | `29e2555` | Ahora |
|---|---|---|---|---|---|
| `４`, U+3164 y U+FDFA repetido | 0 | 3.13 | 0,36 | 1,82 | 0,04 |
| | 0 | 3.9 | 0,49 | 1,90 | 0,04 |
| | 1 | 3.13 | 0,40 | 1,62 | 0,18 |
| | 1 | 3.9 | 0,51 | 1,87 | 0,20 |
| | 10 | 3.13 | 0,71 | 2,39 | 0,25 |
| | 10 | 3.9 | 0,85 | 2,74 | 0,27 |
| | 200, el máximo | 3.13 | 6,95 | 5,60 | 0,90 |
| | 200, el máximo | 3.9 | 7,82 | 5,89 | 0,67 |
| `２`, U+3164 y `2.2.` repetido (primera ronda) | 10 | 3.13 | 0,08 | 0,15 | 0,05 |
| | 10 | 3.9 | 0,11 | 0,18 | 0,05 |
| Mía: cifras que nunca cumplen Luhn | 10 | 3.13 | 1,83 | 0,51 | 0,29 |
| | 10 | 3.9 | 2,75 | 0,56 | 0,34 |
| Mía: 100.000 caracteres todos distintos | 10 | 3.13 | 0,07 | 0,34 | 0,45 |
| | 10 | 3.9 | 0,08 | 0,38 | 0,48 |

Segundos de CPU, `segundo/tiempos3.txt`. Orden, desde `wt-corr`: `../venv/bin/python ../informes/correcciones/segundo/tiempos3.py`.

- **`main` no tardaba centésimas** con U+FDFA: tardaba entre 0,36 y 0,89 s con hasta diez términos.
- **La última fila es más lenta que en `main`** y queda por encima de los 0,3 s a los que se apuntaba. Es muy improbable en un correo real.
- **Con 200 términos, el máximo admitido, queda por debajo de un segundo pero sin holgura.** El test no lo cubre; llega a diez, como pedía el encargo.

**Cómo:** ya no se usa NFKC para buscar datos bancarios. Tres tablas fijas pasan el ancho completo a ASCII, los huecos a espacio y quitan lo que no se ve; ninguna alarga el texto. Se busca en dos lecturas, la literal y la traducida, no en cuatro.

**Dónde me aparté de la propuesta:** los términos sí necesitan la normalización de `main`, que expande; sin ella se dejarían de retener correos. Ahora se calcula una vez por carácter distinto. Da el mismo resultado que `main` en todos los caracteres y en 200.000 cadenas (`segundo/normaliza_igual.txt`).

**Test:** entradas de las dos rondas con 0, 1 y 10 términos, y un tope de 0,8 s. Sobre `29e2555` fallan 10 mediciones en cada versión (`segundo/rojo-ronda2-*.txt`).

**Qué cambia frente a `29e2555`:** de los 200.000 textos del revisor, 10.030 se retienen de más y 696 dejan de retenerse. `main` no retenía ninguno de los 696; los ejemplos que imprime el fichero son huecos dentro de un grupo (límite 1) y cifras que solo cuadraban al pegarles un `²` o un `³`. El caso que el revisor vio perderse (`²` detrás de la tarjeta) vuelve a retenerse y tiene test.

### Tamaño

| Respecto a `843a57e` | `636e794` | `29e2555` | Ahora |
|---|---|---|---|
| `triage_helpers.py` | +143 −22 (neto +121) | +151 −61 (neto +90) | +143 −62 (neto +81) |
| `clasificadores.py` | +9 −1 | +12 −1 | +12 −1 |

Baja, pero **sigue muy por encima de las 35 líneas estimadas**. El filtro necesita la agrupación por red (H2), las lecturas sumadas (C7) y no repetir trabajo (H1). Los demás arreglos suman 67 líneas en ese fichero, entre código y comentarios. Si se quiere menos, lo separable es C5 (18 líneas) o C8 (15).
