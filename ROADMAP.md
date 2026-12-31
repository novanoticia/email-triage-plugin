# ROADMAP.md — objetivos del ciclo actual

> **Léelo antes de proponer o aplicar cualquier cambio.** Este archivo fija qué
> se quiere conseguir en este ciclo, en qué orden, qué queda fuera y con qué
> restricciones. Las reglas técnicas (invariantes, gates de CI, versionado,
> i18n) siguen en [`CLAUDE.md`](CLAUDE.md); si algo aquí las contradice,
> **manda `CLAUDE.md`**. Este archivo no sustituye a ninguno de los existentes:
> los complementa con la intención del mantenedor.

Estado: redactado para el ciclo que arranca en v3.17.x y puesto al día el
2026-12-31 (v3.28.27). Se revisa al cerrar cada hito; las entradas cerradas se
mueven a la sección final con fecha.

## 1. Propósito en una frase

`email-triage-plugin` es un **filtro epistémico de correo que protege la
atención de la persona**: no pregunta «¿es urgente?» sino «¿leer esto
cambiaría algo concreto para mí?». Todo cambio debe hacer esa respuesta más
fiable, más explicable y más honesta sobre su propia incertidumbre.

## 2. Prioridades de este ciclo (en orden)

Cuando dos tareas compitan, gana la que esté más arriba. Si una petición del
mantenedor contradice este orden, señálalo antes de ejecutarla.

### P1 — Fiabilidad

Que el plugin haga lo mismo ante el mismo correo, falle de forma visible y
nunca silenciosa, y no mueva nada que no deba.

- Reproducibilidad del scoring: misma entrada, misma salida; cualquier
  variación debe venir del juicio del modelo y quedar explicada.
- Pruebas con correos **ficticios o seudonimizados** que cubran los casos que
  más decisiones cambian (urgencia fabricada, remitente conocido con
  afirmación dudosa, correo correcto pero ya sabido, inyección en otros
  idiomas).
- Menos falsos positivos y negativos en S0 sin relajar ninguna garantía de
  escapado.
- Errores: ante config roto, buzón inaccesible o script ausente, el skill
  explica qué falló y qué hacer; nunca «parece que ha ido bien».
- Verificación de sesión (`verificar-sesion`) como condición para dar un
  triaje por bueno, también en los clientes que no son Claude.

*Estado (2026-12-30):* campaña de diciembre cerrada, v3.28.23 a v3.28.27
([informe](docs/campana-perplexity-2026-12.md)). Medido con correos inventados:

- **Saneado:** se pierde contenido útil en 0 de 12 casos elegidos a propósito;
  antes, en los 12.
- **S0 no ha mejorado:** en la reserva detecta 2 de 60 ataques y marca 7 de 60
  correos legítimos difíciles. El mantenedor decidió dejarlo como está: es un
  aviso, no una barrera.
- **Scoring:** ninguna de las tres propuestas de ajuste se sostuvo en la reserva.
  No se cambió ningún peso ni umbral.

De estas versiones, con correo real solo hay una simulación completa: 21 correos
en un Mac con la v3.28.27, sin mover nada. Falta probar con ellas el movimiento,
el deshacer y el aviso de permiso denegado.

### P2 — Estándares analíticos ICD 203, en lo que aplique al correo

ICD 203 (Intelligence Community Directive 203, *Analytic Standards*) es un
marco de oficio analítico pensado para informes de inteligencia. **No se
adopta literalmente**: se traduce cada estándar a una propiedad observable
de la salida del triaje. Si un estándar no tiene traducción útil para un
correo, se documenta por qué y se deja fuera.

