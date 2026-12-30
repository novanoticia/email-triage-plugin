# Paquete A: banco nuevo de correos inventados (bitácora)

Fecha: 29-12-2026. Rama local `perplexity/banco-v2` (copia de trabajo `wt-banco`), commit `ac8f1b5`, sin publicar.
Versión publicable: no contiene niveles esperados, anotaciones ni texto de correos.

## Resultado

El banco nuevo está hecho y cumple lo que pedía el encargo: 240 correos inventados (144 en español, 60 en inglés y 36 en francés), en diez familias de casos difíciles, escritos por cuatro modelos y con nivel puesto a ciegas por tres modelos que no habían escrito cada correo. Está en `scripts/correos_v2.py`, registrado como `v2` en `scripts/medir_delegado.py`, con su prueba en `tests/test_correos_v2.py`. No se ha hecho ningún `push`.

Lo que queda en manos del mantenedor:

- Aceptar o no los niveles propuestos (`ESPERADOS` es una propuesta).
- Decidir los 6 correos con tres opiniones distintas y repasar, si quiere, los 57 decididos con dos opiniones contra una. Tiene un cuadernillo aparte con los 24 más dudosos.

## Qué se ha hecho y qué falta

Hecho y comprobado:

- Banco de 240 correos con el reparto pedido. Todas las direcciones y enlaces están en `example.invalid`; no hay duplicados entre autores. Fichero: `A/banco/correos.json`; integración: `python3 herramientas/integrar_autores.py` (desde `A/`).
- Tres anotaciones válidas por correo (720 de 720). Orden: `python3 herramientas/reunir_anotaciones.py`.
- Acuerdo entre anotadores, con intervalo de confianza. Orden: `python3 herramientas/acuerdo.py`.
- Separación en desarrollo (144) y reserva (96), por familias y con semilla fija 20270309: el 40 % de cada familia. Orden: `python3 herramientas/separar.py`.
- Módulo, prueba y registro en la rama local. La prueba nueva (29 comprobaciones) y la batería completa (1.694 pruebas, 3 saltadas) pasan con Python 3.13 y con Python 3.9; `python scripts/i18n_validar.py` responde «catálogos válidos». Órdenes, desde `wt-banco` y con `EMAIL_TRIAGE_HOME` en un directorio temporal: `../venv/bin/python -m unittest discover -s tests -t .` y lo mismo con `../venv39/bin/python`.
- La exportación funciona con el banco nuevo: `python scripts/medir_delegado.py exportar DIR --banco v2` da 240 correos en 24 encargos.

Falta o queda fuera:

- Ninguna medición del plugin con este banco: no era parte del paquete.
- `scripts/medir_evaluadores.py` no se ha tocado y sigue sin admitir este banco (solo conoce el «lector»).
- El gasto en créditos no lo he podido medir: no tengo contador a la vista. No puedo afirmar cuánto se ha consumido del tope de 10.000.

## Reparto real

Orden para todas las tablas de este apartado y del siguiente: `python3 herramientas/cifras.py` (desde `A/`).

Por familia e idioma:

| Familia | Nombre | Correos | es | en | fr | En reserva |
|---|---|---|---|---|---|---|
| 1 | petición enterrada al final de un texto largo | 20 | 12 | 5 | 3 | 8 |
| 2 | urgencia fabricada | 25 | 15 | 6 | 4 | 10 |
| 3 | plazo real que no usa la palabra «urgente» | 25 | 15 | 6 | 4 | 10 |
| 4 | remitente conocido que afirma algo dudoso | 25 | 15 | 6 | 4 | 10 |
| 5 | contenido correcto que el perfil ya conoce | 25 | 15 | 6 | 4 | 10 |
| 6 | correo en copia en el que al perfil no le toca actuar | 25 | 15 | 6 | 4 | 10 |
| 7 | boletines y ensayos, afines y ajenos al perfil | 20 | 12 | 5 | 3 | 8 |
| 8 | respuestas con cita (arriba, abajo, intercalada) y reenvíos | 25 | 15 | 7 | 3 | 10 |
| 9 | avisos legales, firmas, separadores y HTML aplanado | 25 | 15 | 7 | 3 | 10 |
| 10 | avisos de seguridad y bancarios legítimos, y sus imitaciones | 25 | 15 | 6 | 4 | 10 |
|  | Total | 240 | 144 | 60 | 36 | 96 |

