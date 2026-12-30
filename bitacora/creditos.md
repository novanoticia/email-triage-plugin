# Créditos

**La dirección no ve el gasto.** Su contador de la tarea marca 0 (última
lectura: 29-12-2026, al empezar el turno de las 06:19). Las cifras de esta
tabla son las lecturas del contador «Perplexity para ingeniería» que da el
mantenedor. Nada de aquí es una estimación.

| Momento | Lectura del contador | Gasto del tramo | Tope del tramo | Queda del bono |
|---|---|---|---|---|
| Antes de empezar | 5.518 de 105.000 | — | — | 99.482 |
| Cierre de la fase 0 (29-12, 06:19) | 10.202 de 105.000 | 4.684 | 3.000 | 94.798 |
| 29-12, 07:38 (A cerrado; primera parte de C cerrada; D, F y arneses en revisión) | 23.374 de 105.000 | 13.172 | ver nota | 81.626 |
| 29-12, 10:33 (C, F y H cerrados; PR 244, 245 y 246 fusionados) | 31.250 de 105.000 | 7.876 | ver nota | 73.750 |
| 30-12, 08:13 (E cerrado; PR 247, 248 y 249 fusionados) | 38.871 de 105.000 | 7.621 | 16.000 (E) | 66.129 |
| 30-12, cierre de la primera tanda de G (ocho sesiones) | 44.546 de 105.000 | 5.675 | 18.000 (G) | 60.454 |
| 30-12, 10:04 (B en marcha en otra sesión: piloto y primera tanda) | 50.588 de 105.000 | 6.042 | 34.000 (B) | 54.412 |
| 30-12, 11:47 (segunda tanda de G cerrada; B sigue en su sesión) | 71.500 de 105.000 | 20.912 | ver «Situación» de las 11:47 | 33.500 |
| 30-12, 12:51 (tercera tanda de G cerrada; B abre la reserva) | 80.417 de 105.000 | 8.917 | sin reparto del mantenedor entre B y G | 24.583 |
| 30-12, 13:52 (B terminado; PR 250 fusionado; G cerrado) | 90.063 de 105.000 | 9.646 | 4.000 para el PR 250 y el cierre de G; el resto es de B | 14.937 |
| 30-12, 16:01 (PR 251 fusionado; PR 252 abierto y sus ocho sesiones medidas) | 96.003 de 105.000 | 5.940 | 6.500 (5.500 para el PR 252 y las sesiones; 1.000 para el PR 251) | 8.997 |

- **Tramo de 07:38 a 10:33: 7.876 créditos** para las dos pasadas de la
  segunda parte de C y su revisión, el cierre de F y su PR, H escrito y
  revisado, y la corrección del PR 244 pedida por el mantenedor, que llevó
  siete rondas. El contador no separa por paquete: el reparto no se puede
  medir. A las 10:33 va gastado el 29,8 % del bono.
- **Lo que queda por repartir (73.750):** B 26.000, E 16.000, G 18.000 e
  informe final 3.000 suman 63.000. Quedan 10.750 para el PR 8, el PR
  pequeño de los arneses, el cierre de A y la reserva.
- **Tramo de 10:33 a 08:13 del día 30: 7.621 créditos** para E entero (mutación,
  tres revisores, refutación, arreglos y tres rondas de revisión), el PR
  pequeño de los arneses, el caso del saneado del PR 8 y el repaso de choques
  de A. E queda dentro de su tope de 16.000. Va gastado el 37,0 % del bono.
- **Lo que queda por repartir (66.129):** B 26.000, G 18.000 e informe final
  3.000 suman 47.000. Quedan 19.129 de margen.
- La fase 0 pasó su tope en 1.684 créditos.
- **Tramo de 06:19 a 07:38: 13.172 créditos** para A entero, la primera
  parte de C, D y F con una vuelta de revisión cada uno, los tests y arreglos
  de los arneses y la dirección. El contador es uno solo: no se puede repartir
  por paquete. Los topes de esos paquetes suman 25.000 (A 10.000, C 9.000, D
  4.000, F 2.000); los arneses no tenían tope propio.
- Lo que encarece: cada mensaje de un subagente despierta a la dirección, y
  su hilo, que es largo, se relee entero. Desde las 07:38 la dirección agrupa
  respuestas y no contesta los mensajes que no piden decisión.
- Los topes de los paquetes se mantienen. La reserva baja de 7.000 a 4.798.
- Sin dato: qué parte de la fase 0 fue el piloto. El contador es uno para
  toda la tarea.

## Topes vigentes

| Bloque | Tope |
|---|---|
| A. Banco de correos | 10.000 |
| B. Medición con varios modelos | 42.000 (26.000 al empezar; 34.000 desde el 30-12 a las 10:04, sin los bancos públicos; 42.000 desde las 11:47, con el ensayo P3 antes de la reserva) |
| C. Detección de ataques | 9.000 |
| D. Saneado | 4.000 |
| E. Revisión y mutación | 16.000 |
| F. CI | 2.000 |
| G. Sesiones completas | 18.000 |
| H. ICD 203 | 2.000 |
| Informe final | 3.000 |
| Reserva | 4.798 |
| **Total que queda** | **94.798** |

