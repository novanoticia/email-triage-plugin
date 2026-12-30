# Paquete B: medición de cuatro modelos con los bancos de correos (bitácora)

Sesión del paquete B, 30-12-2026. Base: `main` en `1b4d5f4` (v3.28.24).
Versión publicable: sin niveles esperados, sin texto de correos del banco
nuevo y sin tablas que unan un número de correo del banco nuevo con su nivel.

## Estado

**B terminado (30-12-2026, 13:35, hora de España).** Medidos desarrollo (92
lotes), el ensayo P3 en desarrollo (30) y la reserva (40, una pasada, sin
relanzamientos). Documento en
[`datos/B/mediciones-multimodelo.md`](datos/B/mediciones-multimodelo.md),
revisado por un quinto modelo y con cinco cifras recalculadas. No se ha
cambiado el plugin, ningún peso, ningún umbral ni ningún nivel.

Lo que se fijó antes de cada medición está en los apartados «fijado antes de
medir» o «fijado antes de lanzar», subidos antes de lanzarla: el diseño en
`272f6cf`, el ensayo P3 en `5e0e620` y la reserva en `7f583a2`. El apartado
«Diseño, fijado antes de medir» no se ha tocado después: lo que el mantenedor
cambió desde entonces está en «Cambios posteriores al piloto» y en «Recorte
del plan».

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
- Piloto: `lote-01` de `v2-desarrollo` con los cuatro modelos (ver «Piloto»).
- Tanda de 20 lotes: `lote-02` a `lote-06` con los cuatro modelos (ver «Tanda
  de 20 lotes»).
- Reserva: los 10 lotes de `v2-reserva` con los cuatro modelos (40), una
  pasada; las siete filas de propuestas; documento, revisión y recálculo
  (ver «Reserva: resultados» y «Cierre»).
- Ensayo P3 en desarrollo: 15 lotes con Claude Opus 5.6 y GPT-6.3 Astra (30),
  tres reglas para `solo_informativa` y errores graves en las propuestas
  (ver los apartados del ensayo y «Qué propongo comprobar en la reserva»).
- Tanda de 68 lotes: `lote-07` a `lote-15` (36), pasada 2 de `lote-01` a
  `lote-06` (24) y experimento sin el párrafo repetido (8). Ver «Tanda de 68
  lotes».
- Análisis de desarrollo, causa de los fallos de `READING_LATER` y tres
  propuestas simuladas solo con desarrollo (ver los tres apartados finales).

### Falta

Nada de lo encargado tras el recorte. Fuera por coste, y sin hacer: los
bancos de 120 y del lector, la pasada 3, la repetición en la reserva y los
demás experimentos. Prueba futura, no hecha por decisión del mantenedor:
`responsabilidad_personal` sola. Queda avisar al mantenedor de que reactive
la skill `user:email-triage` (`cambios.md`, punto 13).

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

## Recorte del plan (mantenedor, 30-12-2026, 10:03)

Con el coste medido en la tanda de 20 (4.794 créditos; unos 240 por lote con
todo incluido), el plan del diseño no cabe en el bono. El mantenedor lo
sustituye por este, **con seis lotes de desarrollo ya vistos**; el recorte se
decide por coste, no por lo que dijeran esos seis lotes, pero quien lo lea
tiene que saber que no se decidió a ciegas:

1. Tope de B: 34.000 créditos, con los 6.042 ya gastados.
2. Seguidos y con ocho a la vez como máximo: lotes 07 a 15 de desarrollo con
   los cuatro modelos (36); pasada 2 de los lotes 01 a 06 con los cuatro
   (24); lotes 01 a 04 sin el párrafo repetido en las instrucciones, con
   Claude Opus 5.6 y Gemini 4 Neon (8), comparado con lo que cambia entre las
   pasadas 1 y 2 de esos mismos lotes.
3. Fuera: los bancos de 120 y del lector, la pasada 3 y los otros
   experimentos. **Por eso no hay comparación con los bancos públicos ni con
   las mediciones anteriores** de `docs/mediciones-evaluadores.md`.
4. Después, análisis de desarrollo y como mucho tres propuestas. La reserva
   (40 lotes, una sola vez) espera a que el mantenedor dé el contador.
5. Mirar en el análisis los fallos de `READING_LATER` en correos firmes y
   decir si la causa es la aritmética, la redacción o el nivel esperado.
6. La directora trabaja a la vez en G: el contador ya no separa el gasto de
   B, que se calcula a 240 créditos por lote.

Del diseño original quedan sin responder, por tanto: la comparación entre
bancos, la repetición con tres pasadas (hay dos, y solo en 6 de 15 lotes) y
los experimentos que no son el del párrafo.

## Tanda de 68 lotes (30-12-2026, 10:04 a 10:53)

Mismo mensaje que en la tanda de 20. Ocho evaluadores a la vez, reponiendo
cada uno que acababa: 49 minutos de reloj, ningún lanzamiento fallido. **Han
llegado los 68**, con el modelo y el esfuerzo pedidos.

| Modelo | Lotes | Tiempo por lote, de lanzado a inactivo (mediana; mínimo a máximo) |
|---|---|---|
| Claude Opus 5.6 | 19 | 3,9 min; 2,1 a 4,6 |
| Claude Sonnet 5.6 | 15 | 3,7 min; 2,0 a 4,2 |
| GPT-6.3 Astra | 15 | 4,6 min; 2,4 a 5,2 |
| Gemini 4 Neon | 19 | 9,3 min; 6,7 a 13,6 |

Los tiempos son ahora los del registro de la directora (lanzamiento y aviso
de fin), no los que declara cada evaluador.

Órdenes (`DIR` son las carpetas exportadas; `analisis/` va en el fichero
adjunto del chat, porque lee los veredictos guardados):

```bash
python3 scripts/medir_delegado.py importar DIR/v2-desarrollo MODELO --guardar VEREDICTOS/desarrollo/MODELO.json
python3 scripts/medir_delegado.py importar DIR/exp-sin-parrafo MODELO --guardar VEREDICTOS/exp/MODELO.json
python3 analisis/a_recuentos.py     # recuentos y rechazos
python3 analisis/b_acierto.py       # acierto, diferencias, repetición, acuerdo
python3 analisis/c_criterios.py     # criterios
python3 analisis/d_experimento.py   # experimento del párrafo
python3 analisis/e_fallos.py        # tipos de fallo
```

**Experimento.** Las instrucciones repiten 30 veces, una por criterio, un
mismo párrafo de 329 caracteres. En la variante queda una sola vez, como
instrucción común a todas las preguntas, y cada criterio lleva solo su
pregunta: 9.476 caracteres menos, de 35.670. Los lotes son los mismos
ficheros `lote-01.md` a `lote-04.md`. Que «el párrafo repetido» sea ese es
una suposición mía: el encargo no lo cita.

