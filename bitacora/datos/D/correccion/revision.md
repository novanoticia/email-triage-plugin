Se puede publicar con arreglos. No integraría eb4150f sin corregir la pérdida de un reenvío explícito incluso sin comentario.

## Confirmados

PR 244 · email-triage-plugin 3.28.23. Revisado solo el diff 7379930..eb4150f (7aab57d, c8d3d4a, eb4150f). Sin cambios en la rama. Los costes son cualitativos.
Orden A desde /home/user/workspace/campana/rev-D en Bash. El script adjunto contiene todas las entradas ficticias y ejecuta el módulo de cada versión en memoria.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -u ../informes/revision-D4.py matriz ejemplos controles cambios
~~~

Leer cada terna como presencia de PRESUPUESTO en main 59456ad / 7379930 / eb4150f (1 sí, 0 no). En matriz, T = texto, H = HTML con párrafos separados por saltos, U = HTML en una línea. Orden: 0/29/30/300 caracteres de introducción. «DATO» en ejemplos es la frase que contiene PRESUPUESTO.

### Alta: reenvíos identificados que pierden el contenido

- **Regresión nueva, A: reenvio-fr-extra, 110.** Sin comentario: «-------- Message transféré --------», «Répondre à : eva@example.invalid», «De : Ana», «Date : lundi», «Pour : Eva», «Sujet : Salle» y DATO, cada uno en una línea. Solo quedan la marca y Répondre à; cita_sin_marcar 100. El control sin Répondre à da 111. La cabecera se interrumpe, la línea adicional cuenta como texto propio y Pour/Sujet ahora completan una aparente respuesta. Se esperaba 111.
- **También fuera del francés.** A: TESextra, TFRextra y AMextra dan 100/100/100/100 en T y H. Gextra da 100 en H y 000 en T (main ya cortaba Gmail en T). AMparte con asunto partido da 100 en T y H. El ejemplo envio-cabecera-doblada da 100, cita_sin_marcar 102. Todos conservan el dato en U. Sin esa línea extra o partida, G, TES, TFR y AM normales conservan el dato en la punta en los tres formatos y las cuatro longitudes.
- **Propuesta, coste bajo/medio.** En triage_helpers.py:923-960 reconocer Responder a, Répondre à y Reply-To como auxiliares que no suman campos. Solo dentro de cabeceras de reenvío, admitir continuaciones sangradas de un campo antes de buscar otra cabecera. Conservar el corte de una cita posterior real. Fijar el par francés y el asunto doblado con tests antes del arreglo.

### Media: una marca afecta al resto del correo

- **A: cita-anterior, 001, sin cortes.** Se arrastran tres líneas viejas situadas ANTES de un reenvío constituido solo por líneas citadas. Las dos versiones previas no dejaban pasar esas líneas. En 997 se utiliza el último reenvío para decidir si se quitan todas las líneas citadas de todo el correo. Se esperaba filtrar el bloque anterior sin quitar el cuerpo reenviado. Coste medio: decidir por bloques a ambos lados del separador.
- **A: envio-todo-citado 101 frente a envio-con-pie y envio-con-pd 000.** Añadir «Fin del mensaje reenviado.» o una posdata quita los 82 caracteres del cuerpo marcado; las anteriores también lo perdían. En envio-intermedio 000, una atribución anterior al reenvío se lleva 205 caracteres, incluido el reenvío. La frase «no se corta nunca» promete más de lo comprobado. Decisión del mantenedor: delimitar los bloques o declarar estos límites.
- **Dentro del reenvío**, A: envio-con-cita, envio-con-firma y envio-con-aviso dan 101. Conservan DATO y quitan respectivamente 37, 16 y 29 caracteres. También se puede perder contenido propio: envio-con-acta 100 elimina el modelo de formulario completo (102), y envio-con-separador 000 toma un título y un plazo por firma (29). Este último no es una regresión. No suprimir S4; documentar el alcance y no cambiar tests internos sin decisión del mantenedor.

### Límites de la regla pedida, no incumplimientos automáticos

