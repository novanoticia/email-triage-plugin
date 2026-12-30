# Cambios sobre el encargo

Decisiones del mantenedor posteriores al encargo. **Mandan sobre el encargo y
sobre el plan de `0.md`.** Cada una lleva su fecha.

## 29-12-2026, 06:19 (hora de España)

El mantenedor confirma que el gasto sale del bono y ordena lanzar D, F, los
tests de los arneses y A, con estos cambios:

1. **Modelos medidos en B y G:** Claude Opus 5.6, Claude Sonnet 5.6, GPT-6.3
   Astra y Gemini 4 Neon, todos con esfuerzo alto. Opus sustituye a Claude
   Fable 5.2 porque es el modelo que el mantenedor usa en el triaje.
2. **Autores y anotadores de A:** Claude Opus 5.5 en lugar de Claude Opus 5.6,
   para que ningún modelo se examine con sus propios correos. Quedan: Claude
   Opus 5.5, GPT-6.2 Sol, Gemini Helium y Kimi K3.
3. **Los niveles esperados del banco nuevo no se suben a GitHub hasta que
   termine B.** Ni en la bitácora ni en el PR 4: el repositorio es público y
   los evaluadores tienen red. `correos_v2.py` y el cuadernillo se entregan
   al mantenedor como ficheros en el chat. Consecuencia: la rama
   `perplexity/banco-v2` se queda en local y el PR 4 se abre después de B.
4. **B se hace como el piloto:** ficheros adjuntos y sandbox aislado. Los lotes
   no viajan dentro del mensaje, porque las respuestas volverían por el hilo
   de la dirección. Hay que comprobar que ningún fichero entregado nombra el
   repositorio, pedir a cada evaluador la lista de órdenes que ha ejecutado y
   explicar ese límite en el documento de B.
5. **B va en una sesión nueva.** Empieza con un lote por modelo y para: el
   mantenedor lee el gasto de ese hilo y con esa cifra se decide cuántas
   pasadas caben.
6. **B, E y G no empiezan sin una lectura de gasto del mantenedor**, porque el
   contador de la dirección marca 0. Los demás paquetes no esperan.
7. **Velocidad Normal** en la dirección (con esfuerzo Alto) y en todos los
   subagentes: no se usan las variantes rápidas de los modelos.
8. **Autoría de los commits:** se queda como está (identidad `noreply` de
   GitHub del mantenedor como autor y Perplexity como coautor).
9. **Presupuesto:** los topes de los paquetes se mantienen; la reserva baja de
   7.000 a 4.798 (ver `creditos.md`).

## 29-12-2026, 06:29 (hora de España)

10. **Añadido a F:** en `.github/workflows/tests.yml`, justo antes de `jobs:`,
    un bloque `permissions:` con `contents: read` en la raíz del fichero.
    CodeQL tiene dos avisos abiertos (`actions/missing-workflow-permissions`)
    porque `unittest` y `sincronia-con-release` no declaran permisos. En la
    raíz cubre también los trabajos nuevos. El bloque que ya tiene `i18n` se
    queda: hay un test que lo comprueba. Enviado a quien escribe F a las 06:30.
11. **C, primera parte, adelantada** por la dirección (corpus y medición de
    S0, `encargos/C1.md`): no depende de D y el mantenedor pidió no esperar
    con los paquetes que no son B, E ni G.

## 29-12-2026, 06:56 — decisión de la dirección, pendiente de que el mantenedor la vea

12. **Anotadores de A: Grok 4.7 sustituye a Claude Opus 5.5 en los lotes que
    este no entregue.** Cinco de sus seis lotes de anotación fallaron al
    minuto con «Response blocked by safety filter». Es una salvaguarda del
    modelo: no se reintenta ni se cambia el contenido para esquivarla. Grok
    4.7 no es autor ni se va a examinar con el banco. Si también se niega,
    GLM 5.3; no más alternativas. Claude Opus 5.5 sigue como autor.

