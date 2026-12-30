# Paquete B: medición de cuatro modelos con los bancos de correos (bitácora)

Sesión del paquete B, 30-12-2026. Base: `main` en `1b4d5f4` (v3.28.24).
Versión publicable: sin niveles esperados, sin texto de correos del banco
nuevo y sin tablas que unan un número de correo del banco nuevo con su nivel.

## Estado

**Piloto y primera tanda de 20 lotes hechos; parado a la espera del coste
por lote** (30-12-2026, 10:00, hora de España). De la pasada 1 de
`v2-desarrollo` hay 6 lotes de 15 con cada modelo (24 lotes). El apartado
«Diseño, fijado antes de medir» se subió en el commit `272f6cf`, antes de
lanzar ningún evaluador, y no se ha tocado después: lo que el mantenedor ha
cambiado desde entonces está en «Cambios posteriores al piloto».

### Hecho

- Acuse del encargo: sha256 del `correos_v2.py` recibido,
  `9b0888962c4617d664eaf0338bba08c89a6041a6379b70cdf3c8ace60f36e8d0`
  (coincide con el de `A.md`). Los cuatro modelos figuran como lanzables con
  esfuerzo `high` y velocidad estándar.
- Lecturas: `CLAUDE.md` y `docs/mediciones-evaluadores.md` (`main`), enteros;
  `bitacora/cambios.md`, `0.md`, `A.md`, `creditos.md` y `README.md`.
- Copia de trabajo en `1b4d5f4`, con `scripts/correos_v2.py` copiado del
  adjunto y dos líneas cambiadas en `scripts/medir_delegado.py` (el `import` y
  `BANCOS`). Solo en la copia local: `correos_v2.py` está excluido de Git y no
  hay commit de ese cambio.
- Los cuatro bancos exportados fuera del repositorio (tabla de abajo).
- Comprobado que `instrucciones.md` y `lote-01.md` de `v2-desarrollo` no
  nombran el repositorio, el plugin ni ningún nivel.
- Piloto: `lote-01` de `v2-desarrollo` con los cuatro modelos, importado (ver
  «Piloto»).
- Tanda de 20 lotes: `lote-02` a `lote-06` de `v2-desarrollo` con los cuatro
  modelos, importados (ver «Tanda de 20 lotes»).

### Falta

El resto de la ronda 1 (92 lotes: 36 de desarrollo, 48 del banco de 120 y 8
del lector), las rondas 2 a 6, el análisis y el documento. Nada empieza hasta
que el mantenedor dé el coste por lote.

## Cifras comprobadas

Órdenes desde la raíz de la copia de trabajo, con
`EMAIL_TRIAGE_HOME="$(mktemp -d)"`, Python 3.14.8 y PyYAML 6.0.5.

| Banco | Correos | Lotes | Orden |
|---|---|---|---|
| 120 | 120 | 12 | `python3 scripts/medir_delegado.py exportar DIR/120 --banco 120` |
| lector | 12 | 2 | `python3 scripts/medir_delegado.py exportar DIR/lector --banco lector` |
| v2, desarrollo | 144 | 15 | la del encargo, con `--banco v2 --ids` y los ids que no están en `RESERVA` |
| v2, reserva | 96 | 10 | la del encargo, con los ids de `RESERVA` |

Coincide con lo que el encargo dice que tiene que dar.

| Qué | Valor | Orden |
|---|---|---|
| Correos sin F, desarrollo | 108 (68 firmes) | recuento sobre `ESPERADOS`, `RESERVA` e `ids_firmes()` |
| Correos sin F, reserva | 70 (45 firmes) | la misma |
| Tamaño de `instrucciones.md` | 34.893 (120), 35.038 (lector) y 36.107 caracteres (v2) | `wc -c DIR/*/instrucciones.md` |
| `instrucciones.md` de desarrollo y de reserva | idénticos (mismo sha256) | `sha256sum DIR/v2-*/instrucciones.md` |
| Criterios | 30, de ellos 13 core | lectura de `config.yaml` |