**Declaraciones.** Ninguno de los 68 declara skills, red, memoria, navegador
ni otros agentes, ni haber abierto ficheros que no sean sus dos adjuntos y el
suyo. Incidencias que declaran:

- Uno de Gemini 4 Neon (pasada 1, `lote-11`) tuvo un error de fichero no
  encontrado, **listó su carpeta de trabajo y buscó por nombre sus dos
  adjuntos**; declara no haber abierto nada más. No lo he descartado, porque
  no declara haber abierto otra cosa; si el mantenedor lo cuenta como tal, se
  repite ese lote (uno, 240 créditos).
- Tres intentos fallidos de importar `jsonschema`, sin instalar nada.
- Siete evaluadores corrigieron a mano una o varias evidencias o ecos (uno de
  Claude Opus 5.6, seis evidencias en un lote). Ninguno declara haberlo hecho
  con un script.
- Uno de Claude Opus 5.6 avisa de que en dos correos cortados contó la marca
  de corte como última palabra del eco.
- Dos de Claude Opus 5.6 añadieron un `razon_no_aplica` vacío que su
  comprobación de JSON echó en falta.

## Análisis de desarrollo

Todo sale de `v2-desarrollo`: 144 correos, 108 sin F, 68 de ellos firmes. El
saneado deja uno sin texto, y es firme y sin F: quedan **107 evaluables, 67
firmes y 40 no firmes**. Cifra principal, la de los firmes (cambio posterior
al piloto). Los intervalos son al 95 %, remuestreando correos (10.000
réplicas, semilla fija), y cada correo cuenta la media de sus pasadas. Con 67
correos, el intervalo de la diferencia entre dos modelos tiene entre 6 y 9
puntos a cada lado: una diferencia menor no se ve.

### Respuestas y rechazos

Ninguna respuesta falta, ninguna llega cortada y no hay ids repetidos ni
ajenos, en ninguna pasada ni modelo. Fallos de eco: 0 en los cuatro (el
`lote-01` de GPT-6.3 Astra no cuenta, por decisión del mantenedor).

| Modelo | Pasada 1: con propuesta, de 144 | Dudas en cortados (21) | Dudas en los demás (123) | Esquema | Pasada 2: con propuesta, de 60 | Dudas en cortados (12) | Dudas en los demás (48) | Esquema |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 132 | 7 | 4 | 0 | 54 | 3 | 2 | 0 |
| Claude Sonnet 5.6 | 136 | 3 | 2 | 2 | 55 | 0 | 0 | 4 |
| GPT-6.3 Astra | 143 | 0 | 0 | 0 | 59 | 0 | 0 | 0 |
| Gemini 4 Neon | 131 | 7 | 5 | 0 | 55 | 3 | 1 | 0 |

- En cada casilla falta además el correo sin texto (`texto_no_evaluable`),
  que no es un rechazo del modelo.
- «Esquema» es `esquema_no_conforme`: en las seis filas falta un
  `razon_no_aplica` obligatorio. Solo le pasa a Claude Sonnet 5.6, en tres
  lotes.
- GPT-6.3 Astra no declara dudas nunca, tampoco en los 21 correos cortados.
  No es necesariamente una virtud: es el modelo que menos acierta (abajo).

### Acierto sin F

| Modelo | Firmes (67) | Todos (107) | No firmes (40) | Pasada 1, firmes, sin promediar | Punta a punta, firmes |
|---|---|---|---|---|---|
| Claude Opus 5.6 | 82,8 % [73,4–92,2] | 76,7 % [68,4–84,5] | 66,7 % | 52 de 63 | 77,6 % |
| Claude Sonnet 5.6 | 83,1 % [73,8–92,3] | 73,3 % [64,8–81,4] | 57,5 % | 54 de 65 | 80,6 % |
| GPT-6.3 Astra | 78,4 % [67,9–87,3] | 68,7 % [59,8–77,1] | 52,5 % | 53 de 67 | 79,1 % |
| Gemini 4 Neon | 80,3 % [70,5–89,4] | 74,5 % [66,3–82,7] | 64,5 % | 52 de 64 | 77,6 % |

- Las tres primeras columnas cuentan solo correos con propuesta. «Punta a
  punta» cuenta como fallo el correo rechazado (pasada 1, 67 correos): con
  esa cuenta los cuatro quedan entre 77,6 % y 80,6 %, porque el que más
  rechaza es el que más acierta en lo que acepta.
- **En los firmes, ningún par de modelos se distingue**: los seis intervalos
  de la diferencia correo a correo incluyen el cero. La mayor es Claude Opus
  5.6 menos GPT-6.3 Astra, +5,5 puntos [−2,3, +14,1].
- En todos los correos, una de las seis diferencias excluye el cero al 95 %:
  Claude Opus 5.6 menos GPT-6.3 Astra, +8,3 [+1,0, +15,5]. Con la corrección
  por seis comparaciones (99,2 %) lo incluye: [−1,0, +18,0]. No lo doy por
  distinguido.
- La hipótesis de que Claude Opus 5.6 saca más ventaja en los no firmes no se
  sostiene: +7,5 puntos [−2,2, +17,1] sobre la media de los otros tres en no
  firmes, +2,9 [−2,6, +9,0] en firmes. Los dos intervalos incluyen el cero.

Por nivel esperado, en firmes:

| Nivel esperado | Correos | Claude Opus 5.6 | Claude Sonnet 5.6 | GPT-6.3 Astra | Gemini 4 Neon |
|---|---|---|---|---|---|
| `REVIEW` | 24 | 90,5 % | 91,3 % | 95,8 % | 93,5 % |
| `READING_LATER` | 8 | 50,0 % [12,5–87,5] | 37,5 % [0–75,0] | 50,0 % [12,5–87,5] | 37,5 % [0–75,0] |
| `ARCHIVE` | 35 | 85,7 % | 88,2 % | 72,9 % [58,6–85,7] | 81,4 % |

**`READING_LATER` es el nivel que falla, en los cuatro modelos por igual**, y
con 8 correos el intervalo no dice más que eso. Con los 11 de desarrollo
(firmes y no), entre 27,3 % y 36,4 %. En `ARCHIVE`, GPT-6.3 Astra queda por
debajo: sube a `REVIEW` correos que los demás archivan (7 de las 15 filas de
ese tipo de fallo son suyas).

### Repetición y acuerdo

| Modelo | Mismo nivel en las dos pasadas (lotes 01 a 06) | Diferencia de puntuación: mediana, percentil 90, máxima |
|---|---|---|
| Claude Opus 5.6 | 48 de 52 (92,3 % [84,6–98,1]) | 2; 4; 13 |
| Claude Sonnet 5.6 | 49 de 54 (90,7 % [83,3–98,1]) | 0; 3; 12 |
| GPT-6.3 Astra | 56 de 59 (94,9 % [88,1–100]) | 0; 5; 9 |
| Gemini 4 Neon | 48 de 53 (90,6 % [81,1–98,1]) | 1; 6; 11 |