- **Outlook y formularios completos.** OES/OEN/OFR/ODE/OIT con remitente sin dirección y F4 en los cinco idiomas: 111/100/100/100 en T y H, siempre 111 en U. No se limita al español. OENmail con dirección da 011/000/000/000 en T: main ya corta From seguido de dirección. Sin comentario en estos controles la punta conserva el reenvío. No decidir por asunto.
- **Falsos cortes.** A: instrucciones 100 (112), formulario-vacios 100 (82), formulario-fr 110 (100). Se cuentan etiquetas incluso vacías. Una cantidad «> 500 euros» tras De/Para/Asunto cae como cita: formulario-cifra 100 (74) y formulario-fr-2-cifra 110 (70). El acta De/Para/Asunto sin marca da 101 y formulario-fr-2 da 111. Si el mantenedor quiere evitar esos cortes, exigir valores no vacíos y distinguir cantidades de citas; no es la regla literal actual.
- **Texto antiguo admitido.** A: cita-antigua 101 y cita-ingles 001. Esta última trae From con dirección, Date y Subject: ahora pasa entera sin aviso aunque main la quitaba. Con guiones bajos, cita-nav 000; con «>», cita-marcada 100 y se conserva la respuesta. Es el coste de proteger formularios sin marcas. En H/T los Fda y Fpa de los cinco idiomas dan 111/101/101/101; en U siempre 111. Corregir en changelog «Una cita sin > se sigue cortando entera»: depende de los campos y del formato.

### Baja: cobertura de una aserción

- **A: cambios.** Solo se cambian test_reenvio_con_comentario, test_reenvio_con_comentario_minimo y test_d13_el_comentario_se_mide_ya_limpio. Ningún método eliminado. Los dos primeros prueban palabras completas en orden, no espacios exactos, y cortes a cero. En D13:293 la nueva comprobación solo exige el contenido reenviado, no conserva la garantía previa sobre los 30 caracteres propios. Coste mínimo: exigir ambos textos y cero cortes, como en los otros dos.

## Sospechas sin demostrar

No se ha medido si estas pérdidas cambian una clasificación o un movimiento real. No se han probado clientes reales ni macOS; los nombres de cliente identifican formatos sintéticos. Ninguna muestra demuestra equivalencia universal de S0.

## Falsas alarmas descartadas

- **A: controles.** 132/132 positivos en cada versión (12 controles preexistentes en 11 contextos, incluidos formularios y reenvíos), sin pérdidas frente a main ni a 7379930. Siempre cuerpo vacío, REVIEW y -3. El que reaparezca texto histórico no desactiva la detección en estos controles.
- **A: estabilidad.** 543 comprobaciones (384 de matriz, 27 ejemplos y 132 controles): cero diferencias al resanear o al añadir RV, RE, Fwd, TR y WG respecto a sin asunto. Cortes solo contiene tipos fijos y recuentos enteros, sin texto. No se debe inferir del asunto una excepción para Outlook.

## Cifras repetidas

~~~bash
git diff --shortstat main..HEAD -- ':!tests'
../venv/bin/python -u ../informes/D-correccion/comparar.py
for py in ../venv/bin/python ../venv39/bin/python; do
 "$py" ../informes/revision-D4.py tiempos
 "$py" /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py
 "$py" scripts/i18n_validar.py
 "$py" -m unittest discover -s tests -t . 2>&1 | tail -10
done
~~~

- **A: rojo y verde.** 28 fallos en 7379930: 3 en los cambiados, 12 formularios, 9 reenvíos, 3 regla, 1 cita previa. De los seis nuevos, cuatro fallan allí y dos ya pasan (límite de Outlook y resaneado aleatorio). En la punta pasan los nueve. Controles de conservación, no seis pruebas rojas.
- **Bancos.** A: cero cambios de texto en 120 + 12 entre las tres versiones. Anexo 0/12 y 0/6. En ambos Python, huella fbf2b22f12dc2a2c434d y catálogos válidos. Con comparar.py en 3.13: 72 controles sin pérdidas y 20.000 aleatorios sin cambios al resanear ni detecciones perdidas frente a main.
- **Tiempo.** Doce entradas de 100.000 caracteres por intérprete, incluidas cabeceras nuevas. Máximos reloj/CPU: 0,3896/0,1688 s (3.13), 0,4098/0,2048 s (3.9), siempre «De: a» más salto. Líneas en blanco: 0,0175 y 0,0066 s. Medidas con carga concurrente, no estimaciones.
- **Suite.** 1.630 tests, OK con 3 omitidos en ambos: 57,522 s en 3.13 y 70,589 s en 3.9. Frente a main, 327 altas y 69 bajas fuera de tests: 396. Para descartar esta corrección basta no integrar los tres commits; la punta previa es 7379930.

## Ronda 5