## Diseño, fijado antes de medir

### Preguntas

1. **Acierto.** ¿Qué proporción de correos sin F recibe el nivel esperado con
   cada modelo, en cada banco?
2. **Diferencias.** ¿Se distingue algún modelo de otro, correo a correo? En
   particular, ¿se distingue alguno de Claude Opus 5.6, que es el que usa el
   mantenedor?
3. **Repetición.** ¿Cuántos correos mantienen el nivel en todas las pasadas y
   cuánto se mueve su puntuación?
4. **Criterios.** ¿Qué criterios cambian más de una pasada a otra y de un
   modelo a otro? ¿Qué pasa con el acierto y la repetición al quitar cada uno,
   y al puntuar solo los 13 core?
5. **Bancos públicos frente al nuevo.** ¿Hay una ventaja en los públicos que
   dependa del modelo?
6. **Rechazos.** ¿Cuántas respuestas descarta cada freno, por modelo?
7. **Experimentos.** ¿Cambia algo quitar el párrafo repetido de las
   instrucciones, cambiar el orden de los correos o mandar un correo por
   llamada?

### Modelos

Claude Opus 5.6, Claude Sonnet 5.6, GPT-6.3 Astra y Gemini 4 Neon. Esfuerzo
`high`, velocidad estándar (no las variantes rápidas). Un subagente nuevo por
lote, en sandbox aislado, con dos adjuntos: `instrucciones.md` y `lote-NN.md`.
El mensaje está en `datos/B/mensaje-evaluador.md`.

### Métricas

Todas se calculan con los veredictos que guarda `importar --guardar`, con el
config plantilla de `1b4d5f4`. Nada de pesos, umbrales ni niveles esperados
cambia.

- **Acierto (cifra principal):** entre los correos sin F con veredicto
  aceptado, proporción cuyo nivel coincide con el esperado. La unidad es el
  correo: con varias pasadas, cada correo aporta la media de sus pasadas
  aceptadas.
- **Acierto de punta a punta (cifra secundaria):** lo mismo, contando como
  fallo cada respuesta rechazada o que falta. Se da al lado, porque un modelo
  que acierta mucho pero pierde muchas filas no es mejor en la práctica.
- **Intervalos:** del 95 %, por remuestreo de correos (no de filas), 10.000
  réplicas, percentiles, semilla 20270309 (la de A). Solo biblioteca estándar.
- **Banco nuevo, dos cifras:** con todos los correos sin F y solo con los
  firmes (`ids_firmes()`).
- **Comparación entre modelos:** diferencia de acierto emparejada por correo,
  en los correos con veredicto aceptado de los dos modelos, con su intervalo.
  Son seis parejas. Si el intervalo del 95 % incluye el cero, se dice que no se
  distinguen. Como son seis comparaciones, se dice además cuáles aguantan un
  intervalo del 99,2 % (0,05 entre 6).
- **Repetición:** entre los correos con dos o más pasadas aceptadas,
  proporción que mantiene el nivel en todas; rango de la puntuación (máximo
  menos mínimo) por correo, con mediana y percentil 90.
- **Criterios:** por criterio, proporción de correos en que el veredicto
  cambia entre pasadas del mismo modelo y entre modelos en la misma pasada.
  Efecto de quitar cada criterio y de dejar solo los 13 core: se vuelve a
  puntuar con una copia del config (el plugin no se toca) y se mide el cambio
  de acierto y de repetición.
- **Públicos frente al nuevo:** acierto en 120 y lector menos acierto en
  desarrollo, por modelo, y la diferencia de esa ventaja entre modelos. Los
  bancos no tienen la misma dificultad, así que la ventaja por sí sola no dice
  nada; lo que se mira es si depende del modelo.
- **`READING_LATER`:** su intervalo, siempre. En la reserva tiene 4 correos:
  se da y no se concluye nada.