Entre uno de cada veinte y uno de cada diez correos cambia de nivel al
repetir el mismo lote con el mismo modelo. Es el suelo de ruido con el que
hay que leer todo lo demás. (Aquí decía que las diferencias entre modelos son
del mismo tamaño. Corregido al cerrar: en acierto no se distinguen, pero en
nivel dos modelos discrepan alrededor del doble que un modelo consigo mismo;
ver «Cierre».)

De los 100 correos sin F con propuesta de los cuatro en la pasada 1, los
cuatro dan el mismo nivel en 69, y ese nivel es el esperado en 60. Los cuatro
fallan en 14, y en 9 de esos 14 fallan con el mismo nivel. **Esos fallos
compartidos no son del modelo**: vienen de los criterios, de la aritmética o
del nivel esperado.

### Criterios

- Entre pasadas cambia de media el 5,8 % de los veredictos de un criterio.
  Los que más: `forward_backward_flow` (14,7 %),
  `argument_screens_off_authority` (13,8 %), `hug_the_query` (12,8 %) y
  `densidad_informativa` (12,4 %). Los cinco primeros concentran el 36 % de
  los cambios. Entre modelos, esos mismos cuatro difieren en el 42 % al 50 %
  de los correos.
- Quitar un criterio, repuntuando la pasada 1 (259 filas firmes, 416 en
  total, 218 pares de repetición): solo mejoran algo
  `argument_screens_off_authority` (+3 firmes, +6 todos, +3 repetición),
  `entangled_truths` (+2, +3, +3) y `cached_thought` (+1, +3, +1). Los que
  más duele quitar: `evidencia_filtrada` (−8, −7), `forward_backward_flow`
  (−7, −7), `agente_estrategico` (−7, −6), `urgencia_real_vs_fabricada` (−6,
  −8) y `sorpresa_bayesiana` (−6, −4).
- **Puntuar solo con los 13 core empeora**: 199 de 259 en firmes (−12) y 283
  de 416 en todos (−23); correo a correo, −5,6 puntos [−11,2, −0,4] y −6,2
  [−11,0, −1,8]. Yo esperaba lo contrario; los 17 criterios que no son core
  aportan.

### Experimento del párrafo repetido

40 correos (lotes 01 a 04), 32 sin F, 21 firmes.

| Modelo | Cambian de nivel entre pasada 1 y pasada 2 | Entre la variante y la pasada 1 | Entre la variante y la pasada 2 | Aciertos en firmes: pasada 1, pasada 2, variante | Dudas: pasada 1, pasada 2, variante |
|---|---|---|---|---|---|
| Claude Opus 5.6 | 3 de 34 | 3 de 34 | 3 de 33 | 16 de 19, 15 de 18, 14 de 19 | 3, 4, 4 |
| Gemini 4 Neon | 4 de 36 | 2 de 35 | 2 de 35 | 16 de 19, 14 de 19, 16 de 18 | 3, 3, 4 |

Quitar la repetición cambia lo mismo que repetir el lote sin tocar nada. El
exceso de cambio sobre el de las dos pasadas es +3,0 puntos [−6,1, +12,1] en
Claude Opus 5.6 y −2,9 [−7,1, 0,0] en Gemini 4 Neon. **No se detecta efecto**,
que no es lo mismo que demostrar que no lo hay: con 40 correos, en Claude
Opus 5.6 solo se vería un exceso de más de unos 9 puntos.

## Los fallos de `READING_LATER` y de los demás niveles

En los lotes 01 a 06 se confirma la cuenta del mantenedor: 18 fallos en
firmes sin F, 12 de `READING_LATER`. Con los 15 lotes (pasada 1) son 48 filas
falladas en 18 correos; 6 correos los fallan los cuatro modelos, 4 los fallan
tres, 4 dos y 4 uno. De las 48, 18 son de los 8 correos de `READING_LATER`.

Órdenes: `python3 analisis/e_fallos.py`, `python3 analisis/h_reglas.py`,
`python3 analisis/g_simular.py`, `python3 analisis/k_interes.py`. Las
variantes se puntúan con `triage_helpers.cmd_scoring_dispatch` sobre una
configuración cambiada en memoria, que es lo que hace
`scripts/simular_scoring.py`; se usan su `aplicar` y sus variantes de serie.
Su línea de órdenes solo admite `--eje` y `--rango`, así que los umbrales y
los criterios desactivados no salen de ella tal cual.

**No hay una causa, hay cuatro patrones**, y ningún cambio de aritmética de
los probados arregla `READING_LATER` entero: bajar el tope de
`calidad_epistemica` a 3, 5 o 7 pierde entre 4 y 9 aciertos firmes; subir el
umbral de `REVIEW` a 6 u 8 pierde 3; rebajar o quitar la regla de envío
masivo pierde 6; abrir `valor_decisional` a −3 o −5 gana 0 y 2 en firmes pero
deja los aciertos de `READING_LATER` en 8 y 6 de 32; las dos variantes de
serie (opción 2a y 2b) pierden 1 y 3.

| Patrón (filas en firmes; en todos) | Qué se ve | Qué lo explica mejor | Qué dato lo distinguiría |
|---|---|---|---|
| Esperado `READING_LATER`, sale `REVIEW` (10; 17) | En 13 de las 17 filas el evaluador da `valor_decisional` de 5 o más; puntuación mediana 17, mínima 9. Ningún umbral ni rango lo mueve. En las otras 4, valor y presión son 0 y sube solo por `calidad_epistemica` | **Redacción** en las 13: los criterios preguntan si hay un plazo y si cambia algo concreto, no qué se pierde si se deja pasar. **Aritmética** en las 4: un eje que no mide si el correo le importa al perfil llega solo a `REVIEW` | Reevaluar esos correos con una redacción que pregunte por el coste de no actuar: si el veredicto cambia, es la redacción. Si el mantenedor, al releerlos sin ver el nivel, también los pone en `REVIEW`, es el nivel esperado |
| Esperado `READING_LATER`, sale `ARCHIVE` (8; 13) | Casi todos son boletines afines: 11 de 13 filas llevan la regla de envío masivo y 12 tienen valor y presión en 0. El boletín sale de −7 (regla y `evidencia_filtrada`), su `valor_decisional` es negativo y se recorta a 0, y solo llega a la banda 0 a 3 si `calidad_epistemica` da entre 7 y 10 | **Aritmética**, pero de estructura y no de un número: que un boletín afín quede para leer depende solo de lo bien argumentado que esté, no de la afinidad. Quitar la regla manda a `REVIEW` los que hoy aciertan | Que el mantenedor diga si un boletín afín y flojo es `READING_LATER` o `ARCHIVE`. Si es `ARCHIVE`, el fallo es del nivel esperado y no hay nada que arreglar |
| Esperado `ARCHIVE`, sale `READING_LATER` (9; 21) | 20 de 21 filas con valor y presión en 0; puntuación mediana 0, máxima 3 | **Aritmética**: un correo sin nada a favor ni en contra suma 0, y 0 ya es `READING_LATER` | Ya está: es la propuesta 1 |
| Esperado `ARCHIVE`, sale `REVIEW` (15; 37) | 8 de las 15 filas firmes son correos en copia, 4 de urgencia fabricada. En 20 de 37 valor y presión son 0 y sube por `calidad_epistemica`; en 13 el evaluador da valor de 5 o más. GPT-6.3 Astra pone 7 de las 15 | **Redacción**: ningún criterio pregunta si al perfil le toca actuar. La aritmética sola (propuesta 3) los deja en `READING_LATER`, que sigue siendo fallo | Comprobado: el lote da de cada correo solo remitente, asunto y texto, sin destinatarios; el evaluador solo sabe que el perfil va en copia si el texto lo dice. Lo distinguiría reevaluar esos correos con los destinatarios a la vista, o con un criterio que lo pregunte |

