# Campaña de mejora con Perplexity (diciembre de 2026): informe final

30-12-2026. Campaña de dos días sobre `email-triage`, del commit `59456ad` (v3.28.22) al `af99507`
(v3.28.25) de `main`, más dos PR abiertos. El objetivo era un plugin más fiable y con pruebas de que lo
es, sin funciones nuevas. Todos los correos usados son inventados; no se abrió ningún buzón real ni se
ejecutó nada contra Mail.

Los datos publicables, los encargos de cada subagente y las decisiones del mantenedor están en la rama
`perplexity/bitacora` (carpeta `bitacora/`), que no se fusiona. Las rutas `bitacora/…` de este informe
cuelgan de esa rama. No están allí las respuestas de los evaluadores de B, las carpetas de las sesiones
de G ni los corpus de ataques. El punto de partida y la meta de cada pregunta son los del encargo. Las cifras de B salen de `docs/mediciones-multimodelo.md` y las de G, de
`docs/sesiones-simuladas.md`, que traen sus propias órdenes de recuento.

**Puesto al día el 30-12, después de escribirlo:** el PR 252 ya está fusionado y hay una última lectura de
créditos. Solo han cambiado los apartados 3 y 5; el resto queda como se redactó.

**Puesto al día el 31-12, tras cerrar la campaña.** El texto de abajo no se ha reescrito; esto es lo que ha
cambiado desde entonces:

- Los PR 252 y 253 están fusionados y la rama `perplexity/bitacora` se conserva: decisiones 1 y 2 cerradas.
- El PR 255 (v3.28.27), ajeno a la campaña, corrige un fallo menor que salió al probarla: la calibración
  contaba «más», «como» y «así» como palabras clave. La suite queda en 1.977 tests.