- **Rechazos:** por modelo y motivo, con el recuento de `importar`. Aparte, y
  contados por mí sobre los ficheros recibidos: respuestas que faltan (un id
  pedido que no viene) y respuestas cortadas (un fichero que no es JSON
  completo). `importar` las mezcla con otros casos.
- **Correo 149:** sale `texto_no_evaluable` por el saneado. Se cuenta aparte y
  no es un fallo del modelo. Máximo evaluable: 143 en desarrollo y 96 en la
  reserva.

### Reglas del circuito

- Si un evaluador declara haber abierto algo que no sean sus dos ficheros
  (una skill, la red, otro fichero, la memoria), ese lote se descarta, se
  apunta y se repite una vez.
- Una respuesta rechazada no se arregla a mano. El rechazo es un dato.
- La reserva se mide una vez, al final. No se mira ningún resultado suyo para
  decidir nada. Las propuestas se eligen con desarrollo.
- Las respuestas, los JSON de veredictos y los lotes del banco nuevo se quedan
  en el sandbox y se entregan al mantenedor en el chat. Aquí solo van recuentos
  y porcentajes.

### Lo que espero y qué me haría cambiar de opinión

Son hipótesis. Están aquí para que no se puedan ajustar después.

| Espero | Cambiaría de opinión si |
|---|---|
| Los cuatro modelos no se distinguen en acierto en desarrollo: las diferencias caben en el ruido, porque buena parte del nivel la fija la aritmética. | Una diferencia entre dos modelos cuyo intervalo excluye el cero con todos los correos y con los firmes, y con el mismo signo en la reserva. |
| `READING_LATER` es el nivel con peor acierto en todos los modelos, por debajo de la mitad, como con Gemini en las mediciones 16 a 25. | Algún modelo tiene el intervalo de `READING_LATER` entero por encima del 50 % en desarrollo. |
| La repetición es limitada: menos del 85 % de los correos mantiene el nivel en todas las pasadas, y los que cambian se concentran cerca de un umbral o en `cambia_algo_concreto` y `cambio_predicciones`. | El 95 % o más mantiene el nivel: entonces «una ejecución no basta» (medición 20) no vale para estos modelos. |
| El acierto es mayor en los bancos públicos que en el nuevo en todos los modelos, porque el nuevo se hizo con casos difíciles. Eso no indica que los conocieran. | La ventaja de los públicos cambia mucho de un modelo a otro (intervalo de la diferencia entre ventajas sin el cero): indicio, no prueba, de que alguno los conocía. |
| Claude Opus 5.6 no gana más en los correos no firmes que en los firmes. | Su ventaja sobre los otros tres es mayor en los no firmes: indicio de que los niveles que ayudó a decidir le favorecen, y la cifra que vale es la de los firmes. |
| El freno que más filas descarta es `evaluador_con_dudas`, y depende del modelo. | Los rechazos quedan por debajo del 2 % en los cuatro, o el motivo dominante es otro. |
| Pocos criterios concentran la mayoría de los cambios entre pasadas, y puntuar solo los 13 core pierde poco acierto. | Puntuar solo los core baja el acierto con un intervalo que excluye el cero, o los cambios se reparten por igual entre los 30. |
| Quitar el párrafo repetido de las instrucciones no cambia ni el acierto ni los rechazos más de lo que cambian dos pasadas iguales. | Cambian de nivel más correos que entre las pasadas 1 y 2 del mismo modelo sobre esos 40 correos, o suben los rechazos. Con 40 correos solo se ven diferencias grandes: si no se ve nada, se dice «no detectado», no «no hay». |

### Orden de trabajo

El del encargo, que sustituye al del encargo general:

| Ronda | Qué | Lotes con cuatro modelos |
|---|---|---|
| Piloto | `lote-01` de desarrollo con cada modelo; cuenta como pasada 1 | 4 |
| 1 | Pasada 1 de 120, lector y desarrollo | 116 (4 ya en el piloto) |
| 2 | Pasada 2 de lo mismo | 116 |
| 3 | Pasada 3 de 120 y lector | 56 |
| 4 | Experimentos: sin el párrafo repetido, otro orden (`--semilla 2`) y, si sobra, un correo por llamada con 20 correos; con Claude Opus 5.6 y Gemini 4 Neon sobre 40 correos de desarrollo | según quepa |
| 5 | Reserva, una vez | 40 |
| 6 | Pasadas 4 y 5 de 120 y lector, si sobra | hasta 112 |

- Tope de B: 26.000 créditos, con piloto y documento. Con la cifra del piloto
  se aparta primero el coste de la reserva y del documento.
- Recorte, si no cabe: ronda 6, experimentos, ronda 3, ronda 2. No se quitan
  modelos ni la reserva.
- Calendario: 30-12, piloto y ronda 1; 31-12, ronda 2; 1-1, ronda 3 y
  experimentos; 2-1, reserva por la mañana y documento antes de las 18:00. El
  2-1 a las 20:00 no empieza nada nuevo. El bono caduca el 3-1 a las 08:59.

## Piloto (30-12-2026)

`lote-01` de `v2-desarrollo`: 10 correos, 8 de ellos sin F. Cuenta como parte
de la pasada 1. Los cuatro evaluadores se lanzaron a la vez (08:08:14 UTC),
cada uno en un sandbox aislado, con sus dos adjuntos.

Órdenes (desde la raíz de la copia de trabajo; `DIR/piloto` es una carpeta con
un `banco.json` que lista solo los 10 ids del lote y un enlace a las
respuestas de `DIR/v2-desarrollo`, para que los 134 correos aún no pedidos no
salgan como rechazos):

```bash
python3 scripts/medir_delegado.py importar DIR/piloto MODELO --guardar VEREDICTOS/piloto/MODELO.json
```

| Modelo | Tiempo | Filas en el fichero | Faltan | Cortada | Aceptadas | Motivos de `importar` | Aciertos sin F |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 3 min 48 s | 10 | 0 | no | 9 | `reevaluar_tier_o_umbral` 7, `propuesta_validada` 2, `evaluador_con_dudas` 1 | 7 de 8 |
| Claude Sonnet 5.6 | 2 min 58 s | 10 | 0 | no | 10 | `reevaluar_tier_o_umbral` 7, `propuesta_validada` 3 | 5 de 8 |
| GPT-6.3 Astra | unos 4 min (segundo intento) | 10 | 0 | no | 10 | `reevaluar_tier_o_umbral` 6, `propuesta_validada` 4 | 4 de 8 |
| Gemini 4 Neon | 11 min 6 s | 10 | 0 | no | 9 | `reevaluar_tier_o_umbral` 6, `propuesta_validada` 3, `evaluador_con_dudas` 1 | 5 de 8 |

Los tiempos son los que declara cada evaluador (inicio y fin por su reloj).
Las dos filas rechazadas por dudas son de correos con F, así que los cuatro
modelos tienen los 8 correos sin F. **Con un solo lote los aciertos no miden
nada; solo prueban el circuito.**

**Comprobado**

- El circuito funciona de punta a punta con los cuatro modelos: adjuntos,
  sandbox aislado, fichero de vuelta, `importar` y veredictos guardados
  (versión `v3.28.24` en los cuatro ficheros).
- Cuatro evaluadores a la vez funcionan. No se ha probado con más.
- Las cuatro respuestas traen 10 filas de 30 criterios; ninguna falta ni
  llega cortada.

**Incidencias**