Los otros 6 fallos firmes son de `REVIEW` que baja: 4 filas son un solo
correo, que fallan los cuatro modelos, y las otras 2 son de correos en copia.
Con tan pocos no hay patrón.

Por familia, en firmes y pasada 1, los fallos se concentran en los correos en
copia (19 de 36 filas), urgencia fabricada (8 de 32) y boletines (7 de 40).
Seguridad e imitaciones (2 de 49) y contenido ya sabido (1 de 44) casi no
fallan.

## Propuestas (elegidas solo con desarrollo)

Orden: `python3 analisis/i_propuestas.py`. Base: 211 de 259 filas firmes, 306
de 416 en total, 201 de 218 pares con el mismo nivel al repetir. Por nivel,
los aciertos van como `REVIEW`/`READING_LATER`/`ARCHIVE`.

| Propuesta | Firmes | Por nivel, firmes (base 84/14/113) | Todos | Repetición | Diferencia correo a correo, firmes; todos | Errores graves: firmes; todos (base 12; 25) |
|---|---|---|---|---|---|---|
| 1. `READING_LATER` desde 1 punto, no desde 0 (`tiers.reading_later: 1`) | 216 (gana 7, pierde 2) | 84/12/120 | 315 (gana 11, pierde 2) | 202 | +1,9 [−0,7, +4,9]; +2,1 [+0,2, +4,4] | 14; 29 |
| 2. Desactivar `argument_screens_off_authority` | 214 (gana 6, pierde 3) | 81/14/119 | 312 (gana 11, pierde 5) | 204 | +1,1 [−1,9, +4,1]; +1,4 [−0,7, +3,7] | 12; 25 |
| 3. `REVIEW` exige valor, presión o una regla a favor; si no, `READING_LATER` | 212 (gana 4, pierde 3) | 81/18/113 | 305 (gana 4, pierde 5) | 206 | +0,4 [−2,2, +3,4]; −0,2 [−2,1, +1,9] | 12; 25 |
| 1 y 2 | 212 | 81/9/122 | 314 | 206 | +0,4 [−3,4, +4,5]; +1,9 [−1,2, +4,9] | 17; 32 |
| 1 y 3 | 217 | 81/16/120 | 314 | 206 | +2,2 [−1,5, +6,7]; +1,9 [−0,9, +4,9] | 14; 29 |
| 2 y 3 | 218 | 81/18/119 | 315 | 204 | +2,6 [−0,7, +6,3]; +2,1 [−0,5, +4,9] | 12; 25 |
| 1, 2 y 3 | 216 | 81/13/122 | 317 | 206 | +1,9 [−2,2, +6,3]; +2,6 [−0,5, +5,8] | 17; 32 |

- **Errores graves** (añadido a las 11:47 por encargo del mantenedor): filas
  con `REVIEW` o `READING_LATER` esperado que salen `ARCHIVE`. La base son 12
  en firmes (4 de `REVIEW` y 8 de `READING_LATER`, en 4 correos) y 25 en
  todos (12 y 13, en 10 correos). La propuesta 1 los sube a 14 y 29: en
  `READING_LATER`, de 8 a 10 en firmes y de 13 a 15 en todos, y además 2 de
  `REVIEW` no firmes. La 2 y la 3 no añaden ninguno; la 1 con la 2 los lleva
  a 17 y 32. A cambio, la 1 es la que más reduce lo que se queda en la
  bandeja sin deber (`ARCHIVE` que no se archiva: de 24 a 17 en firmes y de
  58 a 47 en todos). Archivar de más no cuesta lo mismo que dejar de más:
  con esa cuenta, la 1 deja de ser la primera candidata.
- En este apartado «propuesta 3» es la mía; P3 es la capa del ensayo.
- **Ninguna mejora los firmes fuera del ruido.** Solo la 1, y solo en todos
  los correos, tiene un intervalo que excluye el cero, y por poco.
- Lo que empeoran: la 1 quita 2 aciertos de `READING_LATER`; la 2 y la 3
  quitan 3 de `REVIEW` cada una. La 1 y la 2 juntas se estorban (9 aciertos
  de `READING_LATER`, de 14).
- La 3 no es un cambio de configuración: hay que tocar el código del
  scoring. La 1 y la 2 son una línea de `config.yaml` cada una.
- Se han probado unas 25 variantes con 107 correos y se enseñan las tres
  mejores: en la reserva saldrán peor que aquí. Queda fijado antes de mirarla
  que se comprobarán estas siete filas, con este mismo script y una sola vez.
- Lo que más fallos explica no es simulable: la redacción de los criterios de
  plazo y de valor, y la falta de uno que pregunte si al perfil le toca
  actuar. Eso pide otra medición con evaluadores, no una propuesta de las
  tres.

## Ensayo P3 en desarrollo: fijado antes de lanzar (30-12-2026, 11:49)

Encargo del mantenedor (11:47; contador 71.500, tope de B 42.000). La reserva
sigue sin abrir. Para no confundir nombres: **P3** es la capa
`config-ensayo-p3.yaml` del repositorio; **propuesta 3** es la mía del
apartado «Propuestas». El lote 11 de Gemini 4 Neon vale y no se repite
(mantenedor).

### Qué se mide

- Copia del repositorio en `1b4d5f4` con la capa fusionada en su
  `config.yaml` mediante `triage_helpers._fusiona_config_ensayo`. Comprobado:
  30 criterios activos y 13 core; `banco.json` y los 15 lotes, idénticos a
  los de `v2-desarrollo` (`cmp`); `instrucciones.md` cambia (35.670 a 36.104
  caracteres; sha256 `0d78820e3793eb0e…`) y sigue sin nombrar niveles, el
  plugin ni el repositorio.