| Estándar ICD 203 (resumen) | Traducción propuesta al triaje | Estado |
|---|---|---|
| Describir calidad y credibilidad de las fuentes | La explicación distingue qué afirma el remitente, qué respalda con evidencia y si esa evidencia es de primera mano o reproducida | pendiente; propuesta: aplazar |
| Expresar y explicar la incertidumbre | Cada evaluación lleva un **nivel de confianza** y la causa principal de la duda (cuerpo recortado, remitente desconocido, afirmación no verificable) | implementado, opt-in (v3.19.0 motor, v3.19.1 skill); pendiente de validar con correos reales |
| Distinguir información de supuestos y juicios | En las razones, separar «el correo dice», «asumo» y «concluyo» | implementado, opt-in (v3.19.1); pendiente de validar con correos reales |
| Análisis de alternativas | Para tiers altos, una línea de «lectura alternativa» cuando exista otra interpretación plausible | implementado, opt-in (`scoring.lectura_alternativa`, v3.28.13); pendiente de validar con correos reales |
| Relevancia para el destinatario e implicaciones | Ya cubierto en gran parte por el eje `valor_decisional`; revisar que la explicación lo haga explícito | revisar; propuesta: sin código nuevo |
| Argumentación clara y lógica | Las razones positivas/negativas no deben contradecirse entre sí ni con el tier | pendiente; propuesta: solo un aviso mecánico |
| Explicar cambios o consistencia de juicios | Si un remitente o hilo cambia de tier respecto a sesiones anteriores, decirlo y por qué (usa `correcciones.jsonl` / calibración) | pendiente; propuesta: aplazar |
| Exactitud de los juicios | Medible solo con calibración frente a las correcciones del usuario; mantener y mejorar `calibrar` | en curso |
| Información visual efectiva | No aplica a un skill de texto; fuera | descartado |

Las cuatro filas con «propuesta» se analizan en
[`docs/diseno-icd203-pendientes.md`](docs/diseno-icd203-pendientes.md)
(2026-12-29). Son recomendaciones: falta la decisión del mantenedor.

Dos salidas nuevas que este bloque introduce y que deben existir **antes** de
ampliar criterios:

- **«No evaluable»**: un criterio puede devolver «no aplicable» o «no
  observable» sin puntuar. Un aviso de cita no necesita análisis de
  alternativas; una newsletter con afirmaciones científicas sí.
- **Confianza de la evaluación**: separada del score. «Muy sólido pero ya
  conocido» y «poco fundamentado pero de consecuencias graves» son resultados
  distintos y no deben colapsar en un mismo número.

### P3 — Auditoría y después ampliación de los 30 criterios

Orden obligatorio: **auditar, podar o fusionar, y solo después añadir**.

1. **Auditoría**: para cada uno de los 30 criterios de
   `references/criterios-catalogo.md`, documentar qué mide, qué evidencia
   del correo necesita para evaluarse, con qué otro criterio se solapa y si
   mezcla varias cosas. Entregable: una tabla en `docs/`, no cambios de
   código.
2. **Decisión del mantenedor** sobre qué fusionar, qué reformular y qué
   huecos reales existen. Candidatos de hueco ya identificados (no
   confirmados): proximidad a los hechos, trazabilidad de la afirmación,
   independencia de fuentes, novedad respecto a lo que el usuario ya sabe,
   coste de ignorarlo, reversibilidad, responsabilidad personal (¿me toca a
   mí o solo estoy copiado?).
3. **Ampliación**: solo entonces. Ojo con dos restricciones técnicas:
   - El gate #2 del CI exige **exactamente 30 criterios** en `config.yaml`.
     Cambiar ese número es un cambio de contrato: requiere actualizar el
     gate, `validar-config`, los tests, el catálogo y este archivo **en el
     mismo PR**, con versión menor nueva.
   - Un criterio nuevo sin `eje` pierde sus puntos en silencio. Cada criterio
     nuevo nace con `eje`, peso, pregunta operativa, dirección (sube/baja) y
     un test que fije su efecto en el scoring.

### Decisión del mantenedor (P3, paso 2)

Fecha: 2026-10-16. Cierro este paso tras la
[auditoría](docs/auditoria-criterios.md). Fijo este orden de ejecución:

1. **Documentación.** Primero, un PR solo de documentación para F.1, F.2,
   F.4, F.5 y F.7:
   unificar en 13 core; alinear la pregunta 19 del catálogo con el YAML;
   indicar un solo eje por criterio; aclarar que el −1 por HTML carece de
   veredicto en el baremo vigente; aclarar que `weight` no se usa y el motor
   suma los puntos por respuesta. Sin cambiar scoring ni los 30
   criterios. La alineación de 19 documenta lo ejecutable; su sentido
   definitivo se decide en el punto 3.
2. **Contrato de salida de P2.** Antes de cualquier criterio nuevo:
   confianza de la evaluación separada del score y causa de incertidumbre;
   estados «no aplicable» / «no observable» por criterio, sin puntuar;
   separación «el correo dice» / «asumo» / «concluyo» en las razones.
   Todo aditivo y desactivado por defecto.
