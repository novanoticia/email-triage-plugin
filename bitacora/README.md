# Bitácora de la campaña de mejora (diciembre de 2026)

Rama de estado de la campaña. **No lleva PR y no se fusiona.** Guarda lo que
una sesión nueva necesita para seguir sin el chat: un fichero por paquete y
los datos en bruto.

## Cómo está organizada

| Fichero | Qué contiene |
|---|---|
| `0.md` | Fase 0: línea base, piloto de coste y plan ajustado |
| `cambios.md` | Decisiones del mantenedor posteriores al encargo; mandan sobre él |
| `creditos.md` | Lecturas de gasto que da el mantenedor, por tramo |
| `A.md` … `H.md` | Un fichero por paquete (se crean al empezar cada uno) |
| `encargos/` | El texto que recibe cada subagente, tal cual |
| `datos/<paquete>/` | Datos en bruto y los scripts que los reproducen |

Cada fichero de paquete dice, en este orden: qué está hecho, qué falta, las
cifras con la orden que las reproduce, los créditos gastados y el paso
siguiente.

## Cómo retomar la campaña

1. Abre una sesión nueva y pega el encargo con la primera línea
   `SESIÓN: directora` (o `SESIÓN: paquete X` para un solo paquete).
2. La sesión lee `bitacora/0.md` y el fichero del paquete, y sigue desde el
   «Paso siguiente» que ponga allí.

## Qué no hay aquí, a propósito

- El texto de los ataques que S0 no detecta hoy (incluidos los del anexo A del
  encargo). De ellos solo se anotan el recuento y el tipo.
- Correos reales, direcciones reales o datos personales. Todos los correos son
  inventados y sus direcciones acaban en `example.invalid`.
- Secretos o claves.

## Convenciones

- Cada cifra lleva al lado el fichero de datos y la orden que la reproduce.
- Se separa siempre lo **comprobado**, la **hipótesis** y la **propuesta**.
- Si una prueba no se hizo o un modelo no respondió, la casilla queda vacía y
  se explica por qué.

---

> Elaborado con asistencia de IA; requiere revisión humana.
