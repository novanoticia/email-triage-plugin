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
| B. Medición con varios modelos | 26.000 |
| C. Detección de ataques | 9.000 |
| D. Saneado | 4.000 |
| E. Revisión y mutación | 16.000 |
| F. CI | 2.000 |
| G. Sesiones completas | 18.000 |
| H. ICD 203 | 2.000 |
| Informe final | 3.000 |
| Reserva | 4.798 |
| **Total que queda** | **94.798** |