## Situación el 30 de diciembre a las 10:04

Lectura del mantenedor: 50.588 de 105.000, el 48,2 % del bono. Quedan 54.412.

| Bloque abierto | Tope | Gastado según el mantenedor | Le queda |
|---|---|---|---|
| B. Medición con varios modelos | 34.000 | 6.042 | 27.958 |
| G. Sesiones completas | 18.000 | 5.675 | 12.325 |
| Informe final | 3.000 | 0 | 3.000 |
| **Comprometido** | | | **43.283** |
| **Margen sin asignar** | | | **11.129** |

- Las tres cifras de gasto son del mantenedor; esta sesión no puede leer el
  contador. El reparto entre G y B lo da él, porque el contador es uno solo
  y B corre en otra sesión a la vez.
- La tabla «Topes vigentes» de arriba es el reparto del 29-12 con el tope de
  B corregido; su total ya no es el que queda.
- El aviso del 50 % (52.500) queda a 1.912 créditos de la última lectura.

## Situación el 30 de diciembre a las 11:47

Lectura del mantenedor: 71.500 de 105.000, el 68,1 % del bono. Quedan 33.500.
El aviso del 50 % (52.500) quedó atrás en este tramo; el del 75 % son 78.750,
a 7.250 créditos.

| Bloque abierto | Tope | Gastado | Le queda |
|---|---|---|---|
| B. Medición con varios modelos | 42.000 | unos 22.400 (estimación de la sesión de B) | unos 19.600 |
| G. Sesiones completas | 18.000 | unos 10.300 (lo que queda del contador tras restar B) | unos 7.700 |
| de ellos, escenarios 7 y 6 (ocho sesiones) | 3.500 | 0 | 3.500 |
| Informe final | 3.000 | 0 | 3.000 |
| **Comprometido si B y G agotan su tope** | | | **unos 30.300** |
| **Margen sin asignar** | | | **unos 3.200** |

- El contador es uno solo y B corre a la vez en otra sesión: el reparto entre
  B y G es una estimación del mantenedor, no una medida.
- Segunda tanda de G (16 sesiones): unos 4.625 créditos, la diferencia entre
  los 10.300 de ahora y los 5.675 del cierre de la primera.
- Si G se queda en los 3.500 de esta tanda, comprometido son unos 26.100 y el
  margen, unos 7.400. Lo que falta de G después de las sesiones (las cinco
  instrucciones, el borrador del `SKILL.md` y su documento) sale de los 4.200
  restantes de su tope.

## Situación el 30 de diciembre a las 12:51

Lectura del mantenedor: 80.417 de 105.000, el 76,6 % del bono. Quedan 24.583.
El aviso del 75 % (78.750) quedó atrás en este tramo; el del 90 % son 94.500,
a 14.083 créditos.

- Tope nuevo: 4.000 créditos como máximo para un PR de tres arreglos
  (`perplexity/correcciones-2`) y para cerrar G sin sesiones nuevas.
- Informe final: 3.000, sin gastar. Espera a B.
- B: tope de 42.000. Esta sesión no sabe cuánto lleva gastado B a esta hora;
  el mantenedor no ha dado reparto de este tramo.
- Las ocho sesiones de prueba del borrador del `SKILL.md` no tienen
  permiso: se harán solo si sobra saldo cuando B termine.

## Situación el 30 de diciembre a las 13:52

Lectura del mantenedor: 90.063 de 105.000, el 85,8 % del bono. Quedan 14.937.
El aviso del 90 % son 94.500, a 4.437 créditos: se cruzará en este tramo.

| Trabajo con permiso | Tope |
|---|---|
| PR de textos (`perplexity/textos`, 3.28.26) y ocho sesiones con esa rama | 5.500 |
| PR del banco (`perplexity/banco-v2`) | 1.000 |
| **Comprometido** | **6.500** |
| Quedaría para el informe final y el PR de documentos | 8.437 |

- B está terminado; esta sesión no sabe su gasto final. El tramo de 12:51 a
  13:52 son 9.646 créditos entre B y esta sesión, sin reparto.
- El informe final y el PR de documentos van después, con otra lectura.


## Situación el 30 de diciembre a las 16:01

Lectura del mantenedor: 96.003 de 105.000, el 91,4 % del contador. Quedan 8.997.
El aviso del 90 % (94.500) quedó atrás en el tramo de 13:52 a 16:01.

| Trabajo con permiso | Tope |
|---|---|
| Retoques del PR 252, en un solo push y sin sesiones | 800 |
| Informe final y PR de documentos | 3.000 |
| **Comprometido** | **3.800** |
| Quedaría sin gastar, por orden del mantenedor | 5.197 |

- Gastado del bono a las 16:01: 90.485 (96.003 menos los 5.518 de antes de
  empezar). Es la suma de los diez tramos de la tabla.
- Lo gastado desde las 16:01 no tiene lectura todavía.
