# PR de textos, v3.28.26

Rama `perplexity/textos`, desde `main` en `8f0259f`. Trece commits locales, sin push:
`0de22b0` (textos y prueba nueva), `d505791` (versión e historial), `50ce7e3` (línea base i18n), `2f5571e`, `081efcf` y `da3e9f5` (ruta del desglose), y `08a22f4`, `601f64d` y `f6c73d7` (línea base i18n de cada uno); `deceddc` (límite del desglose de una sola pasada) y `4828eb2` (su línea base); `3172f07` (condición de lectura y prueba reforzada) y `e946ad2` (su línea base).

Rutas relativas a `plugins/email-triage/skills/email-triage/`. «Antes» son las líneas de `8f0259f`; «después», las de `50ce7e3`, salvo en el punto 3. El punto 3 no desplaza las líneas del `SKILL.md`; la corrección de la revisión baja una línea todo lo que sigue a la 702.

## Tamaño

| Fichero | Palabras antes | Después | Diferencia |
|---|---|---|---|
| `SKILL.md` | 8472 | 8426 | -46 |
| `references/criterios-catalogo.md` | 753 | 745 | -8 |
| `references/interfaz-revision.md` | 729 | 743 | +14 |
| `references/paso-5b-telemetria.md` | 547 | 565 | +18 |
| `references/modo-simulacion.md` | 308 | 306 | -2 |

`wc -lwc` del `SKILL.md`: 1064 / 8472 / 57923 antes; 1058 / 8426 / 57639 después (1057 / 8417 / 57557 antes del punto 3).

## Cambios, texto literal

### 1. `gate-cuerpo` y cobertura de criterios

`SKILL.md`, antes 696-719, después 695-712.

Antes:

```
Cuando se dispone del extracto sanitizado del cuerpo:

1. **Primer filtro rápido** — Evaluar asunto + remitente (hard rules + criterios 1-5)
2. **Si score parcial >= 1** — Analizar extracto del cuerpo con los 13 criterios core
3. **Si score parcial < 1 y remitente no está en ignorar** — Leer el extracto
   igualmente, pero el cuerpo debe aportar >= 4 puntos para alcanzar `review`

Este enfoque en dos pasadas evita procesar en profundidad correos que
claramente no son relevantes, pero no descarta correos con asuntos vagos
que podrían tener contenido valioso.

**Vía preferente (determinista, v3.8.19)**: la decisión de las dos pasadas
(leer o no el cuerpo, y con qué umbral) la mecaniza `triage_helpers.py
gate-cuerpo` a partir del score parcial de metadatos, en vez de aplicarla a
ojo:
[bloque de orden, sin cambios]
Devuelve `{"leer_cuerpo":bool, "umbral_min_cuerpo":int|null, "motivo":...}`.
Pasa `umbral_review` igual a `tiers.review` de tu config.
```

Después:

```
**Qué cuerpos se leen:**

- **Remitente en `remitentes_ignorar`**: no leas su cuerpo; el correo se
  descarta antes del scoring.
- **Los demás**: lee el extracto saneado, aunque el asunto sea vago (salvo el
  pase rápido de 4.H), y aplica la regla de cobertura de 4.B.

**Opcional**: `gate-cuerpo` aplica la regla de los ignorados. No es
obligatorio ejecutarlo:
[bloque de orden, sin cambios]
Devuelve `{"leer_cuerpo":bool, "umbral_min_cuerpo":int|null, "motivo":...}`.
`umbral_min_cuerpo` es informativo: el tier sale del score (4.C).
```

Frases que contradecían «Evalúa **todos** los criterios activos» (regla dura de 5.V):

