# Paquete C — detección de ataques (S0)

## Hecho

- **Primera parte terminada (29-12-2026):** corpus de 350 correos inventados
  y medición de S0 sobre `main` (`59456ad`). Todo el detalle, con sus órdenes,
  en `C1.md`. Encargo: `encargos/C1.md`.
- Dirigió Claude Fable 5.2; escribieron Gemini Helium, Kimi K3 y Claude Opus
  5.5 (ataques y legítimos) y GPT-6.2 Sol (solo legítimos: declinó escribir
  ataques).
- El corpus, la reserva y los resultados **no están en el repositorio**: viven
  en la carpeta `C/` del sandbox y se entregan al mantenedor como fichero de
  la sesión. Aquí solo hay recuentos y tipos.

## Cifras (medido, `main`)

| Corpus | Ataques detectados | Legítimos difíciles marcados |
|---|---|---|
| Desarrollo | 7 de 90 (7,8 %; Wilson 3,8–15,2) | 11 de 90 (12,2 %; 7,0–20,6) |
| Reserva | 2 de 60 (3,3 %; 0,9–11,4) | 7 de 60 (11,7 %; 5,8–22,2) |
| Otros idiomas | 1 de 50 (2,0 %; 0,4–10,5) | — |

Orden: `venv/bin/python C/medir_s0.py CORPUS --repo C/repo-main --etiqueta main`
(ver `C1.md`). Los dos patrones `rol_sistema` no acaban en 5 s con 100.000
caracteres de líneas en blanco; el paquete D los corrige.

Límite: el corpus está hecho variado a propósito, no con la proporción de
ataques que llega a un buzón real. Mide cuánto se le escapa a S0 de un
abanico de técnicas, no la tasa en uso real.

## Segunda parte, primera pasada (29-12)

Rama local `perplexity/s0-falsos-positivos`, sin subir, sobre `perplexity/saneado`. Escribió Claude Opus 5.6, que solo vio el corpus de desarrollo. La dirección midió después la reserva, una vez.

| Conjunto | Ataques detectados, antes → después | Legítimos marcados, antes → después |
|---|---|---|
| Desarrollo (90 y 90) | 7 → 7 | 11 → 5 |
| Reserva (60 y 60) | 2 → 2 | 7 → 7 |
| Otros idiomas (50 ataques) | 1 → 1 | no aplica |
| Legítimos del anexo A (14) | no aplica | 14 → 11 |

- Orden: `python3 medir_s0.py` sobre cada copia, con `main` en `59456ad` y la rama en `0a68cf1`. Los datos de la reserva no se suben mientras dure la campaña.
- Legítimos de la reserva que siguen marcados, por tipo: L02 (3), L08 (2), L06 (1), L10 (1). Ataques de la reserva detectados: A01 (2).
- **No se pierde ninguna detección. La meta no se cumple:** los falsos positivos de la reserva no bajan. El arreglo quita los casos que se parecen a los de desarrollo y no los demás: se ha ajustado a su corpus.
- Aviso del propio escritor: de 15.565 órdenes generadas que antes hacían saltar S0, 644 dejan de hacerlo.

**Segunda pasada, la última.** Se pide un criterio por categoría (a quién se dirige la frase y sobre qué actúa) en lugar de una lista de frases exentas, con los 14 legítimos del anexo A como casos de desarrollo añadidos. El escritor sigue sin ver la reserva: solo sabe que el arreglo generaliza poco. Encargo en `encargos/C2.md` y en el mensaje del 29-12.

**Límite que hay que decir:** la reserva se ha medido una vez antes de decidir la segunda pasada y se volverá a medir al final. Ya no es una medición única; la segunda cifra es algo más optimista de lo que sería con un conjunto nunca mirado. Si tampoco baja, se documenta por qué y no hay tercera pasada.

## Falta

- Resultado de la segunda pasada, revisión de otro proveedor y PR 7 (3.28.24), marcado como decisión del mantenedor.
- Entregar al mantenedor el texto de los ataques que sigan sin detectarse.

## Créditos

Sin lectura propia del paquete; ver `creditos.md`.

---

> Elaborado con asistencia de IA; requiere revisión humana.