- 15 lotes con Claude Opus 5.6 y GPT-6.3 Astra (30), una pasada, el mismo
  mensaje y ocho a la vez. Primero el `lote-01` de los dos, para comprobar la
  importación; después, el resto.
- La capa cambia tres cosas a la vez: desactiva `forward_backward_flow`,
  `fake_justification` y `third_alternative`, y añade
  `razonamiento_dirigido`, `alternativas_reales` y
  `responsabilidad_personal`. **Lo que se mida es de la capa entera, no de la
  pregunta por la responsabilidad.** Para acercarse a esa pregunta se
  repuntuarán los mismos veredictos con `responsabilidad_personal`
  desactivado: eso da su efecto en la aritmética, no el que tenga sobre las
  demás respuestas del evaluador.

### Cómo se decide

Medida: acierto en correos firmes sin F, **correo a correo contra la pasada 1
del mismo modelo** (solo correos con propuesta en las dos), con intervalo al
95 % remuestreando correos (10.000 réplicas, la misma semilla). Después, lo
mismo con todos los correos.

Referencia de ruido: lo que cambia entre las pasadas 1 y 2 en los lotes 01 a
06, en los mismos correos. Dos números por modelo: la diferencia de acierto
en firmes entre pasada 2 y pasada 1, y la proporción de correos que cambian
de nivel (ya medida: 4 de 52 en Claude Opus 5.6 y 3 de 59 en GPT-6.3 Astra).

- **P3 mejora** si en los dos modelos el intervalo de la diferencia en firmes
  excluye el cero por arriba.
- **P3 empeora** si en alguno lo excluye por abajo.
- En otro caso, **no se distingue**. Además, si la proporción de correos que
  cambian de nivel entre P3 y la pasada 1 no supera a la de las dos pasadas
  (intervalo del exceso con el cero dentro, en los lotes 01 a 06), diré que
  la capa cambia lo mismo que repetir.

Se dan también, sin que decidan: los fallos en correos en copia (en la
pasada 1, con los cuatro modelos, 19 de 36 filas firmes), los errores graves
(esperado `REVIEW` o `READING_LATER` y sale `ARCHIVE`), los rechazos y el
reparto de respuestas de `responsabilidad_personal`.

Propondré llevar P3 a la reserva solo si, en los dos modelos, la diferencia
en firmes es positiva, los fallos en correos en copia bajan y los errores
graves no suben. Llevarla son 20 lotes más.

### Qué espero

- Que no se distinga. `solo_informativa` vale 0 puntos, y los correos en
  copia que hoy suben lo hacen por `calidad_epistemica` con valor y presión
  en 0: la respuesta nueva no les quita nada. Espero una diferencia en firmes
  de menos de 6 puntos en valor absoluto en los dos modelos.
- Que `asignada` y `compartida` suban algún correo que ya estaba bien
  arriba, sin cambiarlo de nivel.
- Sobre el cambio de `forward_backward_flow` y `fake_justification` por
  `razonamiento_dirigido` no tengo previsión: el primero es el criterio que
  más cambia entre pasadas (14,7 %) y a la vez uno de los que más duele
  quitar (−7 filas firmes).
- Me haría cambiar de opinión: que los fallos firmes en correos en copia
  bajen a la mitad o menos en los dos modelos.

### Tres reglas para `solo_informativa`, fijadas antes de ver los veredictos

Se simulan sobre los veredictos de P3, sin más evaluadores. «Regla a favor»
es una regla fija del scoring con puntos positivos.

| Regla | Qué hace cuando el veredicto es `solo_informativa` |
|---|---|
| S1, penalización | Resta 4 puntos a la puntuación (lo mismo que la regla de envío masivo) |
| S2, tope | El nivel no pasa de `READING_LATER`, salvo regla a favor. Nunca archiva |
| S3, archivo | Si además `valor_decisional` es 0, el nivel es `ARCHIVE`, salvo regla a favor |

De cada una se dará, por modelo y en firmes y en todos: aciertos ganados y
perdidos contra P3 sin regla y contra la pasada 1, aciertos por nivel y
errores graves. Lo que temo: que muchos boletines y avisos que hay que leer
salgan también como `solo_informativa`, y que S1 y S3 los archiven.

### Errores graves en las propuestas

A las siete filas de «Propuestas» se les añadirá la cuenta de errores graves
(esperado `REVIEW` o `READING_LATER`, sale `ARCHIVE`), en firmes y en todos,
porque archivar de más no cuesta lo mismo que dejar de más en la bandeja. No
se cambia ningún nivel del banco: si un boletín afín y flojo se lee o se
archiva queda como pregunta para el informe.

## Ensayo P3 en desarrollo: resultados (30-12-2026, 11:50 a 12:12)

Órdenes (la copia con la capa fusionada es `repo-p3`; `analisis/` va en el
fichero adjunto del chat):

```bash
python3 scripts/medir_delegado.py exportar DIR/p3-desarrollo --banco v2 --ids IDS   # desde repo-p3; IDS, los de DIR/v2-desarrollo/banco.json
python3 scripts/medir_delegado.py importar DIR/p3-desarrollo MODELO --guardar VEREDICTOS/p3/MODELO.json
python3 analisis/l_p3.py      # todo este apartado
python3 analisis/m_graves.py  # errores graves de las siete filas de «Propuestas»
```

**Han llegado los 30 lotes**, con el modelo y el esfuerzo pedidos, ocho a la
vez y sin lanzamientos fallidos: 22 minutos de reloj. Tiempo por lote, de
lanzado a inactivo: Claude Opus 5.6, mediana 4,0 min (2,4 a 4,4); GPT-6.3
Astra, 4,5 min (2,1 a 4,9). La importación se comprobó con el `lote-01` de
los dos antes de lanzar los otros 28: funciona, cada fila trae 30 veredictos
con los tres criterios nuevos, y repuntuar con la configuración fusionada
reproduce los 277 niveles guardados.

| Modelo | Con propuesta, de 144 | Dudas en cortados (21) | Dudas en los demás (123) | Otros rechazos |
|---|---|---|---|---|
| Claude Opus 5.6 | 134 | 7 | 2 | 0 |
| GPT-6.3 Astra | 143 | 0 | 0 | 0 |

Ninguna respuesta falta ni llega cortada; 0 fallos de eco.

**Declaraciones.** Ninguno de los 30 declara skills, red, memoria, navegador
ni otros agentes, ni ficheros que no sean sus dos adjuntos y el suyo.
Incidencias: dos intentos fallidos de importar `jsonschema` (GPT-6.3 Astra);
cinco evaluadores corrigieron a mano algo (un criterio sin rellenar, tres
evidencias, un eco, un nombre en un resumen y un `razon_no_aplica` que
faltaba); varios de Claude Opus 5.6 releyeron con `sed` líneas que la
herramienta de lectura les recortó, y seis comprobaron así que la marca de
corte de un correo estaba en su lote. Dos de Claude Opus 5.6 comprobaron con
Python que cada eco tiene ocho palabras: no copia ni corrige, pero va más
allá de «comprobar que el JSON es válido». Uno buscó con `grep` en su lote
espacios y apóstrofos tipográficos.