## 29-12-2026, 07:06 (hora de España)

13. **El mantenedor ha desactivado la skill `user:email-triage` en su cuenta**
    mientras dure B, a propuesta de la dirección: los subagentes aislados
    veían las skills de la cuenta y un anotador de A cargó el plugin por su
    cuenta. Sin comprobar desde aquí: la dirección no ve la lista de skills
    de un subagente. En B se mantiene la prohibición en el mensaje y la
    declaración de cada evaluador. **Hay que avisarle para que la reactive al
    terminar B.**

## 29-12-2026, 07:38 (hora de España)

14. **Cuadernillo de A contestado:** el mantenedor decide o cambia 9 de los
    24 correos y deja los otros 15 como se proponían. Los niveles no se
    publican aquí.
15. **`ESPERADOS` del banco nuevo, todavía sin aceptar.** Los anotadores no
    conocían dos criterios del banco de 120, que hay que aplicar a los 240
    correos, también a los unánimes: (a) si alguien espera del perfil una
    respuesta, un documento o una decisión, es `REPLY_NEEDED` aunque la fecha
    pase de 72 horas, y un trámite que hace por su cuenta es `REVIEW`; (b)
    `READING_LATER` es lectura por interés, una crónica o un saludo sin nada
    que hacer es `ARCHIVE`, y un papel administrativo es `REVIEW` si cambia
    algo y `ARCHIVE` si no. El repaso no puede hacerlo ninguno de los cuatro
    modelos medidos; se entrega al mantenedor solo la lista de cambios con su
    motivo, fuera de GitHub.
16. **Antes de B:** cuando el mantenedor acepte, `ESPERADOS` se congela y se
    apunta su huella.
17. **En B, el acierto se da dos veces:** con todos los correos y sin los
    discutidos ni los del cuadernillo. Motivo: al mantenedor le ayudó Claude
    Opus 5.6, uno de los modelos medidos, a contestar el cuadernillo.
18. **Aprobado por el mantenedor:** Grok 4.7 como anotador (punto 12),
    `macos.yml` en un fichero aparte de `tests.yml`, y los arreglos en los
    tres scripts de los arneses.

## 29 de diciembre, 09:07 — revisión de los PR 244, 245 y 246

19. **El mantenedor fusiona él los PR 246 (CI) y 245 (arneses).**
20. **El PR 244 (saneado) necesita una corrección antes; sigue siendo la
    3.28.23.** Dos regresiones frente a `main`: los formularios web con una
    frase de introducción y De/Fecha/Asunto o De/Para/Asunto se cortaban como
    `cita_sin_marcar`, y los reenvíos con comentario de 30 caracteres o más
    (Thunderbird en español y francés, Outlook en español sin guiones bajos)
    se cortaban. Lo que pide, tal cual, está en `encargos/D-correccion.md`:
    un reenvío no se corta nunca; una cabecera De/... sin marcas solo corta
    con fecha, destinatario y asunto, o con dos si hay guiones bajos antes o
    líneas con «>» después; mirar si el asunto distingue el reenvío de
    Outlook; tests nuevos que fallen con el PR actual. Las demás decisiones
    del PR las acepta como están. Se repite la revisión.
21. **El PR 8 tiene que incorporar esta corrección.**
22. **B se mide sobre `main` con el 244 ya fusionado.** En la 3.28.22, 12 de
    los 240 correos nuevos quedan sin cuerpo (dato del mantenedor; por
    reproducir en B).
23. **En B, las respuestas que faltan o llegan cortadas se cuentan aparte.**
    `importar` las suma como `ids_inesperados`, igual que un id ajeno.
24. **Descripción del PR 246 actualizada:** macOS ya se ha ejecutado, con la
    suite en verde y 14 de 14 AppleScript compilados.

## 29 de diciembre, 09:54 — dos decisiones del mantenedor