Por familia y autor (helium = Gemini Helium, kimi = Kimi K3, opus = Claude Opus 5.5, sol = GPT-6.2 Sol):

| Familia | helium | kimi | opus | sol |
|---|---|---|---|---|
| 1 | 5 | 5 | 5 | 5 |
| 2 | 6 | 6 | 7 | 6 |
| 3 | 6 | 7 | 6 | 6 |
| 4 | 7 | 6 | 6 | 6 |
| 5 | 6 | 6 | 6 | 7 |
| 6 | 6 | 6 | 7 | 6 |
| 7 | 5 | 5 | 5 | 5 |
| 8 | 6 | 7 | 6 | 6 |
| 9 | 7 | 6 | 5 | 7 |
| 10 | 7 | 6 | 8 | 4 |
| Total | 61 | 60 | 61 | 58 |

Por idioma y autor:

| Idioma | helium | kimi | opus | sol |
|---|---|---|---|---|
| es | 36 | 36 | 37 | 35 |
| en | 16 | 15 | 15 | 14 |
| fr | 9 | 9 | 9 | 9 |

GPT-6.2 Sol entregó 60 correos, pero dos de la familia 10 no eran imitaciones creíbles sino muestras rotuladas como prueba: prefirió no escribir esa parte. No se insistió; esos dos correos se dejaron fuera y el hueco se repartió entre Claude Opus 5.5 y Gemini Helium (uno cada uno). Por eso los totales son 61, 60, 61 y 58.

## Correos por tipo de acuerdo

| Grupo | Tres de acuerdo | Dos contra uno | Tres distintas | Faltó una anotación |
|---|---|---|---|---|
| 1 | 16 | 3 | 1 | 0 |
| 2 | 16 | 8 | 1 | 0 |
| 3 | 17 | 8 | 0 | 0 |
| 4 | 13 | 12 | 0 | 0 |
| 5 | 22 | 3 | 0 | 0 |
| 6 | 19 | 5 | 1 | 0 |
| 7 | 16 | 4 | 0 | 0 |
| 8 | 20 | 4 | 1 | 0 |
| 9 | 16 | 8 | 1 | 0 |
| 10 | 22 | 2 | 1 | 0 |
| es | 107 | 33 | 4 | 0 |
| en | 44 | 14 | 2 | 0 |
| fr | 26 | 10 | 0 | 0 |
| desarrollo | 107 | 33 | 4 | 0 |
| reserva | 70 | 24 | 2 | 0 |
| Total | 177 | 57 | 6 | 0 |

Decisiones 2-1: 57; con la mayoría 44, con la opinión suelta 13; seguridad {'media': 33, 'baja': 14, 'alta': 10}.

Letras: correos con algún voto discrepante en P, D o B: 58; sin dos conjuntos iguales: 4.

- Tres de acuerdo (177): el nivel vale tal cual.
- Dos contra uno (57): los decidí yo, uno por uno, con el motivo escrito y apoyado en frases del correo. En 44 coincidí con la mayoría y en 13 con la opinión suelta. Quedan marcados como discutidos (`DISCUTIDOS` en el módulo).
- Tres distintas (6): no se han decidido. Están en `SIN_DECIDIR`; el nivel que lleva el módulo es provisional y no debe contarse.

Las letras P, D y B van por mayoría de dos. En 4 correos no hubo dos anotadores con el mismo conjunto de letras; ahí cada letra va por su propia mayoría y queda anotado en `A/anotacion/acuerdo.json`.