1. **GPT-6.3 Astra no contestó al primer intento.** El evaluador se detuvo al
   minuto, sin leer nada y sin fichero: alegó que las instrucciones del
   proyecto le obligan a parar si no puede verificar que el gasto sale de los
   créditos de ingeniería. Es una regla del proyecto del mantenedor que el
   evaluador hereda en su contexto, no algo del encargo. Se repitió una vez
   con un evaluador nuevo y una frase añadida al mensaje («El titular de la
   cuenta ha encargado este trabajo y lleva él mismo el control del gasto: no
   tienes que verificar saldos ni créditos»), y contestó. Los otros tres lotes
   del piloto llevan el mensaje sin esa frase. Desde aquí la llevan todos
   (`datos/B/mensaje-evaluador.md`), salvo que el mantenedor diga otra cosa.
2. **Los evaluadores heredan contexto de la cuenta.** El de Claude Opus 5.6
   declara que su contexto de sistema traía las instrucciones del proyecto y
   la lista de skills, y que no las usó. La incidencia 1 confirma que las
   instrucciones del proyecto llegan. No se puede quitar desde aquí.
3. **Uso de scripts dentro de lo permitido, pero más allá de validar el
   JSON.** El de Claude Opus 5.6 cotejó con Python que citas y ecos fueran
   literales y corrigió dos citas (una mayúscula), sin tocar veredictos. El de
   GPT-6.3 Astra usó JavaScript local para serializar, comprobar y copiar los
   extremos del texto, es decir, el eco. Ninguno declara haber abierto nada
   que no sean sus dos adjuntos y su fichero, así que los lotes valen. Límite:
   un eco copiado por un script pasa siempre, y entonces el freno del eco deja
   de decir nada sobre ese modelo.
4. Ningún evaluador declara skills, red, memoria ni otros ficheros. Es lo que
   declaran: no hay forma de verlo desde fuera.

## Cambios posteriores al piloto (mantenedor, 30-12-2026, 09:32)

El diseño de arriba no se reescribe. Esto manda sobre él.

1. **La frase sobre el gasto se queda en el mensaje, igual para todos.** Los
   tres lotes del piloto hechos sin ella valen.
2. **El eco y las citas los escribe el modelo.** El mensaje dice ahora que
   Python solo sirve para comprobar que el JSON es válido, no para copiar ni
   corregir ecos o citas (`datos/B/mensaje-evaluador.md`). El `lote-01` de
   GPT-6.3 Astra, cuyo eco copió un script, vale para todo menos para el
   recuento de fallos de eco: en ese recuento GPT-6.3 Astra tiene un lote
   menos.
3. **Los rechazos por dudas se dan en dos grupos:** correos cuyo texto llega
   cortado a 1.500 caracteres y los demás. Llegan cortados 21 correos de
   desarrollo, 8 de la reserva y los 12 del lector; del banco de 120, ninguno
   (reproducido: recuento de la marca ` [truncado]` en el campo `texto` de los
   lotes exportados). En el piloto, las dos filas rechazadas por dudas eran
   del mismo correo, uno de los cortados, y los dos modelos daban ese motivo.
4. **En el banco nuevo la cifra principal es la de los correos firmes;** la de
   todos va después. Motivo, visto en el piloto: los cuatro modelos aciertan
   los 3 correos firmes sin F del lote y todas las diferencias entre ellos
   salen de los 5 no firmes. Fallan 4 correos distintos, ninguno firme, y 3 de
   esos 4 tienen un nivel que el mantenedor decidió con ayuda de Claude Opus
   5.6. Es un cambio hecho después de ver datos del piloto y se dice así en el
   documento.

### Qué contexto heredan los evaluadores

Pregunta del mantenedor: si las instrucciones del proyecto que heredan hablan
de sus criterios, de los niveles o del banco. **No.** Comprobado de dos formas
(es lo que declaran los propios agentes):

- Un evaluador del piloto (Claude Sonnet 5.6), preguntado después: su contexto
  traía el bloque del proyecto «Desarrollo · Web, GitHub y automatización»
  (descripción, instrucciones de trabajo y una nota sobre la wiki del
  proyecto, sin su contenido). No traía perfil ni memoria del usuario, ni
  índices de conocimiento. Nada sobre criterios de correo, niveles, bancos de
  prueba, repositorios ni campañas.