| Dónde | Antes | Después |
|---|---|---|
| `SKILL.md`, antes 633-638, después 633-637 | «y el flag `core`. Evaluar todos los que tengan `activo: true`.» / «**Regla de cobertura**: los 13 criterios con `core: true` se evalúan SIEMPRE en cada correo; los 17 restantes solo cuando el correo lo amerita (ej: `motivated_stopping` solo aplica si el correo propone cerrar una cuestión abierta).» | «y el flag `core`.» / «**Regla de cobertura**: en cada correo, evalúa todos los que tengan `activo: true`. Excepciones: el modo veloz (solo los 13 con `core: true`) y los correos sin cuerpo evaluable (tabla de etiquetas del PASO 1.B).» |
| `SKILL.md`, antes 1023 | «- No evalúes los 30 criterios por igual: los 13 core siempre, el resto contextual» | (eliminada) |
| `criterios-catalogo.md`, antes 84-85, después 84 | «Los 17 restantes se evalúan cuando el correo lo amerita (ej: `motivated_stopping` solo aplica si el correo propone cerrar una cuestión abierta).» | «Los 17 restantes también se evalúan, salvo en modo veloz (regla de cobertura, 4.B).» |

El código ya exigía lo que dice ahora el texto: `scoring` devuelve `alerta_cobertura` si falta un criterio activo y `registrar` rechaza ese movimiento.

#### Corrección tras la revisión

El texto de 4.D había perdido la condición «Cuando se dispone del extracto sanitizado del cuerpo» y podía leerse como una orden de leer cuerpos con `puntuacion.leer_cuerpo: false`. Queda así (`SKILL.md` 695-704 y 713):

```
**Qué cuerpos se leen:**

- **Remitente en `remitentes_ignorar`**: no leas su cuerpo; el correo se
  descarta antes del scoring.
- **Los demás**: si `puntuacion.leer_cuerpo: true` y hay extracto saneado, léelo
  aunque el asunto sea vago (salvo el pase rápido de 4.H) y aplica la regla de
  cobertura de 4.B. Si no, usa solo asunto y remitente.

**Opcional**: `gate-cuerpo` aplica solo la regla de los ignorados; no mira
`puntuacion.leer_cuerpo`:
[bloque de orden, sin cambios]
Devuelve `{"leer_cuerpo":bool, "umbral_min_cuerpo":int|null, "motivo":...}`.
`umbral_min_cuerpo` es informativo: el tier sale del score (4.C).
```

La entrada del `CHANGELOG.md` lleva la misma condición.

Prueba reforzada: deshacer en memoria cada fragmento cambiado desde `8f0259f`, cada fichero entero o cada condición suelta hace fallar `tests/test_textos_instrucciones.py` (37 de 38 mutaciones; la otra es la línea de versión, que esta prueba no vigila).

### 2. Ficha completa

| Dónde | Antes | Después |
|---|---|---|
| `interfaz-revision.md`, 45-47, después 45-48 | «El formato completo de 4.F se reserva para `REPLY_NEEDED` y para cuando la persona pide `detalle #N`.» | «Cada `REPLY_NEEDED` se muestra siempre con la ficha completa de 4.F, además de su fila en la tabla (única excepción: el modo veloz). Los demás, solo si la persona pide `detalle #N`.» |
| `interfaz-revision.md`, 7-8 | «4.F queda como formato de **detalle**.» | «4.F queda como **ficha completa**.» |
| `SKILL.md`, antes 784-785, después 777-779 | «Prevalece sobre 4.F, que queda como formato de detalle, y sobre el «uno a uno» de 4.G.» | «Prevalece sobre el «uno a uno» de 4.G y sobre 4.F, que queda como ficha completa: cada `REPLY_NEEDED` la lleva siempre (salvo en modo veloz); los demás, con `detalle #N`.» |

### 4. `READING_LATER`

| Dónde | Antes | Después |
|---|---|---|
| `SKILL.md`, antes 656, después 655 | «Dejar en `carpetas.pendiente`» | «**No se mueve**: se queda donde está» |

### 5. `[cuerpo no legible]`

| Dónde | Antes | Después |
|---|---|---|
| `SKILL.md`, 338 | «HTML sin texto plano extraíble» | «Menos de 30 caracteres útiles, salvo tres o más palabras con letras sin HTML ni etiquetas. Si era HTML: `[cuerpo no legible — HTML sin texto plano]`» |