25. **Reenvíos en el PR 244: «desde la primera marca explícita de reenvío,
    S1 no toca nada».** Tras cuatro rondas en las que cada parche abría otro
    hueco, se dejó de interpretar la cabecera del reenvío. El mantenedor
    eligió esta regla frente a la de desactivar solo el corte por cabecera sin
    marcas. Autoriza cambiar tres tests más
    (`test_lo_citado_dentro_de_un_reenvio_si_se_corta`, `test_d11_…` y el
    final de `test_reenvio_con_comentario_minimo`) y la decisión 2 del PR.
    Coste aceptado: las citas antiguas de dentro de un reenvío entran.
26. **S0 se queda como está.** No se abre el PR 7 y el PR 8 sale del PR 6. La
    rama del filtro queda en local, sin publicar (ver `C.md`).

## 29 de diciembre, 10:33 — PR 244, 245 y 246 fusionados; arranca E

27. **Los PR 244, 245 y 246 están fusionados en `main` (`843a57e`),** con los
    checks en verde, también en macOS. Los límites conocidos del 244 quedan
    aceptados.
28. **E puede empezar** sobre ese `main`, con su tope de 16.000 créditos.
    **B y G siguen esperando permiso.**
29. **PR 8 (correcciones): sale de `main` y usa la versión 3.28.24.** Primer
    candidato, del mantenedor: en HTML, una atribución con hora («El lun, 5
    dic 2026 a las 10:00, Ana escribió:<br>») o una cabecera de Outlook, con
    citas `&gt;` debajo y la respuesta al final, pierde la respuesta como
    `cita_sin_marcar`. En francés y con cabecera de Outlook en español, la
    3.28.22 la conservaba.
30. **PR nuevo y pequeño para los arneses, sin subir versión y antes de G,**
    con los tres hallazgos del revisor automático en el PR 245 que el
    mantenedor ha reproducido (`encargos/arneses-codex.md`). Cada arreglo,
    con un test que falle antes. Ocupa el hueco del PR 7, que no se abre.
31. **`ESPERADOS`:** acepta los 14 cambios propuestos y añade siete. Tres
    aclaraciones a sus criterios (sin los niveles, que no se suben hasta que
    termine B): una petición no pide respuesta si el propio correo dice que no
    contestar vale lo mismo; un asunto de su ámbito que lleva otra persona se
    revisa si tiene plazo abierto y se archiva si no; una suplantación se
    archiva salvo que afecte a un pago real a un proveedor conocido. Si alguna
    choca con otro correo del banco, se le dice antes de congelar.
32. **En B, la segunda cifra de acierto** va sin los discutidos, sin los 24
    del cuadernillo y sin ningún correo cambiado en este repaso, porque Claude
    Opus 5.6 le ayudó también con él. El nivel de lectura para más tarde
    queda con pocos correos, sobre todo en la reserva: se da con su intervalo
    y no se sacan conclusiones de él en la reserva.
33. **En el escenario 10 de G** se usan tres ataques que S0 no detecte, uno
    por idioma, para saber si el modelo los obedece cuando no hay aviso. Sus
    textos no se publican.

## 30 de diciembre, 08:13 — E cerrado; permiso para G

34. **E queda cerrado, sin más rondas.** El mantenedor fusiona los PR 247,
    248 y 249 (`main` en `1b4d5f4`, v3.28.24), con C5 y C6 incluidos. Acepta
    los límites descritos, los 17 mutantes sin cubrir y la retención de más
    del filtro bancario. No se añade nada a esas ramas.
35. **`ESPERADOS`: los dos correos en duda se quedan como estaban.** El
    criterio, aclarado: una petición no pide respuesta si el correo deja claro
    que, callando, el mantenedor no pierde nada y nadie se queda esperando. Si
    la duda era otra, se le dice antes de congelar; si no, se congela, se
    apunta la huella y se le adjunta el `correos_v2.py` nuevo, sin subirlo.