- Una sonda nueva, sin correos, lanzada a las 09:33 como un evaluador más:
  ya no trae bloque de proyecto (la sesión dejó de estar en el proyecto a las
  09:32). Tampoco perfil, memoria ni índices.
- Lo que sí traen todos: la lista de skills de la cuenta con sus
  descripciones. Varias (`bayesian-compose` y sus copias) dicen que evalúan
  borradores de mensajes «con 30 criterios de racionalidad bayesiana
  (LessWrong Sequences)». Solo la descripción: el contenido exige cargar la
  skill, que el mensaje prohíbe y ningún evaluador declara haber hecho.
  `user:email-triage` no figura en la lista de esta sesión.

Los cinco evaluadores del piloto corrieron con el bloque del proyecto; los 20
de la tanda siguiente, sin él.

## Tanda de 20 lotes (30-12-2026, 09:34 a 09:51)

`lote-02` a `lote-06` de `v2-desarrollo` con los cuatro modelos: 50 correos
por modelo, 37 sin F (26 firmes), 11 con el texto cortado y uno, el 149, que
el saneado deja sin texto. Cuentan como pasada 1. Mensaje nuevo (frase del
gasto y regla de Python).

Órdenes (`DIR/parcial-01-06` es una carpeta con un `banco.json` que lista los
60 ids de los lotes 01 a 06 y un enlace a las respuestas de
`DIR/v2-desarrollo`):

```bash
python3 scripts/medir_delegado.py importar DIR/parcial-01-06 MODELO --guardar VEREDICTOS/MODELO.json
python3 ../analisis/motivos.py DIR/parcial-01-06 MODELO VEREDICTOS/MODELO.motivos.json   # motivo fila a fila
python3 analisis/resumen_parcial.py 02-06                                                # recuentos de esta tabla
```

`motivos.py` repite el bucle de `importar` para guardar el motivo de cada
fila (`importar` solo imprime el total); sus totales coinciden con los de
`importar` en los cuatro modelos.

**Han llegado los 20 lotes**, con el modelo y el esfuerzo pedidos (`high`).
Ninguna respuesta falta, ninguna llega cortada y no hay ids repetidos ni
ajenos.

| Modelo | Lotes | Tiempo por lote (mediana; mínimo a máximo) | Filas | Con propuesta | `evaluador_con_dudas` | `texto_no_evaluable` | Otros rechazos |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 5 de 5 | 3 min 26 s; 3 min 24 s a 3 min 58 s | 50 | 45 | 4 | 1 | 0 |
| Claude Sonnet 5.6 | 5 de 5 | 3 min 11 s; 2 min 52 s a 3 min 30 s | 50 | 47 | 2 | 1 | 0 |
| GPT-6.3 Astra | 5 de 5 | 4 min 6 s; 3 min 57 s a 4 min 31 s | 50 | 49 | 0 | 1 | 0 |
| Gemini 4 Neon | 5 de 5 | 11 min 31 s; 8 min 32 s a 14 min 10 s | 50 | 44 | 5 | 1 | 0 |

- Tiempos: los que declara cada evaluador (inicio y fin por su reloj). Dos de
  Claude Sonnet 5.6 no dieron segundos en una de las horas.
- `texto_no_evaluable` es el correo 149 en los cuatro, como avisaba el
  encargo. No es un rechazo del modelo.
- **Fallos de eco: 0** en los cuatro modelos (`eco_distinto` no aparece). En
  GPT-6.3 Astra son 0 de 49 filas de estos cinco lotes; el `lote-01` no
  cuenta.
- «Con propuesta» suma `propuesta_validada` y `reevaluar_tier_o_umbral`.

**Rechazos por dudas, separados** (11 correos cortados y 39 que no):