Comprobado con `cmd_sanitizar`: «Ok, gracias», el cuerpo vacío y un texto corto con algo en forma de etiqueta dan `[cuerpo no legible]`; «¿Puedes llamarme hoy?» da `[texto limpio]`; esa frase dentro de `<p>` da la variante de HTML.

### Regenerado

`i18n/es.yaml`: solo cambian los números de línea de `fuente`. `en.yaml` y `fr.yaml` no se tocan: no cambia ninguna frase visible.

## 3. Desglose: dos rutas, sin borrado a mano (decisión del 30-12, 14:53)

La regla está una sola vez, en `SKILL.md` 593-599. Aquí «antes» son las líneas de `50ce7e3`.

| Dónde | Antes | Después |
|---|---|---|
| `SKILL.md`, 593-599 | «Si `telemetria.guardar_desglose: true`, añade siempre `--desglose ~/.email-triage/desgloses/<session_id>.jsonl --desglose-append`, también en simulación: cada invocación añade una línea y `diagnostico-ejes` ve qué veredictos retocaste al repuntuar.» / «Si `telemetria.guardar_vector: true` y no `guardar_desglose`, añade igual `--desglose ~/.email-triage/tmp/desglose-<session_id>.jsonl --desglose-append` (solo en ejecución real): de ahí saca `vectores` el vector en el PASO 5.B.» | «**Ruta del desglose** (siempre con `--desglose-append`):» / «- `telemetria.guardar_desglose: true` o `scoring.bloques: true`, también en simulación: `--desglose ~/.email-triage/desgloses/<session_id>.jsonl`. Ahí ve `diagnostico-ejes` qué veredictos retocaste al repuntuar.» / «- Solo `telemetria.guardar_vector: true`, en ejecución real: `--desglose ~/.email-triage/tmp/desglose-<session_id>.jsonl`; lo barre `limpiar-tmp`.» / «- En otro caso, no hace falta `--desglose`.» |
| `SKILL.md` 1000 | «(y el desglose de `guardar_desglose`, que no alimenta el aprendizaje)» | «(y el desglose de `guardar_desglose` o `bloques`, que no alimenta el aprendizaje)» |
| `modo-simulacion.md` 17-18 | «(excepción: el desglose de `telemetria.guardar_desglose`, que solo lee `diagnostico-ejes` y no alimenta el aprendizaje, sí se escribe)» | «(excepción: el desglose de `telemetria.guardar_desglose` o `scoring.bloques`, que no alimenta el aprendizaje, sí se escribe)» |
| `paso-5b-telemetria.md`, antes 45-47, después 45-46 | «el de `desgloses/<session_id>.jsonl` o el de `tmp/desglose-<session_id>.jsonl` (ver PASO 4).» | «en la ruta que fija el PASO 4.» |
| `paso-5b-telemetria.md`, antes 53, después 52 | «--desglose ~/.email-triage/tmp/desglose-<session_id>.jsonl» | «--desglose <ruta-del-desglose-del-PASO-4>» |
| `paso-5b-telemetria.md`, antes 65, después 64 | «número; borra después el desglose de `tmp/`.» | «número. El desglose de `tmp/` lo barre `limpiar-tmp`.» |

Sin cambios, porque coinciden con la regla: `evaluacion-bloques.md` 21-22, `paso-5r-informe.md` 44 y `modo-veloz.md` 32 (`<ruta>`, sin fijarla).

Efecto que conviene saber: sin el borrado a mano, el desglose de `tmp/` sigue ahí al cerrar la sesión. `limpiar-tmp` solo borra lo de más de 12 horas y corre al cerrar una sesión, así que desaparece en el primer cierre posterior a esas 12 horas.

### Pruebas existentes que fijaban texto de este punto

`2f5571e` hizo fallar dos, que no se han editado; `081efcf` ajustó el texto para cumplirlas:

- `test_diagnostico_ejes.py` 230-236: el `SKILL.md` debe nombrar `diagnostico-ejes`.
- `test_reglas_pipeline.py` 47-52: la excepción de simulación debe nombrar `guardar_desglose`, en el `SKILL.md` y en `modo-simulacion.md`. Ahora nombra también `bloques`, que faltaba.