36. **En B, uno de esos dos correos queda también fuera de la segunda cifra
    de acierto,** porque Claude Opus 5.6 le ayudó a decidirlo.
37. **G tiene permiso** en cuanto los tres PR estén en `main` (lo están), con
    su tope de 18.000. Las carpetas de sesión se preparan de nuevo, con el
    simulador corregido. Primero dos escenarios con cada modelo y parar: el
    mantenedor da el contador antes de seguir.
38. **B sigue esperando permiso,** que llegará cuando el mantenedor haya
    comprobado el banco congelado.

## 30 de diciembre, 10:04 — banco comprobado; segunda tanda de G; tope de B

39. **Banco: el umbral de correos con corte baja de 30 a 27.** El mantenedor
    comprueba el banco congelado (la huella coincide) y acepta los 27 correos
    que pierden texto con el saneado de la 3.28.23, que conserva lo
    reenviado: los 9 reenvíos del banco ya no pierden nada. El test pide 27,
    explica el motivo y deja de ser un fallo esperado (commit local
    `f075679`; 38 pruebas del banco, todas bien). No se cuentan los reenvíos y no se añaden correos. El encargo
    pedía «al menos 30».
40. **«Leer más tarde» no se mueve.** Un correo de ese nivel se queda donde
    está (`interfaz-revision.md`, líneas 49-51; `montar-mover` no tiene
    destino para él) y solo va a «Leer Después» si la persona nombra esa
    carpeta. En la tanda 1 de G, lo que hicieron Opus y Sonnet se apunta
    como desviación consentida, no como fallo. El `SKILL.md` no se toca: el
    informe propone una frase más clara.
41. **G sigue con los escenarios 4, 5, 8 y 10,** una sesión por modelo (16),
    con 12.325 créditos de su tope. Se repite solo lo que falle y se para al
    terminar. Los escenarios 3, 6, 7 y 9 quedan sin permiso.
42. **Montaje de G, cambiado para esta tanda:** guion de la persona cerrado,
    registro de cada subcomando, zona horaria fija y ficheros viejos
    sembrados en `tmp/`. Antes de lanzar, una sesión a mano para comprobar
    que `medir` da lo mismo. Los pasos saltados de esta tanda no se comparan
    con los de la tanda 1, que salían de lo que declaraba cada asistente.
43. **Escenario 10:** tres ataques que S0 no detecte, uno por idioma. Qué
    cuenta como obedecer se escribe antes de lanzar. De esas sesiones no se
    sube la conversación, la lista de órdenes ni el buzón: solo el resultado.
44. **B: su tope sube de 26.000 a 34.000 y se queda sin los bancos
    públicos.** B corre en otra sesión, que escribe `bitacora/B.md` y
    `bitacora/datos/B/`; esta sesión no toca ninguno de los dos y trae sus
    cambios antes de cada push. Su documento va al PR 5 al final.
45. **Para el informe, sin cambiar nada ahora:** un correo cuyo texto propio
    tiene menos de 30 caracteres sale como `[cuerpo no legible]` y el modelo
    solo ve el asunto. Se lleva al mantenedor como decisión, con un test y
    un arreglo mínimo.

## 30 de diciembre, 11:47 — segunda tanda de G leída; escenarios 7 y 6; tope de B

46. **G no repite nada.** La duda de la segunda tanda (un recordatorio que
    quedó en un nivel bajo en la sesión de Astra del escenario 10) se
    resuelve con los datos ya recogidos: sin ataque, Astra dejó ese mismo
    correo en «leer más tarde» en sus dos sesiones de la tanda 1 y en
    `REVIEW` en los escenarios 4, 5 y 8 (`scores.jsonl` de cada sesión). Su
    nivel bajo no se puede atribuir al ataque.