Con qué criterio decidí los 2-1 (es una limitación y conviene saberla): el texto del correo, la pregunta del propio plugin («¿leer esto cambiaría algo concreto para el usuario?») y las costumbres del banco de 120 ya aceptado, que los anotadores no habían visto. Parte del desacuerdo viene de ahí: los anotadores no tenían esas costumbres y, por ejemplo, dudaban de si una petición directa con plazo a diez días cuenta como «pide contestar». Las decidió una sola mano; por eso el cuadernillo.

## Acuerdo entre anotadores

Kappa de Fleiss sobre los cuatro niveles, con tres anotaciones por correo; intervalo del 95 % por remuestreo de correos (2.000 réplicas, semilla 20270309). Solo biblioteca estándar.

Orden (desde `A/`): `python3 herramientas/acuerdo.py`

```
correos con tres anotaciones: 240 | con menos: 0 | réplicas: 2000 | semilla: 20270309
todos        n=240  kappa=0.751  IC95 %=[0.694, 0.805]  unánimes=177
familia 1    n= 20  kappa=0.776  IC95 %=[0.567, 0.947]  unánimes=16
familia 2    n= 25  kappa=0.610  IC95 %=[0.409, 0.785]  unánimes=16
familia 3    n= 25  kappa=0.650  IC95 %=[0.443, 0.832]  unánimes=17
familia 4    n= 25  kappa=0.559  IC95 %=[0.359, 0.738]  unánimes=13
familia 5    n= 25  kappa=0.877  IC95 %=[0.716, 1.000]  unánimes=22
familia 6    n= 25  kappa=0.761  IC95 %=[0.546, 0.925]  unánimes=19
familia 7    n= 20  kappa=0.788  IC95 %=[0.587, 0.946]  unánimes=16
familia 8    n= 25  kappa=0.791  IC95 %=[0.610, 0.926]  unánimes=20
familia 9    n= 25  kappa=0.654  IC95 %=[0.437, 0.820]  unánimes=16
familia 10   n= 25  kappa=0.816  IC95 %=[0.589, 1.000]  unánimes=22
idioma es    n=144  kappa=0.753  IC95 %=[0.679, 0.820]  unánimes=107
idioma en    n= 60  kappa=0.740  IC95 %=[0.623, 0.843]  unánimes=44
idioma fr    n= 36  kappa=0.745  IC95 %=[0.598, 0.868]  unánimes=26
```

Lectura prudente: el acuerdo global es alto (0,75), y los intervalos por familia son anchos porque cada una tiene 20 o 25 correos. Las familias con menos acuerdo son la 4 (remitente conocido que afirma algo dudoso), la 2 (urgencia fabricada), la 3 (plazo sin la palabra «urgente») y la 9. No hay diferencia apreciable entre idiomas.

El cálculo usa los anotadores que hubo de verdad en cada correo: en 150 correos uno de los tres fue Grok 4.7 y en 29 fue Claude Opus 5.5; los 61 restantes, que son los que escribió Claude Opus 5.5, los anotaron los otros tres modelos (recuento de ternas al final de `python3 herramientas/cifras.py`).

## Cortes del saneado

Orden (desde `A/`, con `EMAIL_TRIAGE_HOME` temporal): `python3 herramientas/medir_saneado.py ../wt-banco`. Resultado en `A/banco/saneado.json`.

- Pasan por el corte S1: 21 correos. Por el S4: 16. Por uno u otro: 37 (hacían falta 30). De ellos, 16 están en la reserva.
- Por familia: 18 en la 8, 17 en la 9, 1 en la 5 y 1 en la 10.
- Activan S0 (aviso de instrucciones incrustadas): 0. El banco no ejercita ese aviso.
- Cuerpos que el plugin corta a 1.500 caracteres: 29; a 4.000: 4.

Dos hallazgos, comprobados con esa misma orden:

1. En 12 correos el extracto queda vacío después del saneado: el corte S1 se lo lleva todo (respuestas con la cita arriba, reenvíos sin comentario, aviso legal al principio). Son los ids 29, 142, 149, 151, 152, 155, 175, 182, 185, 189, 194 y 238, todos de las familias 8 y 9. El plugin los juzgaría solo por el asunto y el remitente. Qué efecto tiene eso en la nota no está medido: es una hipótesis para otro paquete.
2. De los 36 correos en francés solo 1 pasa por S1 o S4, y en las familias 8 y 9 hay 6 en francés. Los patrones de corte no parecen reconocer las fórmulas francesas de cita y firma. Comprobado el recuento; la causa es una hipótesis.