### P3 contra la pasada 1

Correos sin F con propuesta en las dos mediciones del mismo modelo.

| Modelo | Firmes: pasada 1, P3 | Diferencia en firmes | Todos: pasada 1, P3 | Diferencia en todos | Errores graves en firmes: pasada 1, P3 | En todos |
|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 51 y 47 de 62 (gana 1, pierde 5) | −6,5 [−14,5, 0,0] | 77 y 70 de 100 | −7,0 [−14,0, 0,0] | 3 y 5 | 7 y 7 |
| GPT-6.3 Astra | 53 y 47 de 67 (gana 0, pierde 6) | −9,0 [−16,4, −3,0] | 74 y 70 de 107 | −3,7 [−9,3, +1,9] | 2 y 3 | 5 y 5 |

Referencia de ruido, lotes 01 a 06:

| Modelo | Acierto en firmes, pasada 2 menos pasada 1 | Cambian de nivel entre pasadas 1 y 2 | Entre P3 y pasada 1 | Exceso de P3 sobre repetir |
|---|---|---|---|---|
| Claude Opus 5.6 | 0,0 (25 correos) | 3 de 51 | 10 de 51 | +13,7 [+5,9, +23,5] |
| GPT-6.3 Astra | −3,6 [−10,7, 0,0] (28 correos) | 3 de 59 | 5 de 59 | +3,4 [−5,1, +11,9] |

**Con la regla fijada, P3 empeora**: en GPT-6.3 Astra el intervalo de la
diferencia en firmes excluye el cero por abajo; en Claude Opus 5.6 lo toca.
En Claude Opus 5.6 la capa cambia de nivel más correos que repetir el lote;
en GPT-6.3 Astra no se distingue de repetir. Es una sola pasada: la
diferencia lleva dentro el ruido entre pasadas.

Lo que yo esperaba (menos de 6 puntos en valor absoluto en los dos) no se
cumple: −6,5 y −9,0.

- **Los fallos en correos en copia no bajan**: en firmes, 4 y 4 de 9 en
  Claude Opus 5.6; 5 y 6 de 9 en GPT-6.3 Astra.
- **La capa sube correos**: entre los sin F que cambian de nivel, suben 15 y
  bajan 2 en Claude Opus 5.6; suben 8 y bajan 3 en GPT-6.3 Astra. En GPT-6.3
  Astra los `ARCHIVE` firmes que acaban en `READING_LATER` pasan de 2 a 7.
- **`responsabilidad_personal` por sí sola mueve poco, y hacia peor**:
  desactivarla sobre los mismos veredictos cambia 2 correos de 134 y 3 de
  143, y devuelve 1 y 3 aciertos firmes. El resto de la pérdida (−4,8 y −4,5
  puntos en firmes, con el cero dentro o en el borde) viene del cambio de
  `forward_backward_flow` y `fake_justification` por `razonamiento_dirigido`
  y de `alternativas_reales`, o del ruido; con una pasada no se separan.
- **`solo_informativa` no separa lo que se archiva de lo que se lee**:

| Respuesta, correos sin F | Claude Opus 5.6 (103) | GPT-6.3 Astra (107) |
|---|---|---|
| `solo_informativa` | 71 | 73 |
| `compartida` | 14 | 11 |
| `asignada` | 18 | 23 |

  En los correos en copia sale `solo_informativa` en 11 de 12 con los dos
  modelos, que es lo que se buscaba. Pero también sale en los 11 de
  `READING_LATER`, y en 13 de 36 (Claude Opus 5.6) y 20 de 39 (GPT-6.3 Astra)
  de los de `REVIEW`. Y `asignada` sale en 8 y en 15 correos de `ARCHIVE`:
  una urgencia fabricada o una imitación también le dicen al perfil que le
  toca.

### Las tres reglas para `solo_informativa`

Los dos modelos juntos, en filas; correos sin F con propuesta en las dos
mediciones.

| Variante | Firmes, de 129 | Graves en firmes | Fallos en copia, firmes (18) | Todos, de 207 | Graves en todos | Fallos en copia, todos (24) |
|---|---|---|---|---|---|---|
| Pasada 1 (configuración actual) | 104 | 5 | 9 | 151 | 12 | 12 |
| P3 sin regla | 94 | 8 | 10 | 140 | 12 | 13 |
| S1, resta 4 puntos | 94 | 12 | 7 | 141 | 19 | 10 |
| S2, tope en `READING_LATER` | 86 | 8 | 14 | 126 | 12 | 17 |
| S3, archivo si el valor es 0 | 99 | 17 | 4 | 153 | 24 | 6 |

- **Ninguna recupera en firmes lo que pierde la capa.** S3 es la única que
  arregla los correos en copia (de 9 fallos a 4) y la que más acierta, pero
  triplica los errores graves en firmes (de 5 a 17) y deja en 0 los aciertos
  de `READING_LATER`: archiva todo lo que es para leer.
- S1 no acierta más que P3 sin regla, añade 4 graves en firmes y también
  deja en 0 los aciertos de `READING_LATER`. S2 no
  archiva nada, pero baja a `READING_LATER` correos de `REVIEW` y empeora los
  de en copia, que esperaban `ARCHIVE`.
- Por modelo, contra la pasada 1 y en firmes: S1, −8,1 [−16,1, 0,0] y −7,5
  [−16,4, +1,5]; S2, −11,3 [−21,0, −3,2] y −16,4 [−26,9, −6,0]; S3, −4,8
  [−14,5, +4,8] y −3,0 [−13,4, +7,5] (Claude Opus 5.6 y GPT-6.3 Astra).
- Lo que temía se cumple: la respuesta marca casi todo lo que no pide nada,
  no solo los correos en copia. Una regla que cuelgue solo de
  `solo_informativa` no puede separar el boletín que se lee del aviso que se
  archiva.

## Qué propongo comprobar en la reserva

Escrito sin haber abierto la reserva.

1. **Los 10 lotes de `v2-reserva` con los cuatro modelos (40), una pasada**,
   con la configuración actual y el mismo mensaje. Da las cifras del
   documento: acierto en firmes y en todos, diferencias entre modelos,
   rechazos y `READING_LATER`.
2. **Las siete filas de «Propuestas»**, con `analisis/m_graves.py` y sin
   tocar nada: aciertos ganados y perdidos y errores graves. Con 45 correos
   firmes sin F la reserva no puede confirmar una mejora de 1 a 3 puntos;
   solo puede desmentirla. Diré que una propuesta **no se sostiene** si en la
   reserva la diferencia en firmes es negativa o los errores graves suben.
   Las candidatas que no añaden graves en desarrollo son la 2 y la 2 con la
   3; la 1 añade 2 en firmes y 4 en todos.