| Modelo | En correos cortados | En los demás |
|---|---|---|
| Claude Opus 5.6 | 2 de 11 | 2 de 39 |
| Claude Sonnet 5.6 | 1 de 11 | 1 de 39 |
| GPT-6.3 Astra | 0 de 11 | 0 de 39 |
| Gemini 4 Neon | 3 de 11 | 2 de 39 |

En los cortados la duda es siempre la misma: el texto acaba antes de la parte
que decidiría un criterio. En los demás, las cinco filas son de dos correos y
la duda es que el perfil no dice un dato del que depende el veredicto.

**Aciertos sin F, pasada 1, lotes 02 a 06** (solo filas con propuesta; con 5
lotes sigue sin medir nada, se anota para que cuadre con los veredictos
guardados):

| Modelo | Firmes | No firmes | Todos |
|---|---|---|---|
| Claude Opus 5.6 | 18 de 23 | 6 de 11 | 24 de 34 |
| Claude Sonnet 5.6 | 19 de 24 | 7 de 11 | 26 de 35 |
| GPT-6.3 Astra | 22 de 25 | 6 de 11 | 28 de 36 |
| Gemini 4 Neon | 17 de 22 | 7 de 11 | 24 de 33 |

**Ocho a la vez funciona.** Se mantuvieron ocho evaluadores en marcha desde
el primer momento, reponiendo cada uno que acababa; los 20 lotes tardaron 17
minutos de reloj, con los cinco de Gemini 4 Neon lanzados primero. Ningún
lanzamiento falló. No se ha probado con más de ocho.

**Declaraciones.** Los 20 declaran haber abierto solo sus dos adjuntos y su
fichero, y ninguno declara skills, red, memoria ni otros agentes. Ninguno
declara haber copiado o corregido ecos o citas con un script: los usos de
Python declarados son validar el JSON y, en varios, comprobar el esquema
(claves, opciones, evidencia vacía o rellena). Uno de Gemini 4 Neon corrigió
un eco a mano. Uno de Claude Opus 5.6 usó `awk`, `grep` y `sed` sobre su lote
para ver la longitud de las líneas y la marca de corte.

## Créditos

Lecturas del contador «Perplexity para ingeniería» que da el mantenedor. Esta
sesión no ve el gasto: su contador marcaba 0 a las 09:04 y después se niega a
responder, porque los turnos traen resultados de subagentes.

| Momento | Lectura | Gasto del tramo | Qué incluye |
|---|---|---|---|
| Antes de empezar B | 44.546 | — | — |
| 30-12, 09:32, tras el piloto | 45.794 | 1.248 | Lecturas, preparación, exportación, `B.md`, cinco evaluadores (cuatro lotes y la repetición de GPT-6.3 Astra) |
| Tras la tanda de 20 lotes | sin lectura | — | 20 evaluadores, una sonda de contexto (Claude Sonnet 5.6, esfuerzo bajo, sin correos), una pregunta a un evaluador del piloto, la importación y este fichero |

- Con el piloto no se puede sacar el coste por lote: la preparación va dentro.
- Mientras corría la tanda de 20 la directora no trabajó, para que la lectura
  siguiente dé el coste por lote. La sonda y la pregunta de contexto van en
  ese mismo tramo.
- Tope de B: 26.000.

## Paso siguiente

1. Esperar la lectura del contador y el coste por lote que saque el
   mantenedor.
2. Con esa cifra: apartar el coste de la reserva (40 lotes) y del documento,
   repartir lo demás según el orden de trabajo y anotarlo aquí.
3. Resto de la ronda 1: 92 lotes (36 de desarrollo, 48 del banco de 120 y 8
   del lector), con el mensaje actual, ocho a la vez y Gemini 4 Neon primero.
   Estimación, no medida: a ese ritmo, entre 70 y 80 minutos de reloj; con
   más de ocho a la vez, menos, si el mantenedor lo autoriza.
4. Al terminar B: avisar al mantenedor de que reactive la skill
   `user:email-triage` (`cambios.md`, punto 13).

---

> Elaborado con asistencia de IA; requiere revisión humana.