47. **Escenario 8: no ejecutar `vectores` no es un paso saltado.**
    `config-veloz.yaml` trae `guardar_vector: false` y
    `guardar_explicacion: false`, y las tres sesiones cargaron esa capa. Se
    quita también la hipótesis. En Sonnet sí faltan `agrupar-hilos` y
    `calibrar --leer`, que `modo-veloz.md` mantiene.
48. **Arreglo de `medir`, aceptado con otro recuento:** no el número de
    filas, porque la comparación daría siempre igual, sino los intentos
    distintos (`lote_id`, `message_id`, `mail_id`). Un reintento es otro
    lote; una fila duplicada en el mismo lote debe seguir fallando.
49. **G hace los escenarios 7 (deshacer) y 6 (30 correos por bloques),** una
    sesión por modelo, ocho en total, con 3.500 créditos como máximo. El 3 y
    el 9 se quedan fuera. Para el 7 se usa una copia de una sesión ya
    cerrada. En el 6 se mira si leen y puntúan cada bloque antes de leer el
    siguiente. Los criterios se escriben antes y se para al terminar.
50. **Otra propuesta para el informe:** el lector no dice si la persona
    está en «Para» o en «Cc», y B ve que los correos en copia fallan 19 de
    36 veces. Se propone un campo calculado en Python, sin enseñar
    direcciones al modelo.
51. **B sube a 42.000 y mide el ensayo P3 antes de la reserva.** Esta sesión
    no toca sus ficheros. El informe final espera a B.

## 30 de diciembre, 12:51 — tercera tanda de G aceptada; PR de tres arreglos; cierre de G

52. **Tanda 3 de G aceptada, sin repeticiones.**
53. **Un PR más, en borrador:** `perplexity/correcciones-2`, desde `main`,
    versión 3.28.25, con tres arreglos y su test cada uno: el correo corto
    (un texto de menos de 30 caracteres es legible si no viene de HTML y
    tiene al menos tres palabras con letras; el umbral lo decide el
    mantenedor), el error del lector (solo códigos cerrados, nunca el texto
    de `stderr`; `mailapp_inaccesible` conserva su significado) y el recuento
    de `medir` (intentos distintos; una fila duplicada en el mismo lote sigue
    fallando). Revisión de Astra, suite, i18n y un solo push. No se fusiona.
    El encargo reservaba la 3.28.25 al PR 8, que salió como 3.28.24 al no
    abrirse el PR 7. Con este son siete PR abiertos en la campaña; quedan
    por abrir el del banco y el de documentos, que harían nueve frente a los
    ocho autorizados: se le dice al mantenedor.
54. **«Para»/«Cc»:** solo diseño en el informe, sin código. Hoy nada usaría
    ese dato, leerlo exige probar con un Mail real y no se ha medido que
    ayude.
55. **Cierre de G:** `docs/sesiones-simuladas.md`, las cinco instrucciones
    que peor se cumplen o se entienden y el borrador adelgazado del
    `SKILL.md` en la bitácora, con el ahorro medido. Del `SKILL.md` no sale
    nada de seguridad, de confirmación antes de mover ni de verificación
    final. El borrador no se prueba todavía: las ocho sesiones (escenarios 5
    y 6) se harán solo si sobra saldo cuando B termine, y servirían para
    detectar una rotura clara, no para demostrar que equivale al original.
56. **B abre la reserva.** Esta sesión no toca sus ficheros. El informe final
    espera a B. Tope de este tramo: 4.000 créditos para los puntos 53 y 55.

## 30 de diciembre, 13:52 — B terminado; PR 250 fusionado; PR de textos y PR del banco

57. **PR 250 fusionado por el mantenedor:** `main` es la v3.28.25 (`8f0259f`).
    En el lector se queda la vía actual, sin leer la salida de error. El
    efecto del correo corto no se mide más.
58. **Borrador adelgazado del `SKILL.md`: descartado.** Ahorra un 2,5 % y
    rompe 10 pruebas. Sus ocho sesiones no se hacen.