3. **P3 no merece ir a la reserva.** No cumple ninguna de las tres
   condiciones fijadas: la diferencia en firmes es negativa en los dos
   modelos, los fallos en copia no bajan y los graves en firmes suben. Son 20
   lotes (unos 4.800 créditos) que además no caben: con la reserva, B
   llegaría a unos 39.200 de 42.000.
4. **S1, S2 y S3 tampoco**: necesitan veredictos de P3 en la reserva y en
   desarrollo ninguna mejora la pasada 1.
5. Lo que sí propondría medir, fuera de la reserva y con evaluadores, cuando
   haya bono: `responsabilidad_personal` sola, sin cambiar los otros
   criterios, y con los destinatarios a la vista en el lote. Es lo único que
   separaría el efecto de la pregunta del efecto del resto de la capa.

Para el informe queda la pregunta del mantenedor: si un boletín afín y flojo
se lee o se archiva. No se ha cambiado ningún nivel del banco.

## Reserva: fijado antes de lanzar (30-12-2026, 12:52)

Encargo del mantenedor (12:51; contador 80.417 de 105.000, con G dentro; el
tope de B sigue en 42.000).

- **Qué se lanza:** los 10 lotes de `v2-reserva` con los cuatro modelos (40),
  configuración actual, una pasada, el mismo mensaje y ocho a la vez. Sin P3
  ni sus reglas.
- **Relanzar:** solo si una respuesta falta o llega cortada, y se apunta. Una
  respuesta completa no se repite, aunque el resultado sorprenda.
- **Candidata principal: la 2 con la 3** (desactivar
  `argument_screens_off_authority` y exigir valor, presión o una regla a
  favor para `REVIEW`). Es la que más acierta en desarrollo, 218 de 259 filas
  firmes, sin añadir errores graves. **Segunda: la 2 sola.** Las otras cinco
  filas son informativas: con siete filas, alguna saldrá bien por azar.
- **Criterio:** una propuesta **no se sostiene** si en la reserva la
  diferencia en firmes contra la configuración actual es negativa o si suben
  los errores graves. Si aguanta, se escribirá «no desmentida», nunca
  «confirmada»: con 45 correos firmes sin F la reserva no puede confirmar una
  mejora de 1 a 3 puntos.
- **Una columna más**, además de aciertos y errores graves: correos de
  `REVIEW` que acaban en `READING_LATER`. No son archivados por error, pero
  tampoco son gratis. En desarrollo (filas; firmes y todos):

| Fila | `REVIEW` que acaba en `READING_LATER`: firmes; todos |
|---|---|
| Configuración actual | 2; 10 |
| 1 | 2; 8 |
| 2 | 5; 15 |
| 3 | 5; 15 |
| 1 y 2 | 5; 13 |
| 1 y 3 | 5; 13 |
| 2 y 3 | 5; 16 |
| 1, 2 y 3 | 5; 14 |

- Con la reserva no se proponen ajustes nuevos ni se cambian pesos, umbrales
  ni niveles.
- `responsabilidad_personal` sola no se mide: queda escrita como prueba
  futura.
- Lo que se dará de la reserva: recuentos y rechazos (dudas en cortados y en
  los demás), acierto sin F en firmes y en todos con su intervalo,
  diferencias entre modelos correo a correo, acierto por nivel con
  `READING_LATER` aparte, tipos de fallo y las siete filas. No hay repetición
  en la reserva: es una pasada.

## Reserva: resultados (30-12-2026, 12:52 a 13:23)

El apartado anterior se subió a las 12:52:08 (commit `7f583a2`); el primer
evaluador de la reserva se lanzó a las 12:52:27.

Órdenes: las de `importar` del principio de «Tanda de 68 lotes», con
`DIR/v2-reserva` y `VEREDICTOS/reserva`, y `python3 analisis/r_reserva.py`
para todo este apartado. El detalle y las tablas completas están en
[`datos/B/mediciones-multimodelo.md`](datos/B/mediciones-multimodelo.md).

**Han llegado los 40 lotes**, con el modelo y el esfuerzo pedidos, ocho a la
vez, en 31 minutos de reloj. **No se relanzó ninguno**: no faltó ni se cortó
ninguna respuesta. 0 fallos de eco. Tiempo por lote (mediana): Claude Sonnet
5.6, 3,4 min; Claude Opus 5.6, 3,7; GPT-6.3 Astra, 4,5; Gemini 4 Neon, 10,3.

La reserva tiene 96 correos, 70 sin F (45 firmes), 8 cortados y ninguno sin
texto.

| Modelo | Con propuesta, de 96 | Dudas en cortados (8) | Dudas en los demás (88) | Esquema | Acierto en firmes | Acierto en todos |
|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 90 | 5 | 1 | 0 | 39 de 43, 90,7 % [81,4–97,7] | 49 de 65, 75,4 % [64,6–86,2] |
| Claude Sonnet 5.6 | 91 | 1 | 2 | 2 | 41 de 44, 93,2 % [84,1–100] | 54 de 68, 79,4 % [69,1–88,2] |
| GPT-6.3 Astra | 95 | 0 | 0 | 1 | 41 de 45, 91,1 % [82,2–97,8] | 53 de 70, 75,7 % [65,7–85,7] |
| Gemini 4 Neon | 90 | 4 | 2 | 0 | 41 de 44, 93,2 % [84,1–100] | 51 de 66, 77,3 % [66,7–86,4] |

- **Ningún par de modelos se distingue**, ni en firmes ni en todos: las doce
  diferencias incluyen el cero. Claude Opus 5.6 no queda por delante.
- En firmes la reserva sale más alta que desarrollo (91 % a 93 % frente a
  78 % a 83 %), con intervalos que se solapan. La mezcla no es la misma: 2 de
  45 firmes esperan `READING_LATER`, frente a 8 de 67. No se ha medido si eso
  lo explica.
- `READING_LATER`: 1 de 2 en firmes con los cuatro modelos; con 2 correos no
  dice nada.
- No firmes (25 correos): entre 45,5 % y 54,2 %.

**Las siete filas.** Criterio fijado antes de abrir la reserva: no se
sostiene si la diferencia en firmes es negativa o suben los errores graves.
Filas de correo y modelo: 176 firmes, 269 en total. La regla sobre los graves
se aplicó a firmes y a todos.