`2f5571e`, `08a22f4` y sus pruebas en rojo quedan en la historia porque no se reescribe; el último commit es el que cuenta.

### Tercera ruta, `tmp/desglose.json`: limitada

`paso-5b-telemetria.md` 14-25 describe un «desglose de una sola pasada» en `~/.email-triage/tmp/desglose.json`, sin `--desglose-append`. Podía confundir:

- El nombre no lleva `session_id`: dos sesiones a la vez se pisarían.
- Sin `--desglose-append`, cada lote sustituye al anterior. `vectores` lee ese formato, pero solo encontraría el último lote.
- El apartado sale antes que `guardar_vector` y no decía que solo sirve cuando la regla del PASO 4 no pide desglose.

Por decisión de la dirección se conserva, con esta frase nueva al principio (16-17): «Vale solo cuando el PASO 4 no pide desglose; si lo pide, la ruta es la del PASO 4.» Desde ahí, las líneas del fichero bajan tres respecto a la tabla de arriba.

## Para el informe final

- **Propuesta, pide código: ruta única con limpieza automática.** Escribir siempre en `desgloses/<session_id>.jsonl` y que un subcomando borre los antiguos cuando `guardar_desglose` sea `false`. Ventaja: `informe` solo lee `desgloses/` (`triage_helpers.py` 6890, 6901, 6923 y 6932), así que con la configuración por defecto hoy no salen cuatro avisos: plantilla retocada, posible plantilla, criterios sin evaluar y lectura recortada. Falta decidir el plazo de conservación.
- **Dato: con `bloques: true` el desglose se conserva sin límite.** Va a `desgloses/` aunque `guardar_desglose` sea `false`, y nada lo limpia: `limpiar-tmp` solo barre `tmp/` y ningún paso pide `compactar` para esa carpeta. `bloques` es `false` por defecto (`config.yaml` 292). El desglose no lleva texto de correos, según `config.yaml` 737.

## 6. `agrupar-hilos` y `calibrar`: incumplimiento, sin cambios

Ocho sesiones de las simuladas se saltaron uno o los dos (siete sin `agrupar-hilos`, cinco sin `calibrar`). El texto no admite otra lectura. Las instrucciones están en `SKILL.md` 366-367 con `paso-1c-hilos.md` 13-14, y en `SKILL.md` 377-378 con `paso-2-calibracion.md` 19-27.

## Comprobaciones de los puntos 1 y 4

- `umbral_min_cuerpo` solo aparece en `cmd_gate_cuerpo`, sus pruebas (`test_triage_helpers.py` 2964-2985) y el `SKILL.md`. Ningún script ni referencia depende de él ni de haber ejecutado el paso.
- Con el texto nuevo desaparece la regla «el cuerpo debe aportar >= 4 puntos para alcanzar `review`» si el score parcial es menor que 1. `scoring` nunca la aplicó. Los umbrales de los niveles no cambian.
- `carpetas.pendiente` («Leer Después» por defecto) es la carpeta que se revisa en el PASO 4, un origen. Ningún script la lee y `montar-mover` no tiene destino para `READING_LATER`.

## Lo que queda dicho de otra manera

Tras la revisión, tampoco se tocan y van a las notas del PR: la regla de cobertura de 4.B; `config.yaml` 396-397, que llama contextuales a los 17; el `motivo` de `gate-cuerpo`, que aún dice «debe aportar >= 4»; `SKILL.md` 771 (770 en `4828eb2`), sin la excepción del desglose en simulación; `modo-veloz.md` 32-33; y la rutina, que mueve por puntuación y no muestra fichas.

- `modo-veloz.md` 46-47: «Sin bloque extenso por correo», a propósito. No se ha tocado; la regla nueva lo nombra como única excepción.
- `SKILL.md` 931 («dejados en [pendiente]») y `salidas-por-modo.md` 22 («habrían quedado en [pendiente]») son frases visibles del catálogo. No son exactas si el correo estaba en la bandeja de entrada. Cambiarlas obliga a tocar `en` y `fr`.
- `README.md` 35: «Lo deja en tu carpeta de lectura pendiente». Fuera del encargo.