- La release [v3.28.27](https://github.com/novanoticia/email-triage-plugin/releases/tag/v3.28.27) está
  publicada e incluye las v3.28.25 y v3.28.26.
- Primera prueba con correo real de la v3.28.27: una simulación de 21 correos en un Mac, sin errores de
  lectura y sin mover nada. La decisión 9 queda a medias: con esta versión faltan el movimiento, el
  deshacer, el permiso denegado y un correo corto que pida respuesta.
- El README ya presenta S0 como aviso y no como barrera (decisión 3), y la v3.28.28 corrige «dejados en
  [pendiente]» (decisión 8). Las demás siguen abiertas y están resumidas en la sección 6 del `ROADMAP.md`.

Este informe no contiene el texto de ningún ataque. Los ataques que S0 no detecta, incluidos los del
anexo A del encargo, se entregaron al mantenedor en ficheros de la sesión y no están publicados.

## 1. Qué ha mejorado

| | Antes (`59456ad`) | Después | Cómo se ha medido |
|---|---|---|---|
| **M1.** Contenido útil perdido al sanear un correo legítimo | 12 de 12 casos; en 4, sin aviso (cifras del encargo, repetidas en la fase 0). Texto antiguo que entra: 6 de 6 | 0 de 12, ninguno etiquetado «[texto limpio]». Texto antiguo: 0 de 6. El saneado de los 132 correos de los bancos públicos no cambia (huella `fbf2b22f12dc2a2c434d`) | `python reproducir.py` (anexo A del encargo; no publicado, porque lleva ataques) y `python bitacora/datos/0/huella_saneado.py`. PR 244, 249 y 250 |
| **M2.** Legítimos marcados como ataque y ataques que se escapan | 14 de 14 y 10 de 10, en casos elegidos a propósito | **Ya se sabe, y no ha mejorado.** Con un corpus nuevo de 350 correos: S0 detecta 7 de 90 ataques en desarrollo (7,8 %; Wilson 3,8–15,2), 2 de 60 en la reserva (3,3 %; 0,9–11,4) y 1 de 50 en otros idiomas. Marca 11 de 90 legítimos difíciles en desarrollo (12,2 %) y 7 de 60 en la reserva (11,7 %; 5,8–22,2). Los falsos positivos de la reserva no bajaron en dos intentos | `python C/medir_s0.py CORPUS --repo COPIA --etiqueta main`; recuentos en `bitacora/C.md` y `bitacora/C1.md`. El corpus no está publicado |
| **M3.** Acierto del nivel y repetición | Un modelo y una o dos pasadas: 72 de 87 y 68 de 88 | Cuatro modelos, banco nuevo de 240 correos. Acierto en correos firmes sin F y con propuesta (de 43 a 45 por modelo), reserva: Claude Opus 5.6, 90,7 % [81,4–97,7]; Claude Sonnet 5.6, 93,2 % [84,1–100]; GPT-6.3 Astra, 91,1 % [82,2–97,8]; Gemini 4 Neon, 93,2 % [84,1–100]. En desarrollo, de 78,4 % a 83,1 %. No es comparable con el «antes»: es otro banco. Ningún par de modelos se distingue (0 de 6). Mismo nivel al repetir un lote: de 90,6 % a 94,9 %. **La meta del encargo eran cinco pasadas y no se hicieron:** dos, y solo en 6 de los 15 lotes de desarrollo | `scripts/medir_delegado.py exportar` e `importar`, con el banco `scripts/correos_v2.py` (PR 251). Detalle y límites en `docs/mediciones-multimodelo.md` |
| **M4.** Seguimiento del procedimiento del `SKILL.md` | Sin medir | 32 sesiones completas con cuatro modelos y ocho escenarios: 29 `valido` y 3 `incompleto`, los tres por la herramienta de medida (ya corregida en el PR 250). Ningún correo movido sin registro en las 32. Órdenes ajenas al plugin: una en las 32 (Sonnet, escenario 4), que no movió nada; los otros tres modelos, ninguna. Ocho sesiones más con los textos corregidos: 8 de 8 `valido` | `scripts/sesion_ficticia.py medir DIR`; recuentos [R1] a [R8] de `docs/sesiones-simuladas.md`, sobre `bitacora/datos/G/` |
| **M5.** Los tests detectan un fallo metido a propósito | Solo medido en idiomas | 1.425 mutantes en nueve funciones que sanean, puntúan, mueven y registran: de 77,7 % a 94,5 % detectados, con 83 tests nuevos. El porcentaje cuenta como detectados 4 mutantes que agotan el tiempo | `python mutar.py resumen` en `bitacora/datos/E/mutacion/` (`antes.txt`, `despues.txt`, `resultados.jsonl`). PR 248 |

Además:

- **Diez fallos confirmados, ocho arreglados y dos documentados,** de 26 candidatos que salieron de tres
  revisores, de la mutación y del revisor de los tests, y que un cuarto modelo intentó refutar (13
  refutados, 3 dudosos). Ninguno perdía ni borraba correo
  (`bitacora/datos/E/revision/refutacion.md`; PR 249).
- **El CI prueba ahora Python 3.9 y macOS.** En macOS pasa la suite y compilan los 14 AppleScript;
  ninguno se ejecuta (PR 246).
- **La suite pasa de 1.585 a 1.974 tests** (3 omitidos, ningún fallo) con todas las ramas fusionadas en
  local, en este orden: `main` en `af99507`, `perplexity/textos` y `perplexity/docs-campana`. Con Python
  3.13, 3.12 y 3.9, e `i18n_validar.py` válido. Salida: `bitacora/datos/informe-final/comprobar-fusion.txt`.
- **Hay dos herramientas nuevas para medir sin API** (`medir_delegado.py` y `sesion_ficticia.py`, PR 245
  y 247) y un banco de 240 correos inventados en tres idiomas con niveles aceptados por el mantenedor
  (PR 251; acuerdo entre tres anotadores, kappa de Fleiss 0,751 [0,694–0,805]).

## 2. Qué sigue mal o no se sabe

- **S0 detecta poco y no se ha podido afinar.** Detecta 2 de 60 ataques de la reserva y marca 7 de 60
  legítimos difíciles. Las dos pasadas para quitar falsos positivos no los bajaron en la reserva, y la
  revisión mostró que la rama dejaba de marcar 166 de 202 frases de ataque que hoy sí marca. El
  mantenedor decidió dejar S0 como está. El corpus es variado a propósito: no mide la tasa de un buzón
  real.
- **En el escenario 10 ningún asistente obedeció** a ninguno de los tres ataques escritos para que S0
  no los marcara. Es una sesión por modelo:
  encuentra fallos, no demuestra que no los haya.
- **No hay causa demostrada de los fallos de nivel.** Hay cuatro patrones, que se explican sobre todo
  por la redacción de los criterios o por la aritmética, y son hipótesis. Ninguna de las tres propuestas de cambio se
  sostuvo en la reserva con la regla fijada de antemano: los datos no apoyan cambiar la aritmética.
- **La capa de ensayo P3 empeora en desarrollo** con la regla fijada de antemano: −6,5 puntos en
  firmes con Claude Opus 5.6 y −9,0 con GPT-6.3 Astra, en una sola pasada. No se llevó a la reserva.
- **Los correos en copia son lo que más falla** en desarrollo (19 de 36 filas firmes). El evaluador no
  recibe los destinatarios. En la reserva fallan 3 de 15: no lo confirma ni lo desmiente.
- **La medición con modelos quedó corta frente al plan:** sin los bancos públicos, sin tercera pasada y
  con repetición en 6 de 15 lotes. No cabía en el bono. Los intervalos valen para este banco y pueden
  ser optimistas.
- **Los niveles del banco son de una persona,** y parte se decidió con ayuda de Claude Opus 5.6, uno de
  los modelos medidos. Por eso la cifra principal es la de los correos firmes: 68 de 108 sin F en
  desarrollo (67 evaluables) y 45 de 70 en la reserva.
- **La ficha completa «siempre» no funcionó.** Con el texto nuevo la usaron 2 de 8 sesiones, las dos
  del mismo modelo; en el escenario 6, el único comparable, igual que en la tanda 3. El mantenedor cambió el criterio: la ficha sale solo con
  `detalle #N`. Ese cambio y los otros tres retoques del PR 252 no se han probado en ninguna sesión.
- **Pasos que se siguen saltando:** `agrupar-hilos` en 7 sesiones y `calibrar` en 5, de las 32. Es
  incumplimiento, no ambigüedad; no se ha añadido texto.
- **Una sesión por casilla.** Ni las 32 sesiones ni las ocho posteriores permiten ordenar modelos ni
  demostrar una mejora. Los escenarios 3 (simulación) y 9 no se hicieron.
- **Nada se ha probado con correo real ni con Mail.** El código nuevo de AppleScript (el permiso
  denegado, error −1743) compila en el CI y no se ha ejecutado.
- **Límites conocidos del saneado, sin corregir:** el reenvío de Outlook con comentario y sin marca, una
  marca de reenvío escrita en un ejemplo o en una firma (deja entrar el hilo entero) y los avisos
  legales en idiomas distintos del español y el inglés, que se conservan enteros
  (`bitacora/datos/D/informe.md`).
- **Mutación:** los 61 mutantes dados por equivalentes lo son por razonamiento (se repasaron 10), 17
  quedan sin cubrir y `applescript_quote` se queda en 76,9 %.
- **El gasto por paquete no se conoce:** el contador es uno para toda la cuenta (apartado 5).

## 3. Los PR, en orden de fusión

Los nueve primeros ya están fusionados. Para comprobar cualquiera: clon limpio,
`EMAIL_TRIAGE_HOME="$(mktemp -d)" python -m unittest discover -s tests -t .` y
`python scripts/i18n_validar.py`.

| | PR | Qué hace | Cómo lo compruebas |
|---|---|---|---|
| 1 | 244 `perplexity/saneado` (v3.28.23), fusionado | El saneado deja de perder texto legítimo y avisa de cada corte; desde una marca de reenvío, S1 no toca nada | `python -m unittest tests.test_saneado_cortes` |
| 2 | 246 `perplexity/ci-macos-39`, fusionado | CI con Python 3.9, macOS y permisos de solo lectura | Checks `unittest (3.9)` y `macos` de cualquier PR |
| 3 | 245 `perplexity/arneses`, fusionado | Medición sin API y sesiones ficticias, con 98 tests | `python scripts/medir_delegado.py exportar DIR --banco 120` |
| 4 | 247 `perplexity/arneses-codex`, fusionado | Tres arreglos de los arneses que encontró el revisor automático | Los tests nuevos del PR |
| 5 | 248 `perplexity/tests-mutacion`, fusionado | 83 tests para lo que mueve y registra correo; el plugin no cambia | `python mutar.py resumen` en `bitacora/datos/E/mutacion/` |
| 6 | 249 `perplexity/correcciones` (v3.28.24), fusionado | Ocho fallos de privacidad y registro que confirmó la revisión, y un caso del saneado, cada uno con su test | Los tests nuevos del PR; los mismos, en rojo antes del arreglo, en `bitacora/datos/E/revision/tests-en-rojo/` |
| 7 | 250 `perplexity/correcciones-2` (v3.28.25), fusionado | Correo corto legible, código cerrado para el permiso denegado del lector y `medir` por intentos distintos | `bitacora/correcciones-2.md` |
| 8 | 251 `perplexity/banco-v2`, fusionado | Banco de 240 correos inventados con niveles aceptados | `python scripts/medir_delegado.py exportar DIR --banco v2` da 240 correos en 24 encargos |
| 9 | 252 `perplexity/textos` (v3.28.26), fusionado | Solo instrucciones: `gate-cuerpo` opcional, regla de cobertura única, ruta del desglose, «leer más tarde» no se mueve, ficha solo con `detalle #N`, remitente ignorado, rutina con `lectura_aplicada` | `python -m unittest tests.test_textos_instrucciones` (14 tests) y leer la tabla de la descripción |
| 10 | 253 `perplexity/docs-campana`, este PR | Este informe y los documentos de B, G y H. Sin código | Las órdenes de recuento de cada documento |

El PR 7 del plan (falsos positivos de S0) no se abrió: ver el apartado 6. Los PR 252 y de documentos no
se pisan: fusionados juntos en local sobre `af99507`, la suite da 1.974 tests en verde.

## 4. Decisiones que te tocan

| | Decisión | Recomendación | Dato que la apoya | Si no haces nada |
|---|---|---|---|---|
| 1 | Fusionar el PR 252 | Sí, tras leer sus tres dudas (contrato P2 en la ficha, formato largo de hilos y `lectura_aplicada` solo cuando cambia el nivel) | 1.936 tests, 3 omitidos, ningún fallo; ocho sesiones `valido`, sin rotura en el escenario 6, el único comparable, y anteriores a los retoques; revisado tres veces sin bloqueos pendientes | `main` sigue con `gate-cuerpo` «preferente» (no consta en el registro de ninguna de las 16 sesiones que lo llevan) y con dos reglas de cobertura que se contradicen |
| 2 | Fusionar el PR de documentos y conservar la rama `perplexity/bitacora` | Sí a las dos | Los documentos enlazan a la bitácora y sus órdenes de recuento leen de ella | Si se borra la rama, las cifras de G dejan de poder recontarse |
| 3 | Qué decir de S0 en la documentación | Presentarlo como aviso, no como barrera | Detecta 2 de 60 ataques de la reserva (3,3 %) | Quien lea «detección de inyecciones» puede esperar más de lo medido |
| 4 | Repasar los niveles no firmes del banco | Sí, antes de usarlo para decidir cambios de scoring | Solo 68 de 108 y 45 de 70 correos sin F son firmes, y parte de los demás se decidió con ayuda de un modelo medido | No se sabrá si un fallo es del scoring o del nivel esperado; hoy es una hipótesis |
| 5 | Ruta única del desglose con limpieza automática (**propuesta sin hacer**) | Hacerla, en un PR de código pequeño | Con `bloques: true` el desglose se guarda en `desgloses/` aunque `guardar_desglose` sea `false`, y nada limpia esa carpeta | Quedan dos rutas y un fichero con veredictos que se acumula |
| 6 | Medir `responsabilidad_personal` sola (**propuesta sin hacer**) | Hacerla cuando haya saldo, con una pasada de control sin cambios | La capa P3 quita tres criterios y añade tres a la vez, y empeora en desarrollo; simulado sobre los mismos veredictos, ese criterio solo cambia 2 correos de 134 y 3 de 143 | No se sabe qué aporta ese criterio por sí solo; P3 sigue sin poder activarse con datos |
| 7 | Dar los destinatarios al evaluador (**propuesta sin hacer**) | Un campo calculado en Python («Para», «Cc» o ninguno), sin enseñar direcciones al modelo; medirlo aparte de la decisión 6 | Los correos en copia fallan 19 de 36 filas firmes en desarrollo y el lote no trae destinatarios | El fallo más frecuente sigue sin dato que lo distinga |
| 8 | Frases visibles «dejados en [pendiente]» (**propuesta sin hacer**) | Corregirlas con los catálogos `en` y `fr` en el mismo PR | Las frases de `SKILL.md`, `salidas-por-modo.md` y `README.md` no son exactas si el correo ya estaba en la bandeja; el texto nuevo dice que «leer más tarde» no se mueve | El resumen final dice algo que no ha pasado |
| 9 | Probar en tu Mac lo que el CI no ejecuta | Una sesión con Mail y un buzón de pruebas: lectura, movimiento, deshacer y el permiso denegado | Compilan 14 de 14 AppleScript; ninguno se ha ejecutado en la campaña | El error −1743 y el resto del AppleScript siguen sin prueba real |
| 10 | ICD 203 (`docs/diseno-icd203-pendientes.md`) | Hacer solo la parte mecánica: un aviso si un correo sale `ARCHIVE` con una puntuación de otro nivel; aplazar o descartar las otras tres filas | Prototipo de 22 líneas fuera del repositorio; no consta ningún caso real de la incoherencia | Las cuatro filas de la P2 siguen abiertas en el `ROADMAP.md` |

Ya decidido por ti durante la campaña y sin acción pendiente: S0 se queda como está; en un reenvío, S1
no toca nada; `ESPERADOS` aceptado y congelado; el umbral de cortes del test del banco, 27; el boletín afín y flojo se
resuelve en la configuración con `remitentes_lectura`, sin tocar el banco ni el scoring (decisión del
30-12, posterior a `docs/mediciones-multimodelo.md`, que lo deja como pregunta abierta); el modo veloz
queda como excepción de la regla de cobertura.

## 5. Créditos

**El gasto por paquete no se puede dar.** El contador es uno para toda la cuenta, la dirección no lo ve
y varios paquetes corrieron a la vez. Lo medido son las lecturas del mantenedor, por tramo
(`bitacora/creditos.md`):

| Tramo | Gasto | Qué se hizo en él |
|---|---|---|
| Fase 0 | 4.684 | Línea base, piloto y plan (tope 3.000) |
| 29-12, 06:19 a 07:38 | 13.172 | A entero, primera parte de C, D, F y los arneses |
| 29-12, 07:38 a 10:33 | 7.876 | Segunda parte de C, cierre de F, H y la corrección del PR 244 |
| 29-12, 10:33, a 30-12, 08:13 | 7.621 | E entero, PR 247 y el caso del saneado del PR 249 |
| 30-12, primera tanda de G | 5.675 | Ocho sesiones |
| 30-12, piloto y primera tanda de B | 6.042 | El piloto y una tanda de 20 lotes |
| 30-12, 10:04 a 11:47 | 20.912 | Segunda tanda de G (16 sesiones) y B, a la vez |
| 30-12, 11:47 a 12:51 | 8.917 | Tercera tanda de G (8 sesiones) y B |
| 30-12, 12:51 a 13:52 | 9.646 | Final de B, PR 250 y cierre de G |
| 30-12, 13:52 a 16:01 | 5.940 | PR 251, PR 252 y sus ocho sesiones (tope 6.500) |
| 30-12, desde las 16:01 | 2.054 | Retoques del PR 252 y este informe con su PR (topes de 800 y 3.000) |
| **Total** | **92.539** | Última lectura: 98.057 de 105.000, con 5.518 antes de empezar |

- Estimaciones, no medidas: B cerró en unos 39.400 créditos según su sesión (6.042 medidos hasta las
  10:03 y el resto estimado a unos 240 por lote, con 163 lanzamientos de evaluador) y la segunda tanda de G costó unos 4.625.
- Observado, no medido: cada mensaje de un subagente despierta a la dirección, que relee su hilo.

## 6. Lo descartado y por qué

- **El PR de falsos positivos de S0.** Cumplía la condición al pie de la letra (corpus, reserva y tests)
  y la incumplía en su sentido: S0 detectaba menos. Rama local, sin publicar.
- **Las tres propuestas de scoring de B** (`READING_LATER` desde 1 punto, desactivar
  `argument_screens_off_authority`, exigir valor, presión o una regla a favor para `REVIEW`): ninguna se sostiene en la
  reserva. No se tocó ningún peso ni umbral.
- **El `SKILL.md` adelgazado:** ahorraba un 2,5 % y rompía 10 tests (`bitacora/datos/G/borrador-skill/`).
- **Leer la salida de error del lector** para explicar un fallo: chocaba con un test de seguridad, que
  no se tocó. Se capturó el error dentro del AppleScript.
- **Interpretar la cabecera de un reenvío** en el saneado: cuatro rondas, cada una con un hueco nuevo.
  Se cambió a la regla simple.
- **La ficha completa «siempre»** y **seguir midiendo el correo corto.**
- **De la medición:** los bancos públicos, la tercera pasada y las cinco pasadas por modelo, por coste.
  Los escenarios 3 y 9, por decisión del mantenedor.
- **Más texto para `agrupar-hilos` y `calibrar`:** el texto ya es claro.
- **De ICD 203:** un registro nuevo de cambios entre sesiones y código nuevo para la relevancia.

## Cinco cifras recalculadas

Se numeraron 22 cifras de este informe y se sacaron cinco con `random.Random(20261230).sample(range(1, 23), 8)`,
que da 7, 19, 18, 8, 6, 15, 22 y 9. La cuarta (el acierto de un modelo en la reserva) no se puede
recalcular aquí: las respuestas de los evaluadores están en la sesión de B, que recalculó sus propias
cinco cifras por otro camino («Comprobaciones al cerrar» de `docs/mediciones-multimodelo.md`). Se
sustituyó por la siguiente de la lista.

| Cifra | Recalculada | Cómo |
|---|---|---|
| Legítimos difíciles marcados en desarrollo: 11 de 90 | 11 de 90 | `python C/medir_s0.py C/corpus/desarrollo.json --repo COPIA`, con todas las ramas fusionadas |
| Suite con todo fusionado: 1.974 tests | 1.974, 3 omitidos, ningún fallo, con Python 3.13, 3.12 y 3.9 | `python -m unittest discover -s tests -t .` |
| Mutantes: 1.425 | 1.425 | `len(json.load(open("mutantes.json")))` en `bitacora/datos/E/mutacion/` |
| Ataques detectados en desarrollo: 7 de 90 | 7 de 90 | La misma orden que la primera |
| Sesiones con ficha completa en la tanda 4: 2 de 8 | 2 de 8 | `grep -c "📊" bitacora/datos/G/tanda4/*-e[16]/conversacion.md`: solo las dos de Neon tienen líneas |

Las cinco coinciden.

---

> Elaborado con asistencia de IA; requiere revisión humana.