| Fila | Aciertos firmes; todos | Diferencia en firmes | Graves: firmes; todos | `REVIEW` a `READING_LATER`: firmes; todos | Resultado |
|---|---|---|---|---|---|
| Configuración actual | 162; 207 | — | 5; 20 | 4; 8 | — |
| 1 | 164; 211 | +1,1 [0,0, +2,8] | 5; 23 | 4; 5 | no se sostiene |
| 2 (segunda) | 163; 211 | +0,6 [−1,7, +2,8] | 6; 21 | 3; 12 | no se sostiene |
| 3 | 161; 204 | −0,6 [−1,7, 0,0] | 5; 20 | 5; 11 | no se sostiene |
| 1 y 2 | 165; 214 | +1,7 [−1,1, +4,4] | 6; 25 | 3; 9 | no se sostiene |
| 1 y 3 | 163; 208 | +0,6 [−1,1, +2,2] | 5; 23 | 5; 8 | no se sostiene |
| **2 y 3 (principal)** | 163; 210 | +0,6 [−1,7, +2,8] | 6; 21 | 3; 13 | **no se sostiene** |
| 1, 2 y 3 | 165; 213 | +1,7 [−1,1, +4,4] | 6; 25 | 3; 10 | no se sostiene |

**Ninguna se sostiene.** La principal y la segunda ganan 1 acierto firme de
176 y añaden 1 error grave. La 3 sola pierde 1 acierto firme. Leída la regla
solo en firmes, la 1 y la 1 con la 3 quedarían como no desmentidas, pero
añaden 3 archivados por error en todos; eran filas informativas. Son
diferencias de una a tres filas. De la reserva no sale ninguna propuesta
nueva, y no se ha cambiado ningún peso, umbral ni nivel.

**Declaraciones.** Ninguno de los 40 declara skills, red, memoria, navegador
ni otros agentes, ni ficheros que no sean sus dos adjuntos y el suyo.
Incidencias: 8 lotes con alguna evidencia, cita o resumen corregido a mano;
2 intentos fallidos de importar `jsonschema`; 6 lotes de Gemini 4 Neon con un
script de validación propio que falló por sintaxis antes de funcionar; uno
de Claude Opus 5.6 contó con Python las palabras de cada eco.

## Cierre: documento, revisión y recálculo

- Documento: [`datos/B/mediciones-multimodelo.md`](datos/B/mediciones-multimodelo.md),
  sin nada reservado.
- **Recálculo de cinco cifras al azar.** Sorteadas entre 35 del documento con
  una semilla sacada del sha256 del propio documento
  (`analisis/z_cinco.py`), y recalculadas por otro camino
  (`analisis/z_recalculo.py`: lee los JSON de `importar --guardar`, las
  respuestas en bruto y los lotes, sin usar los scripts del análisis). Las
  cinco coinciden: acierto en firmes de desarrollo de Claude Opus 5.6
  (82,8 %) y de GPT-6.3 Astra (78,4 %); dudas de Claude Opus 5.6 en los
  cortados de la reserva (5 de 8); correos de la reserva que fallan los
  cuatro (8 de 63); cambio de `forward_backward_flow` entre pasadas (32 de
  218 pares, 14,7 %).
- **Revisión por un quinto modelo.** GPT-6.2 Sol (esfuerzo alto, sandbox
  aislado, solo con el documento y este diario) devolvió 15 hallazgos. Los
  que eran afirmaciones más allá de los datos están corregidos en el
  documento, y la lista está en su apartado «Comprobaciones al cerrar». El
  más serio era mío: había escrito, aquí y en el documento, que repetir un
  lote cambia lo mismo que cambiar de modelo. **Era falso**: mezclaba cambios
  de nivel con diferencias de acierto. Medido
  (`registro/n_acuerdo_pares.txt`), dos modelos dan niveles distintos al
  mismo correo sin F en el 19,4 % de los casos en desarrollo y en el 20,2 %
  en la reserva; un mismo modelo, al repetir, cambia entre el 6,8 % y el
  12,2 %. Los modelos no se distinguen en acierto, pero no responden igual.
- Sin resolver, a decisión del mantenedor: este diario nombra el número del
  correo que el saneado deja sin texto (venía en el encargo y está en el
  diseño inicial, que no se toca). No lo une a su nivel, pero sí dice que es
  firme y sin F.
- El apartado «Diseño, fijado antes de medir» sigue como se subió.

## Créditos

Lecturas del contador «Perplexity para ingeniería» que da el mantenedor. Esta
sesión no ve el gasto: su contador marcaba 0 a las 09:04 y después se niega a
responder, porque los turnos traen resultados de subagentes.

| Momento | Lectura | Gasto del tramo | Qué incluye |
|---|---|---|---|
| Antes de empezar B | 44.546 | — | — |
| 30-12, 09:32, tras el piloto | 45.794 | 1.248 | Lecturas, preparación, exportación, `B.md`, cinco evaluadores (cuatro lotes y la repetición de GPT-6.3 Astra) |
| 30-12, 10:03, tras la tanda de 20 lotes | 50.588 | 4.794 | 20 evaluadores, una sonda de contexto (Claude Sonnet 5.6, esfuerzo bajo, sin correos), una pregunta a un evaluador del piloto, la importación y este fichero |

- Con el piloto no se puede sacar el coste por lote: la preparación va dentro.
- Mientras corría la tanda de 20 la directora no trabajó, para que la lectura
  siguiente dé el coste por lote. La sonda y la pregunta de contexto van en
  ese mismo tramo.
- Tope de B: 26.000 hasta las 10:03; desde entonces, 34.000 (mantenedor).
- Lectura del 30-12 a las 10:03: 50.588. La tanda de 20 costó 4.794 créditos,
  unos 240 por lote con todo incluido. Gastado en B hasta ahí: 6.042.
- Desde las 10:03 la directora trabaja a la vez en G y el contador ya no
  separa el gasto de B. Estimación a 240 por lote, no medida: 68 lotes,
  16.320; B llevaba unos 22.362 al acabar desarrollo.
- Lectura del 30-12 a las 11:47: 71.500 (con G dentro). Tope de B: 42.000.
- Ensayo P3: 30 lotes, unos 7.200. B llevaba unos 29.562.
- Lectura del 30-12 a las 12:51: 80.417 de 105.000 (con G dentro). El tope de
  B sigue en 42.000.
- Reserva: 40 lotes, unos 9.600. Revisor: un agente más. **B cierra en unos
  39.400 créditos estimados a 240 por lote** (163 lanzamientos de evaluador y
  uno de revisor), por debajo del tope. No es una cifra medida: desde las
  10:03 el contador incluye G.

## Paso siguiente

1. Mantenedor: reactivar la skill `user:email-triage` (`cambios.md`, punto
   13).
2. Mantenedor: decidir si un boletín afín y flojo se lee o se archiva, y si
   el número de correo que nombra este diario se quita.
3. Si hay bono más adelante: `responsabilidad_personal` sola y, por separado,
   los destinatarios en el lote, cada una con su pasada de control; y los
   bancos públicos con estos cuatro modelos.

---

> Elaborado con asistencia de IA; requiere revisión humana.
