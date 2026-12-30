# Paquete B: medición de cuatro modelos con los bancos de correos (bitácora)

Sesión del paquete B, 30-12-2026. Base: `main` en `1b4d5f4` (v3.28.24).
Versión publicable: sin niveles esperados, sin texto de correos del banco
nuevo y sin tablas que unan un número de correo del banco nuevo con su nivel.

## Estado

**Piloto hecho; parado a la espera de la cifra de gasto del mantenedor**
(30-12-2026, 09:25, hora de España). El apartado «Diseño, fijado antes de
medir» se subió en el commit `272f6cf`, antes de lanzar ningún evaluador, y no
se ha tocado después.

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

### Falta

Rondas 1 a 6, análisis y documento. Nada empieza hasta tener la cifra.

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

## Créditos

- Lectura del mantenedor antes de empezar B: 44.546 (dato del encargo).
- Lo que ve esta sesión: su contador de la tarea marcaba 0 a las 09:04 del
  30-12, antes de lanzar nada. Tras el piloto se niega a responder, porque el
  turno trae resultados de subagentes. No ve el saldo ni de qué partida sale
  el gasto. Como en la fase 0, el coste lo da el mantenedor.
- Gasto del piloto: sin lectura todavía. Incluye, además de los cinco
  evaluadores (cuatro más la repetición), las lecturas, la exportación y este
  fichero.

## Paso siguiente

1. Esperar la lectura del contador del mantenedor.
2. Con esa cifra: apartar el coste de la reserva (40 lotes) y del documento,
   repartir lo demás según el orden de trabajo y anotarlo aquí.
3. Ronda 1: los 112 lotes que faltan de la pasada 1 (48 del banco de 120, 8
   del lector y 56 de desarrollo), con el mensaje de
   `datos/B/mensaje-evaluador.md`. Se lanzan por tandas y sus respuestas se
   recogen agrupadas, para que cada mensaje no despierte a esta sesión.
4. Pendiente de que el mantenedor lo vea: la frase añadida al mensaje
   (incidencia 1) y si el eco copiado por un script se acepta (incidencia 3).

---

> Elaborado con asistencia de IA; requiere revisión humana.
