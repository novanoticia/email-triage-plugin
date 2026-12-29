# Paquete E · Revisión adversarial y mutación

Sobre `main` `843a57e` (v3.28.23). Encargos: `encargos/E1.md`, `encargos/E2.md` y `encargos/correcciones.md`.

## Primera parte, mutación — hecha

- PR 3 en borrador: https://github.com/novanoticia/email-triage-plugin/pull/248 (rama `perplexity/tests-mutacion`, punta `da8504b`). 83 tests nuevos; el plugin no cambia.
- Escribió Claude Opus 5.6; revisó GPT-6.3 Astra, ejecutando: «conservar, con retoques», hechos en `da8504b`.

| Función (con sus privadas) | Mutantes | Antes | Después | Equivalentes / sin cubrir |
|---|---|---|---|---|
| `cmd_sanitizar` | 390 | 78,2 % | 94,1 % | 14 / 9 |
| `cmd_scoring` | 408 | 82,4 % | 93,4 % | 26 / 1 |
| `cmd_montar_mover` | 143 | 75,5 % | 99,3 % | 1 / 0 |
| `applescript_quote` | 13 | 69,2 % | 76,9 % | 3 / 0 |
| `cmd_registrar` | 176 | 75,6 % | 94,3 % | 6 / 4 |
| `cmd_cerrar_lote` | 28 | 78,6 % | 100 % | 0 / 0 |
| `cmd_verificar_sesion` | 122 | 69,7 % | 95,9 % | 5 / 0 |
| `cmd_cerrar_deshacer` | 91 | 80,2 % | 98,9 % | 1 / 0 |
| `cmd_limpiar_tmp` | 54 | 66,7 % | 85,2 % | 5 / 3 |
| **Total** | **1.425** | **77,7 %** | **94,5 %** | **61 / 17** |

- El porcentaje cuenta como detectados los 4 mutantes que agotan el tiempo (todos en `cmd_sanitizar`). Muertos estrictos: de 1.103 a 1.343 (77,4 % a 94,2 %).
- Datos y herramienta: `datos/E/mutacion/` (`antes.txt`, `despues.txt`, `resultados.jsonl`, `mutantes.json`, `equivalentes.json`). Orden, desde esa carpeta y con una copia del repositorio al lado: `python mutar.py lista`, `traza`, `correr cubre`, `correr clase`, `correr nuevos`, `resumen`. Informe: `datos/E/mutacion-informe.md`; revisión: `datos/E/mutacion-revision.md`.
- Comprobado por la dirección en `da8504b`: 1.847 tests en verde con Python 3.13, 3.12 y 3.9; i18n válido. Los 83 tests pasan con la rama de correcciones (`29e2555`) fusionada encima en local.
- **Lo que no demuestra:** los 61 equivalentes lo son por razonamiento (el revisor repasó 10); no se pasó la suite entera contra cada superviviente; nada probado en macOS.

## Segunda parte, revisión — hecha

- Tres revisores por separado, con la misma lista: GPT-6.3 Astra (5 hallazgos), Gemini Helium (13) y Grok 4.7 (5). Astra no miró tres puntos por sus límites (sesión válida indebida, inyección en AppleScript, filtro de privacidad); los cubrieron los otros dos.
- Un cuarto modelo (Claude Opus 5.6) intentó refutar cada uno, y también tres candidatos de la mutación y dos del revisor de los tests. **De 26 fallos distintos: 10 confirmados, 3 dudosos y 13 refutados.** Ninguno pierde ni borra correo. Tabla: `datos/E/revision/refutacion.md`; un test en rojo por confirmado en `datos/E/revision/tests-en-rojo/`.

| Id | Qué pasa | Decisión |
|---|---|---|
| C1 | Con el filtro de datos bancarios, un IBAN o una tarjeta con raya, puntos o ancho completo se envía | Arreglar |
| C7 | Un término privado partido por ciertos caracteres invisibles se envía | Arreglar |
| C2 | Un `config.yaml` de la base que es un enlace roto o un directorio hace que su filtro se ignore | Arreglar |
| C3 | Si la última línea del diario no acaba en salto, el registro siguiente se pierde con `ok: true` | Arreglar |
| C4 | Una escritura a medias devuelve `ok: true` | Arreglar |
| C8 | Python 3.9 no lee fechas con `+0100` ni con décimas | Arreglar |
| C5 | Un reintento fallido tapa un movimiento confirmado y se deja de ofrecer deshacer | Arreglar; lo aprueba el mantenedor |
| C6 | Un lote sin recibo sale `valido` si su sesión es anterior al 18-10-2026 | Arreglar; lo aprueba el mantenedor |
| C9 | «Dejar en su buzón» se planifica como movimiento si la tilde viene descompuesta | Documentar |
| C10 | El correo del segundo exacto del límite entra en la lectura ordenada | Documentar |

- Dudosos: forzar el volcado a disco en `registrar`; el buzón con tilde descompuesta al mover (hace falta un Mac); y la fila perdida si falla el bloqueo mientras `compactar` rota el diario (solo reproducido simulando el fallo).
- **PR 8 en borrador:** https://github.com/novanoticia/email-triage-plugin/pull/249 (rama `perplexity/correcciones`, punta `6e22b67`, v3.28.24, dieciséis commits: un par test y arreglo por fallo, versión y línea base de i18n). Incluye el caso del saneado que encontró el mantenedor (`cambios.md`, punto 29).
- Escribió Claude Opus 5.6; revisó Gemini Helium en tres rondas. La primera encontró que el filtro nuevo pasaba de un segundo con 100.000 caracteres (5,6 s) y retenía de más un 10 % de las referencias con año; la segunda, otra entrada por encima del segundo; se cambió de enfoque (tablas fijas en vez de la normalización Unicode completa) y la tercera dice «se puede publicar». Informe: `datos/E/correcciones-informe.md`; revisión: `datos/E/correcciones-revision.md`.
- Comprobado por la dirección en `6e22b67`: 1.811 tests en verde con Python 3.13, 3.12 y 3.9; i18n válido; huella `fbf2b22f12dc2a2c434d`; anexo A en 0 de 12 y 0 de 6.
- C5 y C6 van marcados como decisión del mantenedor, con la orden para quitarlos.
- **Coste que se dice en el PR:** con el filtro de datos bancarios se retienen de más algunos números corrientes (por 10.000: 711 teléfonos internacionales 4.4.4.4, 495 pares de teléfonos 4.4, 342 pedidos 4.4.4.4); 143 líneas añadidas y 62 quitadas en `triage_helpers.py`, frente a unas 35 estimadas.

## Créditos

Sin lectura propia del paquete; ver `creditos.md`. Tope: 16.000.

---

> Elaborado con asistencia de IA; requiere revisión humana.