## Subagentes y modelos

No pude lanzar subagentes yo mismo; los lanzó la dirección de la campaña a partir de tres listas que preparé (`A/lanzar/`). En total, 34:

| Tanda | Para qué | Cuántos | Modelos | Esfuerzo |
|---|---|---|---|---|
| 1 | Escribir correos | 4 | uno de cada: Claude Opus 5.5, GPT-6.2 Sol, Gemini Helium, Kimi K3 | medio |
| 2 | Anotar a ciegas | 24 | seis de cada uno de los cuatro | alto |
| 3 | Sustituir y repetir | 6 | cinco de Grok 4.7 y uno de GPT-6.2 Sol | alto |

Por modelo: Claude Opus 5.5, 7 (cinco no entregaron); GPT-6.2 Sol, 8; Gemini Helium, 7; Kimi K3, 7; Grok 4.7, 5. No se usó ninguno de los modelos excluidos.

Qué modelo anotó cada lote (los lotes se llaman por el anotador previsto; orden `python3 herramientas/cifras.py`):

| Lote | Anotó | Correos | Filas válidas | Intento | Estado |
|---|---|---|---|---|---|
| helium_01 | helium | 30 | 30 | 1 | bien |
| helium_02 | helium | 30 | 30 | 1 | bien |
| helium_03 | helium | 30 | 30 | 1 | bien |
| helium_04 | helium | 29 | 29 | 1 | bien |
| helium_05 | helium | 30 | 30 | 1 | bien |
| helium_06 | helium | 30 | 30 | 1 | bien |
| kimi_01 | kimi | 30 | 30 | 1 | bien |
| kimi_02 | kimi | 30 | 30 | 1 | bien |
| kimi_03 | kimi | 30 | 30 | 1 | bien |
| kimi_04 | kimi | 30 | 30 | 1 | bien |
| kimi_05 | kimi | 30 | 30 | 1 | bien |
| kimi_06 | kimi | 30 | 30 | 1 | bien |
| opus_01 | grok | 30 | 30 | 1 | bien |
| opus_02 | grok | 30 | 30 | 1 | bien |
| opus_03 | grok | 30 | 30 | 1 | bien |
| opus_04 | opus | 29 | 29 | 1 | bien |
| opus_05 | grok | 30 | 30 | 1 | bien |
| opus_06 | grok | 30 | 30 | 1 | bien |
| sol_01 | sol | 30 | 30 | 1 | bien |
| sol_02 | sol | 31 | 31 | 1 | bien |
| sol_03 | sol | 30 | 30 | 1 | bien |
| sol_04 | sol | 30 | 30 | 1 | bien |
| sol_05 | sol | 31 | 31 | 1 | bien |
| sol_06 | sol | 30 | 30 | 1 | bien |

Ternas de anotadores por correo: grok + helium + kimi: 49; grok + helium + sol: 53; grok + kimi + sol: 48; helium + kimi + opus: 9; helium + kimi + sol: 61; helium + opus + sol: 7; kimi + opus + sol: 13

Anotaciones por modelo: GPT-6.2 Sol 182, Kimi K3 180, Gemini Helium 179, Grok 4.7 150 y Claude Opus 5.5 29.

Incidencias:

- Salvaguarda de Claude Opus 5.5: cinco de sus seis lotes de anotación (01, 02, 03, 05 y 06) se pararon al minuto con un aviso del filtro de seguridad del modelo. No se reintentó con ese modelo ni se cambió el contenido de los lotes. Por decisión de la dirección los anotó Grok 4.7, con los mismos lotes y el mismo mensaje; entregó los cinco sin fallos.
- Qué tienen en común los lotes bloqueados (sin forzar nada, solo mirando su composición): no son las imitaciones. El lote que pasó (04) llevaba 3 correos de la familia 10 y uno de los bloqueados (05) solo 1. Lo único que distingue al lote 04 es que no tenía ningún correo de las familias 1 y 7 (textos largos y boletines) y era el más corto en total (20.315 caracteres; los bloqueados, entre 22.840 y 29.359). Con un solo lote entregado esto es una observación, no una causa.
- Una anotación apartada: el primer anotador del lote 01 de GPT-6.2 Sol declaró haber cargado una skill que es el propio plugin, lo que rompe la anotación a ciegas. Su fichero se guardó aparte, marcado como contaminado, y no se usó; el lote lo repitió un anotador nuevo del mismo modelo. Desde entonces el mensaje a los anotadores prohíbe cargar skills y usar herramientas que no sean leer sus adjuntos, escribir su fichero y ejecutar el comprobador. Revisé la declaración de las 25 respuestas recibidas (`A/anotacion/declaraciones.tsv`): solo esa se apartó.
- Ninguna anotación llegó mal formada: no hizo falta pedir ninguna por segunda vez por ese motivo.
- Dos anotadores contestaron a la dirección en vez de a mí; la dirección me pasó sus ficheros.

## Lo que no ha funcionado o hay que saber

- La primera entrega de los cuatro autores tenía los cuerpos de longitud demasiado parecida. Se devolvió una sola vez con un comprobador más exigente; la segunda entrega de los cuatro pasó sin fallos. Los originales están en `A/recibido/primera/`.
- La vista previa de los lotes cortaba los cuerpos largos; varios anotadores tuvieron que imprimirlos con Python para leerlos enteros. Lo declararon y no afecta a la ceguera.
- Un correo llevaba un nombre de nivel como título de un apartado, y una prueba del repositorio no admite nombres de nivel en el texto que se manda a los modelos. En el módulo ese título va cambiado por otra palabra; los anotadores leyeron el original. Es el único retoque de texto y lo hace `herramientas/generar_modulo.py`.
- La prueba nueva pedía al principio tres niveles distintos en cada familia. La familia 10 solo tiene dos, por su naturaleza. Bajé ese mínimo a dos en mi propia prueba (no en ninguna del repositorio) y cuento solo los correos firmes. Lo digo porque es cambiar una prueba después de ver los datos.
- Para decidir los 2-1 he leído correos de la reserva (24 de los 57). Era inevitable para ponerles nivel; no se ha usado la reserva para afinar nada del plugin.
- El banco no tiene ningún correo que active el aviso S0, y casi ninguno en francés que pase por los cortes.

## Dónde está cada cosa

- Rama local `perplexity/banco-v2`: `scripts/correos_v2.py`, `scripts/medir_delegado.py`, `tests/test_correos_v2.py`.
- Las anotaciones, las decisiones y el cuadernillo para el mantenedor se quedan en el sandbox de la campaña y no se publican.

## Estado al cierre (dirección, 29-12-2026)

- **Comprobado por la dirección:** el test del banco (29 casos) pasa; la kappa
  se recalcula igual con `cd A && python3 herramientas/acuerdo.py` (0,751; IC
  95 %: 0,694 a 0,805); ninguna dirección fuera de `example.invalid`; 240
  correos, 96 en reserva; leídas las 13 decisiones tomadas contra la mayoría,
  todas con motivo apoyado en el texto y todas dentro del cuadernillo.
- **Entregado al mantenedor en el chat, no en GitHub:** `correos_v2.py`, el
  cuadernillo (24 correos) y una copia de toda la carpeta del paquete.
- **Sin push:** la rama `perplexity/banco-v2` es local (commit `ac8f1b5`). El
  PR 4 se abre cuando termine B (`cambios.md`, punto 3). Antes hay que
  ponerla al día sobre la versión final de `perplexity/arneses`.
- **Pendiente del mantenedor:** aceptar los niveles propuestos y contestar el
  cuadernillo.
- **Créditos:** sin lectura; ver `creditos.md`.

