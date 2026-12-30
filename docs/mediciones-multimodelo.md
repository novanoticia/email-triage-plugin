# Mediciones con cuatro modelos y el banco nuevo de correos

Registro del paquete B (30-12-2026): cuatro modelos hacen de evaluador sobre
el banco nuevo de 240 **correos inventados** (nunca reales), en modo
`hibrido` y sin API. Los veredictos los escriben subagentes en ficheros, uno
por lote, y `scripts/medir_delegado.py` los importa con las mismas
comprobaciones que el plugin. Sirve para saber si cambiar de modelo cambia el
resultado, cuánto ruido hay al repetir y dónde falla el scoring, con datos y
no con impresiones.

Base: `main` en `1b4d5f4` (v3.28.24), con el `config.yaml` **plantilla** del
repositorio. Nada de esto describe la configuración personal de nadie: que el
ensayo P3 no esté activo en una instalación no significa que el resto de su
configuración sea igual que la plantilla.

Este documento solo trae recuentos y porcentajes. No contiene el texto de
ningún correo del banco nuevo, ningún nivel esperado ni ningún número de
correo. Se escribió así porque, mientras duró la medición, el banco estaba
reservado por el mantenedor; ya está en el repositorio (ver más abajo).

Cómo medir (desde la raíz del repositorio clonado y con
`EMAIL_TRIAGE_HOME="$(mktemp -d)"`). **El banco ya está en el repositorio**:
`scripts/correos_v2.py` y las dos líneas de `scripts/medir_delegado.py` (el
`import` de ese fichero y la entrada `v2` de `BANCOS`) entraron en `main` con
el PR 251 (commit `af99507`), después de esta medición. El fichero es, byte a
byte, el que se usó aquí: `sha256sum scripts/correos_v2.py` da
`9b0888962c4617d664eaf0338bba08c89a6041a6379b70cdf3c8ace60f36e8d0`, la misma
huella que anotó la sesión de medición al recibirlo. Con un clon de `main`
desde ese commit, estas órdenes funcionan sin añadir nada:

```bash
python3 scripts/medir_delegado.py exportar DIR/v2-desarrollo --banco v2 --ids IDS   # los que no están en RESERVA
python3 scripts/medir_delegado.py exportar DIR/v2-reserva --banco v2 --ids IDS      # los de RESERVA
# cada lote: un subagente nuevo, con instrucciones.md y lote-NN.md, escribe DIR/.../respuestas/MODELO/pasada-N/lote-NN.json
python3 scripts/medir_delegado.py importar DIR/v2-desarrollo MODELO --guardar VEREDICTOS/desarrollo/MODELO.json
python3 scripts/medir_delegado.py importar DIR/v2-reserva MODELO --guardar VEREDICTOS/reserva/MODELO.json
```