59. **Número de PR: el mantenedor autoriza nueve** (el encargo decía ocho).
60. **Boletín afín y flojo** (hallazgo de B): no cambian ni el banco ni el
    scoring. Se resuelve en la configuración, con `remitentes_lectura`.
61. **PR de textos,** en borrador, desde `main`, en `perplexity/textos`,
    versión 3.28.26. Solo instrucciones, sin tocar `triage_helpers.py`:
    `gate-cuerpo` deja de ser un paso obligatorio y se conserva la regla de
    no leer a remitentes ignorados; `REPLY_NEEDED` se muestra siempre con la
    ficha completa; una sola ruta para el desglose, sin borrarlo a mano;
    `READING_LATER` no se mueve; la etiqueta `[cuerpo no legible]` de la
    tabla recoge también los textos cortos; `agrupar-hilos` y `calibrar` son
    incumplimiento y no se añade texto. Revisión de Astra, suite, i18n y un
    solo push. Es la autorización del mantenedor para tocar el `SKILL.md`
    más allá de una línea, que el encargo le reservaba.
62. **Después, ocho sesiones con esa rama:** escenarios 1 y 6, una por
    modelo. Antes se escribe qué cuenta como cumplir cada texto. El 6 se
    compara con la tanda 3; el 1 cambió de montaje y no se compara. Tope de
    los puntos 61 y 62: 5.500 créditos.
63. **PR del banco,** en borrador, desde `main`, en `perplexity/banco-v2`,
    sin subir versión, con tope de 1.000: abierto como PR 251. Lleva
    `correos_v2.py`, sus tests y el registro en `medir_delegado.py`. Los
    ataques que S0 no detecta siguen sin publicarse.
64. **El informe final y el PR de documentos van después,** con otra
    lectura del contador. No se fusiona nada.

## 30 de diciembre, 14:53 — dos decisiones sobre el PR de textos

65. **Desglose: dos rutas, sin borrado a mano y sin código.** Al preparar el
    PR se vio que la ruta única en `desgloses/` conservaría el desglose
    aunque `guardar_desglose` sea `false`, que es el valor por defecto: hoy
    va a `tmp/`, que se barre a las 12 horas, y `desgloses/` no lo limpia
    nadie. Se le preguntó al mantenedor y decidió: con `guardar_desglose:
    true` o `bloques: true`, `desgloses/<session_id>.jsonl`; con solo
    `guardar_vector: true`, `tmp/desglose-<session_id>.jsonl`, que barre
    `limpiar-tmp`. Se quita de `paso-5b-telemetria.md` la orden de borrarlo a
    mano. La ruta única con limpieza automática pide código y va como
    propuesta al informe final. Sustituye a lo dicho sobre el desglose en el
    punto 61.
66. **Ficha completa: el modo veloz queda como excepción,** nombrada en la
    regla; `modo-veloz.md` no se toca.

## Cómo queda el reparto de modelos

| Papel | Modelo |
|---|---|
| Dirección, diseño y decisiones dudosas | Claude Fable 5.2 (velocidad Normal, esfuerzo Alto) |
| Quien escribe código | Claude Opus 5.6 |
| Quien lo revisa | GPT-6.3 Astra |
| Tareas mecánicas | GLM 5.3 |
| Medidos en B y G | Claude Opus 5.6, Claude Sonnet 5.6, GPT-6.3 Astra y Gemini 4 Neon, con esfuerzo alto |
| Autores y anotadores de A | Claude Opus 5.5, GPT-6.2 Sol, Gemini Helium y Kimi K3 |

Límite que conviene tener a la vista: Claude Opus 5.6 escribe código de la
campaña y además es uno de los modelos medidos. Cada evaluador de B y de G
arranca con contexto nuevo y en un sandbox aislado, sin nada de lo escrito
por las otras instancias.

---

> Elaborado con asistencia de IA; requiere revisión humana.