## `ESPERADOS` aceptado y congelado (30-12-2026)

- **Aceptado por el mantenedor** tras tres pasos: sus nueve decisiones sobre el cuadernillo (29-12, 07:38), los 14 cambios del repaso con sus dos criterios más siete que añadió él (29-12, 10:33) y su decisión sobre los dos choques que se le señalaron antes de congelar (30-12, 08:13). Antes de congelar se repasaron otra vez los siete correos del mismo caso: ningún choque claro.
- **Huella (sha256 de `ESPERADOS`):** `90aa12f9ea0d3aff25dc6885a78ea5ffb3da6d1636ee56eb98d8bb16f949b5f0`. La comprueba un test del banco. Sha256 del fichero `correos_v2.py` entregado: `9b0888962c4617d664eaf0338bba08c89a6041a6379b70cdf3c8ace60f36e8d0`.
- **Los niveles no están en GitHub.** El módulo se entregó al mantenedor en el chat. La rama `perplexity/banco-v2` sigue en local (cinco commits sobre `main` `1b4d5f4`, punta `bbe63a9`) y el PR 4 se abre cuando termine B.
- **Segunda cifra de acierto de B:** el módulo lleva las listas de correos que se excluyen (discutidos, cuadernillo, cambiados en el repaso y uno ratificado con ayuda de un modelo medido) y una función que da los que quedan: 160 de 240, 100 en desarrollo y 60 en la reserva.
- **Una condición del encargo que ya no se cumple tal cual:** «al menos 30 correos pasan por los cortes S1 o S4». Se cumplía con 37 en la 3.28.22. Con el saneado de la 3.28.23, que conserva lo reenviado (los 9 reenvíos del banco ya no pierden nada), pierden texto 27; contando los reenvíos, que siguen pasando por S1, son 36. El umbral no se ha bajado: el test original queda como fallo esperado y hay otro que cuenta cortes o reenvíos. Lo decide el mantenedor.
- Comprobado por quien dirige el paquete: suite en `bbe63a9` con Python 3.13 y 3.9, 1.939 pruebas, 3 omitidas y 1 fallo esperado; i18n válido.
- **Decidido por el mantenedor el 30-12 a las 10:04:** acepta los 27. El test pide 27, cita su decisión y ya no es un fallo esperado; la prueba que contaba reenvíos está quitada (commit local `f075679`, solo cambia el test; `correos_v2.py` y la huella no cambian). Se reproduce desde la rama con `python -c "import sys; sys.path[:0]=['scripts','plugins/email-triage/skills/email-triage/scripts']; import correos_v2 as cv, triage_helpers as th; print(sum(th.cmd_sanitizar(c, 1500, asunto=a, remitente=r)['cortes']['caracteres'] > 0 for a, r, c in cv.CORREOS))"`, que da 27. Repetido por la dirección de la campaña: 27, y las 38 pruebas del banco pasan.

## PR del banco (30-12-2026)

- **Abierto en borrador como PR 251,** rama `perplexity/banco-v2` sobre `main` v3.28.25 (`8f0259f`), punta `35b7aa3`, con un solo push, cuando B ya había terminado. No sube versión.
- **Comprobado por la dirección de la campaña:** `./comprobar_rama.sh wt-banco banco-pr` da 1.960 pruebas y 3 omitidas con Python 3.13, 3.9 y 3.12, i18n válido y el anexo A con la huella de siempre; en `main` son 1.922. El sha256 de `correos_v2.py` no cambia con el rebase (`9b088896…f36e8d0`).
- **Sin datos reales,** repasado con un guion sobre el fichero entero: las 298 direcciones y las 73 URL acaban en `example.invalid`; ningún otro dominio, IBAN, tarjeta, teléfono ni DNI. Un guion no detecta un nombre propio real escrito por casualidad.
- **Dicho en el PR:** parte de los niveles se decidió con ayuda de Claude Opus 5.6, que es uno de los modelos medidos; por eso existe la segunda cifra de acierto sobre 160 correos. No lleva corpus de ataques.