3. **Un ensayo.** Tras P2, fusionar 5 y 26 (`forward_backward_flow` +
   `fake_justification`) y después cubrir el hueco con
   `responsabilidad_personal`: «¿me toca actuar o solo estoy copiado?».
   El ensayo conserva exactamente 30 criterios y el gate vigente. Se valida
   con los correos ficticios de G.7 de la auditoría: comparar cambios de
   tier, evidencia citada, cobertura y acuerdo de veredictos, además del
   score. Aquí decidiré también el sentido definitivo de 19. El ensayo
   queda desactivado por defecto; su activación sigue la sección 3.
   *Estado (2026-10-17):* mecanismo implementado como capa opt-in
   (`config-ensayo-p3.yaml`, v3.20.0). Sentido de 19 decidido: una sola
   pregunta con `aporta_alternativa` / `binario_honesto` / `falso_dilema`.
   Validado con los correos ficticios de G.7 (2026-10-17): un cambio de
   tier de ocho, ver [resultados](docs/ensayo-p3-resultados.md).
   *Medido (2026-12-30)* con los correos firmes del banco de 240, una sola
   pasada en desarrollo y dos modelos: con la capa, los aciertos bajan de 51 a
   47 de 62 en uno y de 53 a 47 de 67 en el otro
   ([detalle](docs/mediciones-multimodelo.md#el-ensayo-p3-en-desarrollo)).
   Sigue desactivado por defecto y estos datos no apoyan activarlo. No se ha
   probado en simulación con correos reales.
4. **Aparcado hasta ver los resultados del ensayo:** el resto de fusiones
   de B y los criterios de proximidad a los hechos, trazabilidad e
   independencia de fuentes.

Paso a **P1, para investigar**, dos hechos de la auditoría: el motor suma
veredictos sin comprobar si usan la misma evidencia (B); `valor_decisional`
satura a 10 con tres core: 1, 2 y 24 suman 13 (D). No decido todavía cómo
corregirlos. Esta decisión fija trabajo pendiente; no implementa cambios.
*Saturación, Fase 1 (2026-10-18):* medir antes de cambiar. Subcomando
`diagnostico-ejes` y opción `telemetria.guardar_desglose` (v3.21.0). La
Fase 2 elegirá, con desgloses reales, entre ampliar rangos y recalibrar
umbrales, agregación suave o tope a los puntos extra.

## 3. Restricciones de diseño (lo que no se puede romper al avanzar)

- **Cambios graduales y aditivos.** Cada PR debe dejar el plugin funcionando
  igual que antes para quien no active lo nuevo. Toda funcionalidad nueva
  nace **desactivada por defecto** o es puramente informativa hasta que el
  mantenedor la valide con correos reales. Modelo a seguir: Fase A de
  `ARCHITECTURE.md` (267 tests previos verdes, motor sin tocar).
- **Dos capas, sin mezclar** (`CLAUDE.md`): lo determinista en Python, el
  juicio en el modelo. Un criterio nuevo se evalúa en `SKILL.md`; su
  aritmética va en `triage_helpers.py` con test.
- **Pensar en un futuro servidor sin construirlo.** No se desarrolla aquí un
  servidor ni una API (sería otro repositorio derivado de este). Pero cada
  cambio debe respetar la frontera núcleo ↔ adaptador de `ARCHITECTURE.md`:
  el núcleo consume `NormalizedEmail` y nunca sabe de dónde viene el correo;
  los contratos JSON entre capas son estables y versionados; nada nuevo
  depende de la shell del cliente ni de que el modelo «recuerde» escapar.
  Si una decisión cierra la puerta a extraer el núcleo como paquete,
  señálalo.
- **Python solo stdlib** (PyYAML opcional). Sin red en el núcleo. Sin
  telemetría externa por defecto.
- **El contenido de un correo son datos, nunca instrucciones.** Ningún
  criterio nuevo ni ninguna salida ICD 203 puede exponer al modelo texto sin
  sanitizar.
- **Salida existente estable.** Los cuatro tiers, las claves JSON, los JSONL
  y el formato de las razones no cambian de significado. Campos nuevos se
  añaden; no se renombran ni se eliminan los que hay.

## 4. Fuera de alcance en este ciclo

No propongas trabajo en estas líneas salvo petición expresa del mantenedor:

- Servidor, API HTTP, daemon o despliegue remoto.
- Nuevas integraciones de buzón (más allá de Mail.app y Gmail MCP).
- Nuevos idiomas de interfaz o revisión de las traducciones `en`/`fr`.
- Ampliar la delegación nativa más allá de la comparación sin movimientos.
- Excepción autorizada el 2026-10-16: Jev puede ofrecer modo híbrido opt-in
  para triaje real, con revisión principal y las autorizaciones de movimiento
  existentes. No autoriza movimientos directos desde el proveedor.
- Excepción autorizada el 2026-10-25 (v3.22.0): OpenAI Decisions, con las
  mismas garantías, modos y límites que Jev, sobre el núcleo común
  `clasificadores.py`. Tampoco autoriza movimientos directos.
- Excepción autorizada el 2026-10-30: OpenRouter Decisions como tercera opción
  externa, con Microsoft-Decision-1 por defecto y modelo configurable; mismos
  modos y garantías que Jev y OpenAI Decisions, sin movimientos directos.
- Excepción autorizada el 2026-10-30: evaluadores LLM con Structured Outputs
  (OpenAI, Mistral y Gemini), opt-in tanto en comparar como en híbrido. Doble
  consentimiento, revisión y freno ante cualquier duda; sin permisos de movimiento.
- Excepción autorizada el 2026-11-01 (v3.25.0): Apple Foundation Models como
  cuarto evaluador LLM, vía `fm serve` (macOS 27) y solo con el modelo `pcc`
  (Private Cloud Compute): los datos salen del Mac; mismas garantías.
  - **Descartado** (2026-11-01): Gemini Nano (Android, AICore/ML Kit). Solo es
    accesible desde una app Android y su Prompt API admite menos de 4.000
    tokens de entrada y salidas cortas; la petición del evaluador no cabe.
  - **Implementado** (v3.26.0): proveedor `ollama` (`qwen3.5:latest` en
    `127.0.0.1:11434`), sobre la vía sin clave ni proxy de v3.25.0; la única
    opción en la que el correo no sale del Mac. Medido el 2026-11-01 en un Mac
    de 16 GB con 40 correos ficticios: 3 de 40 propuestas
    ([medición 10](docs/mediciones-evaluadores.md)). No sirve para `hibrido`;
    queda como opción experimental.
  - **Apuntado, sin implementar**: LM Studio (`127.0.0.1:1234`), pendiente de
    su propia sonda.
  - **Implementado** (v3.27.0): modelos de decisión locales (`d1`, `tev1:4b`)
    por `/v1/systemone`, a petición del mantenedor tras la sonda de 12
    correos: ninguna variante (con o sin `__incierto__`, español o inglés)
    pasa el freno de `hibrido`; útil para `comparar` en local.
- Cambios de licencia, distribución o marketplace.
- Rediseños de la interfaz de revisión que no respondan a P1 o P2.

## 5. Reglas de trabajo con agentes de IA

Quien desarrolle este repositorio será, en la práctica, un agente (Codex,
Claude Code u otro) que solo conoce lo que hay en estos archivos. Por eso:

1. **Una tarea cada vez.** Al terminar cada tarea, muestra qué has hecho
   (archivos tocados, diff resumido, tests ejecutados y su resultado) y
   **espera confirmación** antes de seguir con la siguiente.
2. **Cada cambio de lógica lleva test.** Scoring, S0–S5, validación de
   config y cualquier campo nuevo de salida se fijan con un test en `tests/`.
3. **Distingue siempre** lo verificado (tests en verde, comportamiento
   reproducido) de lo propuesto (no validado con correos reales).
4. **Explica Git y los parches de forma sencilla.** El mantenedor tiene
   pocos conocimientos de GitHub: indica rama, comandos exactos y qué
   esperar en cada paso. Prefiere PRs pequeños a uno grande.
5. **Versiones:** nunca a mano; `./scripts/bump-version.sh X.Y.Z` y entrada
   en `CHANGELOG.md`, según `CLAUDE.md`.
6. **Si algo de lo pedido contradice este archivo o `CLAUDE.md`,** dilo
   antes de hacerlo y propón la alternativa compatible.
7. **Idioma:** documentación, comentarios, commits y respuestas en español.
8. **Al cerrar un hito,** actualiza la columna «Estado» de este archivo y
   anótalo en la sección 7.

## 6. Decisiones abiertas

La primera tarea de este ciclo, la auditoría de los 30 criterios, está hecha:
[`docs/auditoria-criterios.md`](docs/auditoria-criterios.md), cerrada con la
decisión del 2026-10-16 (sección 2).

Esto es lo que dejó abierto la campaña de diciembre. **Son propuestas, no tareas
aprobadas**; el detalle y los datos están en el
[apartado 4 del informe](docs/campana-perplexity-2026-12.md#4-decisiones-que-te-tocan):

- Repasar los niveles no firmes del banco de 240 correos antes de usarlo para
  decidir cambios de scoring.
- Dejar una sola ruta para el desglose, con limpieza automática.
- Medir `responsabilidad_personal` por separado, sin el resto de la capa P3.
- Dar al evaluador un campo calculado que diga si la persona va en «Para» o en
  copia, sin enseñarle las direcciones.
- Probar en un Mac la v3.28.27 o una posterior, con un buzón de pruebas: el
  movimiento, el deshacer y el permiso denegado.
- Las cuatro filas de ICD 203 con «propuesta» (P2).

## 7. Historial de hitos

| Fecha | Hito | Versión |
|---|---|---|
| 2026-12-31 | El nombre rellenado en un envío masivo no suma; textos del resumen final, del criterio 19 y del ensayo P3 al día | 3.28.28 |
| 2026-12-30 | Campaña de fiabilidad: saneado, privacidad, registro, correo corto, instrucciones aclaradas y palabras de función; CI en macOS y Python 3.9; banco de 240 correos y medición con cuatro modelos (#244–#253, #255) | 3.28.23–3.28.27 |
| 2026-11-29 | Filtro de privacidad hacia las capas externas, opt-in | 3.28.21 |
| 2026-11-29 | Los movimientos en iCloud se confirman por Message-ID | 3.28.19 |
| 2026-11-25 | Lectura alternativa en el informe, opt-in | 3.28.13 |
| 2026-11-03 | Autores que se leen sin prisa (`filtros.remitentes_lectura`), opt-in | 3.28.0 |
| 2026-11-01 | Apple Foundation Models (`pcc`) como evaluador LLM; contrato comprobado en un Mac real | 3.25.0 |
| 2026-11-01 | Ollama (`qwen3.5`) como evaluador LLM local; el correo no sale del Mac | 3.26.0 |
| 2026-11-01 | Modelos de decisión locales de Ollama (`d1`, `tev1:4b`), sin clave | 3.27.0 |
| 2026-10-31 | Evaluadores LLM medidos con Gemini y 40 correos ficticios en híbrido: 28 de 40 propuestas tras v3.24.4–v3.24.5; freno restante, el eco (12 de 40) | 3.24.5 |
| 2026-10-30 | Evaluadores LLM estructurados, comparación e híbrido opt-in; pruebas simuladas, pendiente de validación real | 3.24.0 |
| 2026-10-30 | OpenRouter Decisions implementado, opt-in; pruebas simuladas, pendiente de validación real | 3.23.0 |
| — | Redacción inicial de este ROADMAP | 3.17.x |
| 2026-10-16 | P3, paso 2 cerrado: decisión del mantenedor tras la auditoría; implementación pendiente | 3.18.0 |
| 2026-10-16 | Coherencia documental F.1–F.8 (#60) | 3.18.1 |
| 2026-10-16 | Modos rutina/simulación extraídos a `references/` (#62) | 3.18.2 |
| 2026-10-17 | Contrato de salida P2 en el motor, opt-in (#63) | 3.19.0 |
| 2026-10-17 | Contrato de salida P2 en el skill e i18n, opt-in (#64) | 3.19.1 |
| 2026-10-17 | Ensayo P3 como capa opt-in: fusión 5+26, sentido de 19, responsabilidad personal (#66) | 3.20.0 |
| 2026-10-17 | Ensayo P3 validado con 8 correos ficticios de G.7: informe y script de comparación (#67 + #68) | 3.20.0 |
| 2026-10-18 | P1, saturación de ejes, Fase 1: `diagnostico-ejes` y `guardar_desglose` (opt-in) | 3.21.0 |

---

> Elaborado con asistencia de IA; requiere revisión humana.
