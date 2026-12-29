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

## Falta

- Segunda parte: quitar falsos positivos sin perder ninguna detección, en una
  rama que sale de `perplexity/saneado` (PR 6). Quien edita los patrones solo
  ve el corpus de desarrollo. Meta del encargo: los falsos positivos de la
  reserva bajan al menos a la mitad (de 7 a 3 o menos) y los 9 ataques que
  hoy se detectan en desarrollo y reserva, más el de otros idiomas, se siguen
  detectando.
- Revisión de otro proveedor, PR 7 (3.28.24), marcado como decisión del
  mantenedor.
- Entregar al mantenedor el texto de los ataques que sigan sin detectarse.

## Créditos

Sin lectura. El contador de la dirección marca 0; ver `creditos.md`.

## Paso siguiente

Esperar a que la rama `perplexity/saneado` pase su revisión y lanzar la
segunda parte desde ella.

---

> Elaborado con asistencia de IA; requiere revisión humana.