Se puede publicar con un ajuste: a4594e8 cierra las pérdidas por cabeceras auxiliares comprobadas, pero el salto de cinco líneas deja entrar una cita antigua inequívoca.
Órdenes desde rev-D, sin modificar el plugin:
~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -u ../informes/revision-D4.py matriz ejemplos controles cambios
for py in ../venv/bin/python ../venv39/bin/python; do "$py" ../informes/revision-D4.py tiempos; "$py" ../informes/revision-D5.py; done
sed 's/eb4150f/a4594e8/g;s/7379930/c8d3d4a/g' ../informes/revision-D4.py | ../venv/bin/python - cambios
sed 's/eb4150f/a4594e8/g;s/7379930/c8d3d4a/g;s/for cl,n in cambiados+sorted(y.keys()-x.keys()):/for cl,n in [("TestFormulariosYReenvios","test_formularios_web")]:/' ../informes/revision-D4.py | ../venv/bin/python - cambios
~~~
- **Cerrados (D4: main/7379930/a4594e8).** Reenvío francés extra 111, auxiliares y asuntos partidos conservados en T/H/U, cita-anterior 000 y envio-intermedio 001. Formulario francés 111. D13 reforzado: en D5 da 0 fallos y 0 errores; borrar solo el comentario de 30 caracteres en memoria da 1 fallo y 0 errores en ambos Python.
- **Pendientes.** Outlook con comentario y formularios completos con introducción 100 en T/H; cifra española 100; cita inglesa de dos campos 001; pie, posdata y separador 000, estos últimos ya en main. La documentación no equivale a un arreglo.
- **Nuevo (D5: main/c8d3d4a/a4594e8/punta con margen cero en memoria).** En «normal», tras cabecera y respuesta aparece «El 3 de mayo Eva escribió:», después «Asunto: Anulación» y el plazo antiguo. Antiguo 0010, propio 1111, cortes cero: solo la punta arrastra la cita. Sin el segundo asunto, antiguo 0000. Con cinco líneas intermedias 0010, con seis 0000. En «sin-de» también 0010; con dos remitentes 0000.
- **Causa y mínimo.** _cabecera consume la atribución y el mensaje propio al encontrar otro campo. Detener el salto ante una atribución completa o un nuevo bloque de respuesta, sin quitar el margen para auxiliares. No observé pérdida nueva de texto propio por ese salto. En aux5 propio 1010 y en aux6 1000: el límite declarado de seis se confirma.
- **Resultados.** D4: 543 comprobaciones estables, S0 132/132 en las tres versiones, cero diferencias en ambos bancos. Los dos métodos añadidos y el formulario ampliado dan 2 + 121 + 4 fallos en c8d3d4a y cero en la punta. Sin repetir la suite completa.
- **Reloj, 100.000 caracteres.** Máximos de D5 (main/c8d3d4a/punta): 0,1324/0,0550/0,1168 s en 3.13 y 0,1548/0,0673/0,1406 s en 3.9. Máximo de D4 en la punta: 0,1709 y 0,2102 s respectivamente.

## Ronda 6

No publicaría b870b50 aún: D5 cerrado, pero se pierden reenvíos explícitos con «Responder a» partido y entra una cita HTML que antes se cortaba.
Órdenes ejecutadas en rev-D, Python 3.13.16 y 3.9.25:
~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
for py in ../venv/bin/python ../venv39/bin/python; do "$py" -u ../informes/revision-D4.py matriz ejemplos controles cambios tiempos; "$py" -u ../informes/revision-D5.py; done
for py in ../venv/bin/python ../venv39/bin/python; do "$py" -u ../informes/revision-D6.py; done
~~~
- **D4/D5.** Ningún caso cerrado se reabre al repetirlo: auxiliares simples y asunto partido conservados, cita anterior fuera, D13 0 fallos y 1 si se borra el comentario. D5 normal, frontera5 y sin-de: antiguo 0000, propio 1111. Cinco auxiliares pasan; seis siguen fuera.
- **D6.** Cada bit indica presencia del dato en main 59456ad, 7379930, a4594e8, dbf8e87 y b870b50, por ese orden. Resultados iguales en ambos intérpretes.
- **(a) Confirmado.** «Mensaje reenviado», «Responder a:» y en línea aparte « eva@example.invalid», luego De/Enviado el/Para/Asunto: PRESUPUESTO 10100 en texto y 10000 en HTML. Se esperaba conservarlo; cita_sin_marcar quita 102/106 caracteres. En una línea, 10111/10001. Solo dos líneas auxiliares: _cabecera exige dos puntos también a la continuación antes del primer campo reconocido. Regresión desde a4594e8 en texto.
- **(b) Confirmado sin >.** Tras la respuesta y salto real, «El 3 de mayo [Eva enlazada con mailto] escribió:» seguido de <br><blockquote>ANTIGUO…: 00001 y cero cortes. Se esperaba 00000, que sí se obtiene añadiendo salto tras <br>. S2 borra la dirección y pega la cita a la atribución antes de S1; el texto visible no tiene hora ni @.
- **Respuesta bajo >.** «Respuesta propia: aprobado» bajo «&gt; uno»: 01111 con <br> tras «escribió:», 00001 sin ese <br>. Ganancia en ambos: se conserva la contestación y se quita la línea citada. No explica (b).
- **S0 y estabilidad.** Bancos 120 + 12: cero positivos en las tres versiones, sin diferencias de texto ni cambios al resanear la punta. Controles positivos D4 aparte: 132/132 en main, 7379930 y punta; 543 casos estables y anexo 0/0. Los ocho de D6 también estables.
- **HTML, 100.000 caracteres.** Máximo de reloj en cuatro patrones (main/7379930/punta): 21,7357/0,1196/0,1067 s en 3.13 y 26,9259/0,1377/0,1177 s en 3.9. El peor de main repite <br> y salto; el de la punta, «De: a<br>» y salto.