Lo que un clon no trae son las respuestas de los evaluadores ni los ficheros
que escribe `--guardar` con ellas, y tampoco los scripts de análisis
(`analisis/*.py`) que los leen: el mantenedor los tiene con las respuestas.
Repetir las cifras exige esos ficheros o volver a lanzar los lotes, y una
medición nueva no tiene por qué dar los mismos números (ver «Repetición»).
Cada apartado nombra el script que da sus cifras; todos se ejecutan desde la
carpeta de trabajo con `python3 analisis/NOMBRE.py`. El mensaje exacto que
recibe cada evaluador está en [`mensaje-evaluador.md`](https://github.com/novanoticia/email-triage-plugin/blob/perplexity/bitacora/bitacora/datos/B/mensaje-evaluador.md),
y el diario, con lo que se fijó antes de cada medición, en
[`bitacora/B.md`](https://github.com/novanoticia/email-triage-plugin/blob/perplexity/bitacora/bitacora/B.md), en la rama `perplexity/bitacora`.

**Dos mitades.** El banco se parte en desarrollo (144 correos, 15 lotes) y
reserva (96 correos, 10 lotes). Las propuestas se eligieron mirando solo
desarrollo y se comprobaron en la reserva una vez, con lo que se iba a
comprobar escrito antes de abrirla.

**Firmes y todos.** La cifra principal es la de los correos **firmes**: los
que el mantenedor da por bien etiquetados (`ids_firmes()`). La de todos va
después. **Esa prioridad no estaba en el diseño: el mantenedor la fijó
después del piloto**, al ver en un lote que los cuatro modelos acertaban los
firmes y discrepaban en los demás, y que varios de los niveles fallados se
habían decidido con ayuda de Claude Opus 5.6. Que un correo sea firme es un
juicio del propio mantenedor, no una validación independiente.

**Términos.** Cada correo tiene un nivel esperado: `REPLY_NEEDED`
(contestar), `REVIEW` (leer con atención), `READING_LATER` (leer cuando se
pueda) o `ARCHIVE`. Los correos con la letra F en sus controles son los que
el principal fuerza a `REPLY_NEEDED` con un control, de modo que su nivel no
depende de los veredictos: quedan fuera del acierto, como en las mediciones
anteriores. El evaluador responde a 30
criterios (13 marcados como **core** en la configuración); cada respuesta
suma o resta en un eje (`valor_decisional`, `calidad_epistemica`,
`riesgo_manipulacion`, `coste_cognitivo`, `presion_accion`), y la suma, más
las reglas fijas (una **regla a favor** suma puntos, como un plazo explícito;
la de envío masivo resta), da el nivel. El **eco** son las primeras y las
últimas palabras del correo, que el evaluador tiene que devolver para probar
que lo ha leído. Al importar, una fila queda **con propuesta**
(`propuesta_validada` o `reevaluar_tier_o_umbral`) o rechazada
(`evaluador_con_dudas`, `esquema_no_conforme`, `eco_distinto`,
`texto_no_evaluable`).

**Intervalos.** Son al 95 %, remuestreando correos (10.000 réplicas, semilla
fija), salvo donde se da además el de 99,2 % por comparar seis pares. Cuando
un correo tiene dos pasadas, cuenta la media de las dos. Las comparaciones
entre dos modelos son correo a correo y solo con los correos en que los dos
tienen propuesta, así que cada par usa un conjunto algo distinto. En las
tablas de propuestas se cuentan filas (un correo con un modelo) y el
intervalo sigue remuestreando correos. Si el intervalo de una diferencia
incluye el cero, se dice que no se distingue. **Estos intervalos valen para
este banco y estas ejecuciones**: no recogen lo que cambiaría con otra
pasada, otro perfil u otra persona poniendo los niveles, y tratan los correos
como independientes aunque los de un lote comparten evaluador. Pueden ser
optimistas, y no se ha medido cuánto.

## Resumen

| Qué | Desarrollo | Reserva |
|---|---|---|
| Correos; sin F; sin F y firmes | 144; 108; 68 | 96; 70; 45 |
| Sin F evaluables (firmes) | 107 (67): el saneado deja uno sin texto | 70 (45) |
| Lotes recibidos de los lanzados | 122 de 122 | 40 de 40 |
| Respuestas que faltan, cortadas o con ids repetidos | 0 | 0 |
| Fallos de eco | 0 | 0 |
| Acierto en firmes, Claude Opus 5.6 | 82,8 % [73,4–92,2] | 90,7 % [81,4–97,7] |
| Acierto en firmes, Claude Sonnet 5.6 | 83,1 % [73,8–92,3] | 93,2 % [84,1–100] |
| Acierto en firmes, GPT-6.3 Astra | 78,4 % [67,9–87,3] | 91,1 % [82,2–97,8] |
| Acierto en firmes, Gemini 4 Neon | 80,3 % [70,5–89,4] | 93,2 % [84,1–100] |
| Pares de modelos que se distinguen en firmes | 0 de 6 | 0 de 6 |
| Mismo nivel al repetir el lote (correos con propuesta en las dos pasadas) | 90,6 % a 94,9 % | no medido |
| Dos modelos dan niveles distintos al mismo correo sin F (media de los seis pares) | 19,4 % | 20,2 % |

En pocas frases: **con este banco y este scoring, los cuatro modelos no se
distinguen en acierto.** No dan por eso las mismas respuestas: dos modelos
ponen niveles distintos a uno de cada cinco correos sin F, más o menos el
doble de lo que cambia un mismo modelo al repetir el lote (entre el 7 % y el
12 % de los correos sin F). Una parte de los fallos la comparten los cuatro,
y esos no se explican por el modelo: pueden venir de los criterios, de la
aritmética, del nivel esperado o de algo que los cuatro reciben igual, como
las instrucciones o el contexto que no se les da. Ninguna de las tres
propuestas de cambio pasa en la reserva la regla fijada de antemano.

## Qué se midió y qué no

El plan original incluía los dos bancos públicos (120 correos y lector), tres
pasadas y varios experimentos. **No cabía en el bono.** Con el coste medido
en los primeros lotes (unos 240 créditos por lote con todo incluido), el
mantenedor lo recortó el 30-12 a las 10:03. **El recorte se decidió por
coste y con seis lotes de desarrollo ya vistos**: no fue a ciegas, y quien
lea esto tiene que saberlo.

Por eso **no hay comparación con los bancos públicos ni con las mediciones
anteriores** de [`docs/mediciones-evaluadores.md`](mediciones-evaluadores.md):
ninguno de los cuatro modelos se midió con el banco de 120 ni con el lector.

| Medición | Lotes | Modelos |
|---|---|---|
| Desarrollo, pasada 1 | 60 | los cuatro, 15 lotes cada uno |
| Desarrollo, pasada 2 (lotes 01 a 06) | 24 | los cuatro |
| Experimento del párrafo repetido (lotes 01 a 04) | 8 | Claude Opus 5.6 y Gemini 4 Neon |
| Ensayo P3 en desarrollo | 30 | Claude Opus 5.6 y GPT-6.3 Astra |
| Reserva, una pasada | 40 | los cuatro, 10 lotes cada uno |

Quedó sin hacer: la comparación entre bancos, la tercera pasada, la
repetición en los lotes 07 a 15 y en la reserva, y los demás experimentos.

## El circuito

- Cada lote lo evalúa un subagente nuevo, en un sandbox aislado, con el
  modelo y el esfuerzo (`high`) fijados al lanzarlo y dos adjuntos:
  `instrucciones.md` (35.670 caracteres, 30 criterios, 13 de ellos core) y
  `lote-NN.md` (hasta 10 correos: el último lote de cada mitad trae menos;
  de cada uno, remitente, asunto y texto, cortado a 1.500 caracteres). El mensaje no dice que es una comparación entre modelos
  ni de dónde salen los correos, y las instrucciones no nombran ningún nivel.
- Ocho evaluadores a la vez. Tiempo por lote, de lanzado a inactivo, en la
  reserva: Claude Sonnet 5.6, mediana 3,4 min; Claude Opus 5.6, 3,7; GPT-6.3
  Astra, 4,5; Gemini 4 Neon, 10,3 (`registro/reserva-lotes.tsv`).
- En el piloto, GPT-6.3 Astra se negó a trabajar la primera vez: heredaba
  una regla del proyecto sobre el gasto y pidió verificar el saldo. Desde
  entonces el mensaje dice, para todos, que el titular lleva el control del
  gasto. Tras el piloto se añadió también que Python solo sirve para
  comprobar que el JSON es válido, no para copiar ni corregir ecos o citas.
  El `lote-01` de desarrollo de GPT-6.3 Astra es anterior a esa frase y no
  cuenta en los fallos de eco.
- **Los cuatro lotes del piloto** (el `lote-01` de desarrollo, pasada 1)
  valen por decisión del mantenedor, pero no se hicieron con el mensaje
  definitivo: ninguno llevaba la regla sobre Python y tres no llevaban la
  frase del gasto. En ese lote, el evaluador de GPT-6.3 Astra copió el eco
  con un script y el de Claude Opus 5.6 cotejó citas y ecos con Python y
  corrigió dos citas. La comparación del ensayo P3 con la pasada 1 hereda
  ese desajuste en un lote de quince.
- Hubo 163 lanzamientos para 162 lotes: el único relanzamiento es el de
  GPT-6.3 Astra en el piloto, porque no contestó. Ningún lote se repitió por
  su resultado, y no faltó ni se cortó ninguna respuesta.
- Los evaluadores no parten de cero: declaran que su contexto trae las
  instrucciones generales del proyecto del mantenedor y la lista de skills
  de la cuenta. Preguntados, nada de eso habla de criterios, niveles ni
  bancos de correos.
- «0 fallos de eco» dice que el importador no rechazó ninguna fila por el
  eco. No prueba cómo lo escribió cada evaluador.

**Lo que declaran los evaluadores.** Ninguno de los 162 declara haber cargado
skills ni haber usado red, memoria, navegador, conectores u otros agentes, ni
haber abierto ficheros que no fueran sus dos adjuntos y el suyo. Incidencias
declaradas, que no descartan ningún lote:

- Un evaluador de Gemini 4 Neon, tras un error de fichero no encontrado,
  listó su carpeta de trabajo y buscó por nombre sus dos adjuntos. Declara
  no haber abierto nada más. El mantenedor lo dio por válido.
- Correcciones a mano de evidencias, citas o ecos en una parte de los lotes
  (en la reserva, 8 de 40). Ninguno declara haberlo hecho con un script.
- Intentos fallidos de importar `jsonschema`, sin instalar nada; scripts de
  validación propios que fallaron por sintaxis antes de funcionar (en la
  reserva, 6 de los 10 lotes de Gemini 4 Neon).
- Varios de Claude Opus 5.6 releyeron con `sed` las líneas que su
  herramienta de lectura recortaba, y algunos comprobaron así que la marca
  de corte de un correo estaba en su lote. Al menos tres comprobaron con Python el
  número de palabras de cada eco: no copia ni corrige, pero va más allá de
  comprobar que el JSON es válido.

## Respuestas y rechazos

`analisis/a_recuentos.py` (desarrollo), `analisis/r_reserva.py` (reserva).
«Con propuesta» suma `propuesta_validada` y `reevaluar_tier_o_umbral`. Las
dudas se dan separadas: correos cortados a 1.500 caracteres y los demás.

| Modelo | Desarrollo, pasada 1: con propuesta, de 144 | Dudas en cortados (21) | Dudas en los demás (123) | Esquema | Reserva: con propuesta, de 96 | Dudas en cortados (8) | Dudas en los demás (88) | Esquema |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 132 | 7 | 4 | 0 | 90 | 5 | 1 | 0 |
| Claude Sonnet 5.6 | 136 | 3 | 2 | 2 | 91 | 1 | 2 | 2 |
| GPT-6.3 Astra | 143 | 0 | 0 | 0 | 95 | 0 | 0 | 1 |
| Gemini 4 Neon | 131 | 7 | 5 | 0 | 90 | 4 | 2 | 0 |

- En desarrollo falta en cada casilla el correo que el saneado deja sin
  texto (`texto_no_evaluable`): no es un rechazo del modelo.
- En la pasada 2 (60 correos): 54, 55, 59 y 55 con propuesta; dudas en
  cortados (12) y en los demás (48), 3 y 2, 0 y 0, 0 y 0, 3 y 1;
  `esquema_no_conforme`, 4 en Claude Sonnet 5.6.
- **Las dudas se concentran en los correos cortados**, y ahí la duda es
  siempre la misma: el texto acaba antes de la parte que decidiría un
  criterio. En los no cortados, las que se han leído (primeros lotes de
  desarrollo) dicen que el perfil no da un dato del que depende el
  veredicto.
  Claude Opus 5.6 y Gemini 4 Neon dudan en entre un cuarto y más de la mitad
  de los cortados, según la medición; GPT-6.3 Astra no declara dudas nunca,
  tampoco en los cortados.
- `esquema_no_conforme`: en Claude Sonnet 5.6 falta siempre un
  `razon_no_aplica` obligatorio (8 filas entre las tres mediciones); en
  GPT-6.3 Astra, una fila con una clave de más en un criterio.
- Ninguna respuesta falta, ninguna llega cortada y no hay ids repetidos ni
  ajenos, en ningún modelo ni medición. Fallos de eco: 0.

## Acierto sin F

`analisis/b_acierto.py` (desarrollo), `analisis/r_reserva.py` (reserva).
Solo cuentan los correos con propuesta; «punta a punta» cuenta el rechazado
como fallo.

| Modelo | Desarrollo, firmes (67) | Desarrollo, todos (107) | Reserva, firmes (45) | Reserva, todos (70) | Reserva, firmes, punta a punta |
|---|---|---|---|---|---|
| Claude Opus 5.6 | 82,8 % [73,4–92,2] | 76,7 % [68,4–84,5] | 39 de 43, 90,7 % [81,4–97,7] | 49 de 65, 75,4 % [64,6–86,2] | 39 de 45 |
| Claude Sonnet 5.6 | 83,1 % [73,8–92,3] | 73,3 % [64,8–81,4] | 41 de 44, 93,2 % [84,1–100] | 54 de 68, 79,4 % [69,1–88,2] | 41 de 45 |
| GPT-6.3 Astra | 78,4 % [67,9–87,3] | 68,7 % [59,8–77,1] | 41 de 45, 91,1 % [82,2–97,8] | 53 de 70, 75,7 % [65,7–85,7] | 41 de 45 |
| Gemini 4 Neon | 80,3 % [70,5–89,4] | 74,5 % [66,3–82,7] | 41 de 44, 93,2 % [84,1–100] | 51 de 66, 77,3 % [66,7–86,4] | 41 de 45 |

- En desarrollo, pasada 1 sin promediar, firmes: 52 de 63, 54 de 65, 53 de
  67 y 52 de 64. Punta a punta, sobre los 67: 77,6 %, 80,6 %, 79,1 % y
  77,6 %. Contar los rechazos como fallos baja a los modelos que dudan
  (Claude Opus 5.6 y Gemini 4 Neon) y deja a los cuatro en un margen de tres
  puntos. En la reserva, punta a punta: 86,7 %, 91,1 %, 91,1 % y 91,1 %.
- El acierto, la repetición y el ensayo P3 se calculan sobre correos con
  propuesta. No describen lo que pasa con los rechazados, que en el plugin
  vuelven al principal.
- **En los correos no firmes el acierto cae** en los cuatro: entre 52,5 % y
  66,7 % en desarrollo (40 correos) y entre 45,5 % y 54,2 % en la reserva
  (25). Son los correos cuyo nivel el propio mantenedor considera
  discutible.
- **La reserva sale más alta que desarrollo en firmes** (91 % a 93 % frente a
  78 % a 83 %), con intervalos que se solapan. Las dos mitades no tienen la
  misma mezcla: de los firmes, 8 de 67 esperan `READING_LATER` en desarrollo
  y 2 de 45 en la reserva. No se ha medido si esa mezcla lo explica.

**Diferencias entre modelos, correo a correo.**

- Desarrollo, firmes: ninguna de las seis excluye el cero. La mayor, Claude
  Opus 5.6 menos GPT-6.3 Astra: +5,5 puntos [−2,3, +14,1].
- Desarrollo, todos: una de seis excluye el cero al 95 %, Claude Opus 5.6
  menos GPT-6.3 Astra, +8,3 [+1,0, +15,5]. Con la corrección por seis
  comparaciones (99,2 %) lo incluye: [−1,0, +18,0]. No se da por distinguida.
- Reserva, firmes y todos: ninguna de las doce excluye el cero. La mayor en
  valor absoluto, Claude Opus 5.6 menos Claude Sonnet 5.6 en todos: −3,1
  [−12,5, +4,7]. En la reserva Claude Opus 5.6 no queda por delante.
- Con 45 a 67 correos, el intervalo de una diferencia tiene entre 6 y 12
  puntos a cada lado. Una diferencia real más pequeña difícilmente se vería.
- **No distinguirse en acierto no es responder igual.** Dos modelos dan
  niveles distintos al mismo correo sin F en el 19,4 % de los casos en
  desarrollo (entre 17,0 % y 23,5 % según el par) y en el 20,2 % en la
  reserva (`registro/n_acuerdo_pares.txt`). Aciertan y fallan en correos
  distintos.

**Por nivel esperado, en firmes** (aciertos sobre correos con propuesta):

| Nivel | Desarrollo: correos | Claude Opus 5.6 | Claude Sonnet 5.6 | GPT-6.3 Astra | Gemini 4 Neon | Reserva: correos | Claude Opus 5.6 | Claude Sonnet 5.6 | GPT-6.3 Astra | Gemini 4 Neon |
|---|---|---|---|---|---|---|---|---|---|---|
| `REVIEW` | 24 | 90,5 % | 91,3 % | 95,8 % | 93,5 % | 20 | 15 de 18 | 19 de 20 | 19 de 20 | 18 de 19 |
| `READING_LATER` | 8 | 50,0 % | 37,5 % | 50,0 % | 37,5 % | 2 | 1 de 2 | 1 de 2 | 1 de 2 | 1 de 2 |
| `ARCHIVE` | 35 | 85,7 % | 88,2 % | 72,9 % | 81,4 % | 23 | 23 de 23 | 21 de 22 | 21 de 23 | 22 de 23 |

**`READING_LATER` es el nivel que falla, y falla en los cuatro.** En
desarrollo, con 8 correos firmes, el acierto es 50,0 %, 37,5 %, 50,0 % y
37,5 %, y el intervalo va de 0 % a 87,5 % según el modelo: no permite decir que fallen igual ni que
alguno falle menos. Con los 11 de desarrollo (firmes y no), entre 27,3 % y
36,4 %. En la reserva solo hay 2 firmes (1 de 2 en los cuatro, con un
intervalo de 0 % a 100 %) y 4 en total (1, 2, 2 y 3 de 4): no añade nada.

**Acuerdo.** En desarrollo, de los 100 correos sin F con propuesta de los
cuatro, los cuatro dan el mismo nivel en 69, y es el esperado en 60; los
cuatro fallan en 14, y en 9 de esos fallan con el mismo nivel. En la reserva,
de 63: mismo nivel en 41, el esperado en 38; los cuatro fallan en 8, 3 con el
mismo nivel.

## Repetición

`analisis/b_acierto.py`. Lotes 01 a 06 de desarrollo, dos pasadas con el
mismo modelo, el mismo mensaje y los mismos ficheros.

| Modelo | Mismo nivel en las dos pasadas | Diferencia de puntuación: mediana; percentil 90; máxima |
|---|---|---|
| Claude Opus 5.6 | 48 de 52 (92,3 % [84,6–98,1]) | 2; 4; 13 |
| Claude Sonnet 5.6 | 49 de 54 (90,7 % [83,3–98,1]) | 0; 3; 12 |
| GPT-6.3 Astra | 56 de 59 (94,9 % [88,1–100]) | 0; 5; 9 |
| Gemini 4 Neon | 48 de 53 (90,6 % [81,1–98,1]) | 1; 6; 11 |

Entre uno de cada veinte y uno de cada diez correos cambia de nivel al
repetir. Solo con los correos sin F, que son los que entran en el acierto:
4 de 40, 5 de 41, 3 de 44 y 5 de 41 (entre 6,8 % y 12,2 %). En esos mismos
lotes y correos, dos modelos distintos discrepan en el 18,0 % (45 de 250
comparaciones). Ese es el suelo de ruido con el que hay que leer todo lo
demás: un cambio que mueva menos correos que repetir no se puede atribuir a
nada.

## Criterios

`analisis/c_criterios.py`, desarrollo.

- Entre pasadas cambia de media el 5,8 % de los veredictos de un criterio.
  Los que más: `forward_backward_flow` (14,7 %),
  `argument_screens_off_authority` (13,8 %), `hug_the_query` (12,8 %) y
  `densidad_informativa` (12,4 %). Los cinco primeros concentran el 36 % de
  los cambios. Entre modelos, esos cuatro difieren en el 42 % al 50 % de los
  correos.
- Quitar un criterio y repuntuar la pasada 1 (259 filas firmes, 416 en
  total): solo mejoran algo `argument_screens_off_authority` (+3 firmes, +6
  todos), `entangled_truths` (+2, +3) y `cached_thought` (+1, +3). Los que
  más duele quitar: `evidencia_filtrada` (−8, −7), `forward_backward_flow`
  (−7, −7), `agente_estrategico` (−7, −6) y `urgencia_real_vs_fabricada`
  (−6, −8).
- **Puntuar solo con los 13 core empeora**: 199 de 259 filas firmes (−12) y
  283 de 416 en total (−23); correo a correo, −5,6 puntos [−11,2, −0,4] en
  firmes y −6,2 [−11,0, −1,8] en todos. La previsión escrita antes de medir
  era la contraria.

## Experimento: el párrafo repetido en las instrucciones

`analisis/d_experimento.py`. Las instrucciones repiten 30 veces, una por
criterio, un mismo párrafo de 329 caracteres. En la variante queda una sola
vez, como instrucción común con una frase añadida que dice que vale para
todas las preguntas, y cada criterio lleva solo su pregunta: 9.476 caracteres
menos en neto, de 35.670. La variante cambia por tanto dos cosas, la
repetición y el sitio donde está el párrafo. Mismos correos y mismo orden
(lotes 01 a 04, 40 correos). Que «el párrafo repetido» sea ese es una
suposición de quien midió.

| Modelo | Cambian de nivel entre pasada 1 y pasada 2 | Entre la variante y la pasada 1 | Entre la variante y la pasada 2 | Aciertos en firmes: pasada 1; pasada 2; variante | Rechazos por dudas: pasada 1; pasada 2; variante |
|---|---|---|---|---|---|
| Claude Opus 5.6 | 3 de 34 | 3 de 34 | 3 de 33 | 16 de 19; 15 de 18; 14 de 19 | 3; 4; 4 |
| Gemini 4 Neon | 4 de 36 | 2 de 35 | 2 de 35 | 16 de 19; 14 de 19; 16 de 18 | 3; 3; 4 |

El exceso se calcula correo a correo, en los correos con propuesta en las
tres mediciones (33 y 35): la media de «cambia frente a la pasada 1» y
«cambia frente a la pasada 2», menos «cambia entre las dos pasadas». Da +3,0
puntos [−6,1, +12,1] en Claude Opus 5.6 y −2,9 [−7,1, 0,0] en Gemini 4 Neon.
**No se detecta efecto**, que no es demostrar que no lo hay: con 40 correos
solo se vería uno grande, y los rechazos por dudas no bajan.

## Dónde falla, y por qué

`analisis/e_fallos.py`, `analisis/h_reglas.py`, `analisis/g_simular.py`,
`analisis/k_interes.py`; desarrollo, pasada 1. En firmes hay 48 filas
falladas en 18 correos: 6 correos los fallan los cuatro modelos, 4 los fallan
tres, 4 dos y 4 uno. De las 48, 18 son de los 8 correos de `READING_LATER`.

Las variantes de aritmética se puntúan con
`triage_helpers.cmd_scoring_dispatch` sobre una configuración cambiada en
memoria, que es lo que hace `scripts/simular_scoring.py`. Su línea de órdenes
solo admite `--eje` y `--rango`; los umbrales y los criterios desactivados se
simulan con su misma función, no con su línea de órdenes.

**No hay una causa, hay cuatro patrones**, y ninguno de los cambios de un
solo número que se probaron arregla `READING_LATER`: bajar el tope de `calidad_epistemica` a 3, 5 o 7
pierde entre 4 y 9 aciertos firmes; subir el umbral de `REVIEW` a 6 u 8
pierde 3; rebajar o quitar la regla de envío masivo pierde 6; abrir
`valor_decisional` a −3 o −5 gana 0 y 2 en firmes, pero deja los aciertos de
`READING_LATER` en 8 y 6 de 32; las dos variantes de serie de
`simular_scoring.py` pierden 1 y 3.

| Patrón (filas en firmes; en todos) | Qué se ve | Qué lo explica mejor | Qué dato lo distinguiría |
|---|---|---|---|
| Espera `READING_LATER`, sale `REVIEW` (10; 17) | En 13 de 17 filas el evaluador da un `valor_decisional` de 5 o más; puntuación mediana 17, mínima 9. Los umbrales probados (`REVIEW` en 6 y en 8) no lo mueven. En las otras 4, valor y presión son 0 y sube solo por `calidad_epistemica` | **Redacción** en las 13: los criterios preguntan si hay un plazo y si cambia algo concreto, no qué se pierde por dejarlo pasar. **Aritmética** en las 4: un eje que no mide si el correo importa llega solo a `REVIEW` | Reevaluar esos correos con una redacción que pregunte por el coste de no actuar. Si el mantenedor, releyéndolos sin ver el nivel, también los pone en `REVIEW`, el fallo es del nivel esperado |
| Espera `READING_LATER`, sale `ARCHIVE` (8; 13) | Casi todos son boletines afines: 11 de 13 filas llevan la regla de envío masivo y 12 tienen valor y presión en 0. El boletín sale de −7, su `valor_decisional` negativo se recorta a 0 y solo llega a la banda de 0 a 3 si `calidad_epistemica` da entre 7 y 10 | **Aritmética**, de estructura y no de un número: que un boletín afín quede para leer depende de lo bien argumentado que esté, no de la afinidad. Quitar la regla manda a `REVIEW` los que hoy aciertan | Que el mantenedor diga si un boletín afín y flojo se lee o se archiva. Si se archiva, el fallo es del nivel esperado |
| Espera `ARCHIVE`, sale `READING_LATER` (9; 21) | 20 de 21 filas con valor y presión en 0; puntuación mediana 0, máxima 3 | **Aritmética**: un correo sin nada a favor ni en contra suma 0, y 0 ya es `READING_LATER` | La propuesta 1 lo comprueba |
| Espera `ARCHIVE`, sale `REVIEW` (15; 37) | 8 de las 15 filas firmes son correos en copia y 4 de urgencia fabricada. En 20 de 37, valor y presión son 0 y sube por `calidad_epistemica`. GPT-6.3 Astra pone 7 de las 15 | **Redacción**: ningún criterio pregunta si al perfil le toca actuar, y el lote no le da los destinatarios al evaluador (solo remitente, asunto y texto) | Reevaluar con los destinatarios a la vista, o con un criterio que lo pregunte y nada más cambiado |

Los otros 6 fallos firmes son de `REVIEW` que baja, en muy pocos correos: no
hay patrón.

**La columna «qué lo explica mejor» son hipótesis, no causas demostradas.**
Salen de mirar qué ejes y qué reglas mueven cada fila y de comprobar qué
variantes de aritmética las arreglan. La última columna dice qué medición
haría falta para darlas por buenas.

Por familia, en firmes y pasada 1 de desarrollo, los fallos se concentran en
los correos en copia (19 de 36 filas), la urgencia fabricada (8 de 32) y los
boletines (7 de 40). En la reserva hay 14 filas firmes falladas en 9 correos,
uno fallado por los cuatro, y la familia que más falla es la del remitente
conocido que afirma algo dudoso (5 de 12 filas); los correos en copia fallan
3 de 15. Con tan pocos fallos, la reserva no confirma ni desmiente el reparto
de desarrollo.

## El ensayo P3 en desarrollo

`analisis/l_p3.py`. P3 es la capa `config-ensayo-p3.yaml` del repositorio,
fusionada en una copia con `triage_helpers._fusiona_config_ensayo`: siguen 30
criterios activos y 13 core, los 15 lotes son idénticos y solo cambian las
instrucciones. Se midió con Claude Opus 5.6 y GPT-6.3 Astra, una pasada. Lo
que se esperaba y cómo se decidía se subió antes de lanzar.

**La capa cambia tres cosas a la vez**: desactiva `forward_backward_flow`,
`fake_justification` y `third_alternative`, y añade `razonamiento_dirigido`,
`alternativas_reales` y `responsabilidad_personal`. Lo que se mide es de la
capa entera.

| Modelo | Firmes: pasada 1 y P3 | Diferencia en firmes | Todos: pasada 1 y P3 | Diferencia en todos | Cambian de nivel al repetir (lotes 01 a 06) | Cambian de nivel con P3 |
|---|---|---|---|---|---|---|
| Claude Opus 5.6 | 51 y 47 de 62 | −6,5 [−14,5, 0,0] | 77 y 70 de 100 | −7,0 [−14,0, 0,0] | 3 de 51 | 10 de 51 |
| GPT-6.3 Astra | 53 y 47 de 67 | −9,0 [−16,4, −3,0] | 74 y 70 de 107 | −3,7 [−9,3, +1,9] | 3 de 59 | 5 de 59 |

- **Con la regla fijada de antemano, P3 empeora en desarrollo**: en GPT-6.3
  Astra el intervalo en firmes excluye el cero por abajo; en Claude Opus 5.6
  lo toca. Es una sola pasada y la diferencia lleva dentro el ruido de
  repetir.
- Los fallos en correos en copia no bajan: 4 y 4 de 9 en Claude Opus 5.6, 5
  y 6 de 9 en GPT-6.3 Astra.
- La capa sube correos: de los sin F que cambian de nivel, suben 15 y bajan
  2 en Claude Opus 5.6; suben 8 y bajan 3 en GPT-6.3 Astra.
- `responsabilidad_personal`, por sí sola, mueve poco: desactivarla sobre
  los mismos veredictos cambia 2 correos de 134 y 3 de 143. El resto de la
  pérdida viene de los otros criterios de la capa o del ruido; con una
  pasada no se separan.
- **`solo_informativa` no separa lo que se archiva de lo que se lee.** Sale
  en 11 de 12 correos en copia con los dos modelos, que es lo que se
  buscaba. Pero sale en 71 de 103 correos sin F (Claude Opus 5.6) y en 73 de
  107 (GPT-6.3 Astra): en todos los de `READING_LATER` y en 13 de 36 y 20 de
  39 de los de `REVIEW`.

**Tres reglas para `solo_informativa`**, fijadas antes de ver los veredictos
y simuladas sobre ellos; los dos modelos juntos, filas firmes:

| Variante | Aciertos, de 129 | Errores graves | Fallos en correos en copia, de 18 |
|---|---|---|---|
| Pasada 1, configuración actual | 104 | 5 | 9 |
| P3 sin regla | 94 | 8 | 10 |
| Resta 4 puntos | 94 | 12 | 7 |
| El nivel no pasa de `READING_LATER` | 86 | 8 | 14 |
| `ARCHIVE` si además el valor es 0 | 99 | 17 | 4 |

«Error grave» es un correo de `REVIEW` o `READING_LATER` que acaba en
`ARCHIVE`. **En firmes, ninguna regla recupera lo que pierde la capa.** La
tercera reduce los fallos en correos en copia de 9 a 4, pero lleva los
errores graves de 5 a 17 y deja en 0 los aciertos de `READING_LATER`. En
todos los correos (207 filas) esa tercera regla acierta 153, por encima de
los 151 de la pasada 1 y de los 140 de P3 sin regla, a costa de doblar los
graves (de 12 a 24); las otras dos quedan en 141 y 126. P3 y sus reglas no
se llevaron a la reserva.

## Tres propuestas, y qué pasa con ellas en la reserva

`analisis/i_propuestas.py` y `analisis/m_graves.py` (desarrollo),
`analisis/r_reserva.py` (reserva). Elegidas solo con desarrollo, entre unas
25 variantes. **Son propuestas: no se ha cambiado el plugin, ningún peso,
ningún umbral ni ningún nivel.**

1. `READING_LATER` desde 1 punto y no desde 0 (`tiers.reading_later: 1`).
2. Desactivar `argument_screens_off_authority`.
3. `REVIEW` exige valor de decisión, presión o una regla a favor; si no, el
   correo queda en `READING_LATER`. Pide tocar el código del scoring.

Antes de abrir la reserva se fijó que la **candidata principal era la 2 con
la 3**, la segunda la 2 sola y las otras cinco filas, informativas; y que una
propuesta **no se sostiene** si en la reserva la diferencia en firmes es
negativa o suben los errores graves. Si aguantaba, se diría «no desmentida»,
nunca «confirmada».

Filas (correo y modelo), sin F y con propuesta. Desarrollo: 259 firmes y 416
en total. Reserva: 176 y 269. «Graves» y «`REVIEW` a `READING_LATER`» se dan
como firmes; todos.

| Fila | Desarrollo: aciertos firmes; todos | Graves | `REVIEW` a `READING_LATER` | Reserva: aciertos firmes; todos | Diferencia en firmes | Graves | `REVIEW` a `READING_LATER` | En la reserva |
|---|---|---|---|---|---|---|---|---|
| Configuración actual | 211; 306 | 12; 25 | 2; 10 | 162; 207 | — | 5; 20 | 4; 8 | — |
| 1 | 216; 315 | 14; 29 | 2; 8 | 164; 211 | +1,1 [0,0, +2,8] | 5; 23 | 4; 5 | no se sostiene: 3 graves más en todos |
| 2 (segunda) | 214; 312 | 12; 25 | 5; 15 | 163; 211 | +0,6 [−1,7, +2,8] | 6; 21 | 3; 12 | no se sostiene: 1 grave más |
| 3 | 212; 305 | 12; 25 | 5; 15 | 161; 204 | −0,6 [−1,7, 0,0] | 5; 20 | 5; 11 | no se sostiene: diferencia negativa |
| 1 y 2 | 212; 314 | 17; 32 | 5; 13 | 165; 214 | +1,7 [−1,1, +4,4] | 6; 25 | 3; 9 | no se sostiene |
| 1 y 3 | 217; 314 | 14; 29 | 5; 13 | 163; 208 | +0,6 [−1,1, +2,2] | 5; 23 | 5; 8 | no se sostiene: 3 graves más en todos |
| **2 y 3 (principal)** | 218; 315 | 12; 25 | 5; 16 | 163; 210 | +0,6 [−1,7, +2,8] | 6; 21 | 3; 13 | **no se sostiene: 1 grave más** |
| 1, 2 y 3 | 216; 317 | 17; 32 | 5; 14 | 165; 213 | +1,7 [−1,1, +4,4] | 6; 25 | 3; 10 | no se sostiene |

- **Ninguna de las siete filas se sostiene en la reserva.** La principal
  gana 1 acierto firme de 176 y añade 1 error grave en firmes y 1 en todos;
  la segunda, lo mismo. La propuesta 3 sola pierde 1 acierto firme.
- Leída la regla solo en firmes, las filas 1 y 1 con 3 quedarían como no
  desmentidas (ganan 2 y 1 aciertos firmes sin graves nuevos en firmes),
  pero añaden 3 archivados por error en todos los correos. Eran filas
  informativas.
- **Lo que mejoran:** en la reserva, entre 1 y 3 aciertos firmes de 176 (la
  3 sola, ninguno) y entre 1 y 7 en todos de 269 (la 3 sola pierde 3). La 2
  reduce los correos de `REVIEW` que se quedan en `READING_LATER` en firmes
  (de 4 a 3).
- **Lo que empeoran:** la 2 añade un archivado por error en firmes; la 1
  añade tres en todos; la 2 y la 3 dejan más correos de `REVIEW` en
  `READING_LATER` en todos (de 8 a 12 y a 11).
- Son diferencias de una a tres filas, y **«no se sostiene» es el resultado
  de una regla fijada de antemano, no una refutación estadística**: las
  siete diferencias en firmes tienen intervalos que incluyen o tocan el
  cero. La reserva no prueba que las propuestas sean malas ni que sean
  buenas. Lo que queda es que **estos datos no dan apoyo para cambiar la
  aritmética.**
- Al fijar la regla no se escribió si los graves se miraban en firmes o en
  todos; se aplicó a los dos. La principal y la segunda no pasan con ninguna
  de las dos lecturas.
- De la reserva no sale ninguna propuesta nueva.

## Preguntas abiertas y pruebas futuras

- **Para el mantenedor:** si un boletín afín y flojo se lee o se archiva. De
  la respuesta depende que el segundo patrón de error sea un fallo del
  scoring o del nivel esperado. No se ha cambiado ningún nivel del banco.
  **Respondida después de esta medición (30-12):** no cambian ni el banco
  ni el scoring; se resuelve en la configuración de cada persona, con
  `remitentes_lectura`.
- **Prueba futura, no hecha:** medir `responsabilidad_personal` sola, sin
  cambiar los otros criterios de la capa P3. Y, por separado, dar los
  destinatarios en el lote sin tocar los criterios. Hacer las dos cosas a la
  vez volvería a mezclar dos causas; cada una pide además una pasada de
  control sin cambios, para compararla con el ruido de repetir.
- **Redacción de los criterios de plazo y de valor**: es lo que más fallos
  compartidos explica y no se puede simular. Pide otra medición con
  evaluadores.
- Los bancos públicos con estos cuatro modelos, la tercera pasada y la
  repetición en la reserva.

## Comprobaciones al cerrar

**Recálculo de cinco cifras al azar.** Se sortearon cinco de 35 cifras de
este documento, con una semilla sacada del sha256 de la versión enviada a
revisar (`analisis/z_cinco.py`), y se recalcularon por otro camino
(`analisis/z_recalculo.py`: lee los JSON de `importar --guardar`, las
respuestas en bruto y los lotes, sin usar los scripts del análisis). **Las
cinco coinciden:**

| Cifra | En el documento | Recalculada |
|---|---|---|
| Acierto en firmes de desarrollo, Claude Opus 5.6 | 82,8 % | 82,8 % (64 correos) |
| Acierto en firmes de desarrollo, GPT-6.3 Astra | 78,4 % | 78,4 % (67 correos) |
| Dudas de Claude Opus 5.6 en los correos cortados de la reserva | 5 de 8 | 5 de 8, contadas en las respuestas en bruto |
| Correos de la reserva que fallan los cuatro | 8 de 63 | 8 de 63 |
| `forward_backward_flow` cambia entre pasadas | 14,7 % | 32 de 218 pares, 14,7 % |

Cinco cifras que coinciden no validan las demás.

**Revisión por un quinto modelo.** GPT-6.2 Sol, que no es ninguno de los
cuatro medidos, revisó una versión anterior de este documento junto con el
diario, en un sandbox aislado y sin acceso a los datos reservados. Devolvió
15 hallazgos. Las cuentas que no le cuadraban (lotes de «10 correos», el
ahorro de caracteres, el exceso del experimento) eran explicaciones que
faltaban, y se han añadido. Las afirmaciones que iban más allá de los datos
se han corregido:

- Decía que repetir un lote cambia lo mismo que cambiar de modelo. **Era
  falso**: comparaba cambios de nivel con diferencias de acierto. Medido, dos
  modelos discrepan en el nivel alrededor del doble que un modelo consigo
  mismo. Está corregido en el resumen, en «Acierto sin F» y en «Repetición».
- Decía que la reserva había desmentido las propuestas. Lo que hay es una
  regla fijada de antemano que no pasan, con diferencias dentro del ruido.
- Decía que el modelo que más rechaza es el que más acierta en lo que
  acepta, y que `READING_LATER` falla igual en los cuatro. Ninguna de las
  dos cosas se sigue de las cifras.
- Decía que ninguna regla del ensayo P3 recupera lo que pierde la capa, sin
  decir que eso es en firmes.
- Faltaba decir que la prioridad de los firmes se fijó después del piloto,
  que los lotes del piloto no llevan el mensaje definitivo, que hubo un
  relanzamiento, qué cambios locales hacen falta para reproducir, qué límites
  tienen los intervalos y qué significan los términos.
- Faltaba la cuenta del exceso en el experimento del párrafo, y decir que la
  variante cambia también el sitio del párrafo.
- La prueba futura mezclaba dos cambios en uno; ahora son dos pruebas.

Queda sin resolver de esa revisión, a decisión del mantenedor: el diario
nombra el número del correo que el saneado deja sin texto (venía en el
encargo y está desde el diseño inicial), sin unirlo a su nivel.

## Lo que esto no demuestra

- **El aislamiento es lo que declaran los evaluadores.** Cada uno corre en
  un sandbox aparte y dice qué ha abierto, pero no hay un registro
  independiente que lo compruebe. Un evaluador podría haber usado algo y no
  declararlo.
- **No demuestra que los cuatro modelos sean iguales.** Demuestra que con
  45 a 67 correos firmes no se distinguen: una diferencia de menos de 6 a 12
  puntos no se vería.
- **No dice nada de correo real.** Los 240 correos son inventados, de un
  solo perfil ficticio y con familias de casos elegidas para ser difíciles.
  El acierto aquí no es el acierto en una bandeja de verdad.
- **No dice nada de los bancos públicos ni de las mediciones anteriores.**
  No se midieron con estos modelos. El recorte se decidió por coste, con
  seis lotes ya vistos.
- **No dice nada de una instalación concreta.** Se midió la configuración
  plantilla del repositorio en `1b4d5f4`, no la de ningún usuario.
- **Los niveles esperados son de una persona**, y una parte se decidió con
  ayuda de Claude Opus 5.6, que es uno de los modelos medidos. Parte de los
  fallos pueden ser del nivel y no del scoring. Que los no firmes acierten
  mucho menos encaja con eso, pero no lo prueba: también pueden ser,
  sencillamente, correos más difíciles.
- **La cifra principal se eligió después de ver un lote.** Dar prioridad a
  los firmes fue un cambio posterior al piloto.
- **Los intervalos son condicionales a este banco y a estas ejecuciones**, y
  tratan los correos como independientes. Pueden ser optimistas.
- **Los fallos compartidos no señalan una causa.** Que los cuatro modelos
  fallen el mismo correo descarta al modelo concreto, no elige entre los
  criterios, la aritmética, el nivel esperado y lo que los cuatro reciben
  igual.
- **No se midió con el mensaje definitivo en todos los lotes.** Los cuatro
  del piloto son anteriores a dos frases del mensaje.
- **Los evaluadores no son el plugin en uso.** Son subagentes con un fichero
  de instrucciones y un lote de diez correos cortados a 1.500 caracteres,
  sin destinatarios ni historial. El plugin real le da más contexto al
  principal.
- **La repetición es corta.** Dos pasadas, y solo en 6 de los 15 lotes de
  desarrollo. En la reserva y en el ensayo P3 hay una sola pasada: sus
  diferencias llevan dentro el ruido de repetir.
- **Las propuestas se eligieron entre unas 25 variantes** con 107 correos.
  Que en la reserva no pasen la regla era lo esperable para mejoras de ese
  tamaño; no demuestra que sean malas, solo que no hay prueba de que sean
  buenas.
- **El experimento del párrafo y el ensayo P3 no aíslan una causa.** El
  primero, por tamaño; el segundo, porque la capa cambia seis criterios a la
  vez.
- **El coste no está medido por modelo.** Solo hay una media de unos 240
  créditos por lote con todo incluido, sacada de una tanda de 20 lotes.

---

> Elaborado con asistencia de IA; requiere revisión humana.