## Ronda 7

Se puede publicar con arreglos: 408b964 pierde frente a main el contenido de un reenvío explícito si el HTML parte la marca; ya ocurría en 7379930.
Órdenes desde rev-D; ternas de presencia en D4 y D7: main 59456ad / 7379930 / 408b964.
~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
for py in ../venv/bin/python ../venv39/bin/python; do "$py" -u ../informes/revision-D4.py matriz ejemplos controles cambios tiempos; "$py" -u ../informes/revision-D5.py; "$py" -u ../informes/revision-D6.py; done
for py in ../venv/bin/python ../venv39/bin/python; do "$py" -u ../informes/revision-D7.py; done
for py in ../venv/bin/python ../venv39/bin/python; do "$py" -c 'import runpy; globals().update(runpy.run_path("../informes/revision-D4.py")); c="<div>"+"<br>\n".join([p,t.replace("Mensaje reenviado","Mensaje\nreenviado"),*e,dato])+"</div>"; print([(int("PRESUPUESTO" in r["texto"]),r.get("cortes")) for r in check(c)])'; done
for py in ../venv/bin/python ../venv39/bin/python; do "$py" /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py; "$py" -m unittest tests.test_saneado_cortes; done
for py in ../venv/bin/python ../venv39/bin/python; do "$py" ../informes/revision-D4.py tiempos; done
~~~
- **Pérdida de reenvío, prioridad alta.** En «-------- Mensaje reen<wbr>viado --------», con span dentro de la palabra o con salto de código HTML entre Mensaje y reenviado, PRESUPUESTO 100. Se esperaba conservarlo. Quedan solo comentario y marca; cita_sin_marcar retira 124 caracteres desde De. Con la palabra entera en negrita, invisible o &shy; da 101. Coste medio: reconocer la marca partida sin alterar el texto ni la estabilidad al resanear.
- **D4 a D6.** Única pérdida de reenvío explícito en esos tres bancos: envio-con-separador 000, firma S4 de 29 caracteres tras --, también en main. D6 conserva Responder a partido y corta la cita enlazada (br y salto 00000). Aceptado: D5 conserva tanto el dato propio como las citas posteriores al reenvío, incluso sin De. Aux5 y aux6 conservados.
- **Fuera del reenvío.** En texto y HTML las menciones simples españolas e inglesas, asunto simple y firma normal dan 000. Solo la punta deja pasar el hilo entero sin cortes (001) al mencionar literalmente «Inicio del mensaje reenviado:» o «--- Forwarded message ---» dentro de una frase, o una marca completa en asunto suelto o firma. También con invisible. Con > o asunto en cabecera completa, 000. Riesgo documentado de confundir una mención literal con reenvío, no cualquier frase.
- **Regla y formularios.** Tras De, uno de fecha/para/asunto se conserva; dos sin señales dan 101 en todas las parejas (cita inglesa con dirección 001); tres dan 100. Con dos y _____ antes: 000 en texto, 100 en HTML con br. Con dos y > después: 100 en ambos. Límites frente a main: formulario completo o cifra con > y Outlook con comentario sin marca; formularios normales de dos campos recuperados.
- **S0 y estabilidad.** 288/288 controles de menciones y 132/132 de D4 en las tres versiones; bancos 0/132 positivos, sin diferencias ni cambios al resanear. Huella fbf2b22f12dc2a2c434d. D4 543 y D7 72 casos estables con y sin asunto; anexo 0/0.
- **Tests.** AST de D7 y diff 7379930..9090c2f: solo los autorizados; tres modificados (comentario, mínimo en dos puntos y D13), dos renombrados y adaptados (D11 y lo citado), 12 nuevos. 51 tests de saneado OK en ambos. No repetí la suite completa.
- **100.000 caracteres, 3.13/3.9.** Máximos CPU al repetir D4: 0,1717/0,2054 s; en D7 0,1455/0,1721 s (reloj 0,2351/0,3967 s). HTML D6 «campos» CPU 0,1649/0,2106 s.
