Revisar antes de aceptar H: los cinco ejemplos se reproducen, pero «descartar» en 3 y 4 exagera la cobertura y «hacer» en 2 necesita acotar el aviso.

novanoticia/email-triage-plugin · perplexity/docs-campana · 3434648 sobre 59456ad (v3.28.22). Solo lectura; Git limpio.
Desde wt-docs: `export PATH=/home/user/workspace/campana/venv/bin:$PATH; D=docs/diseno-icd203-pendientes.md; S=plugins/email-triage/skills/email-triage; H=$S/scripts/triage_helpers.py`.

## Fallos comprobados y corrección mínima
- Alta, fila 3 (13, 149-156, 164, 169, 175). `sed -n '716,725p' "$S/config.yaml"; sed -n '26,40p' "$S/references/paso-5b-telemetria.md"` → guardar_score y guardar_explicacion: true; scores.jsonl por correo procesado (from, ts, tier); explicaciones.jsonl añade razones.
  El log de movimientos sí es parcial, pero no es todo el historial. Es doctrina en real, no garantía de escritura; simulación excluida (modo-simulacion.md:15). También el informe 5.R conserva unidades no movidas.
  Orden 5 → +3 al remitente, +1 al dominio y +1 a «aviso», no una transición entre sesiones ni su explicación. `sed -n '73,85p' "$S/references/ajustes-aprendidos.md"` → «Aprendido: +2» es una plantilla del desglose, no salida de ajustes.
  Sustituir por «Descartar otro registro: el ajuste explica puntos, no cambios de nivel de remitente o hilo. Aplazar la comparación; la telemetría existente puede bastar, pero dos mensajes del mismo remitente no son el mismo asunto». Probar primero dos sesiones ficticias, sin persistencia nueva.
  `sed -n '497,502p;830,841p' "$S/SKILL.md"` → «Solo en simulación» se permite reutilizar al comparar proveedores, declarándolo y cuantificándolo; purga tras 30 días con confirmación. Matizar «nunca» y «retención»; son reglas, no garantías del motor.
- Alta, fila 4 (14, 188-192, 207). `sed -n '780,796p' "$S/SKILL.md"; sed -n '30,47p' "$S/references/interfaz-revision.md"; sed -n '57p' ROADMAP.md` → 4.F es detalle, «Qué es» indica tema y petición; P2 pide implicaciones explícitas.
  Orden 2 → «Correo | Score | ▲ / ▼ | Acción»: no es la tabla de revisión ni contiene «Qué es». Las razones se inyectan a mano, no prueban qué explicaría el modelo.
  Cambiar a «Descartar código nuevo; puntuación cubierta, explicación sin validar». Comprobar con una simulación si se entiende la decisión y el plazo sin abrir el correo; si no, usar la frase propuesta.
- Media, fila 2 (97, 106, 116, 121, 135). Orden 2 → segundo JSON incluye sobrescrito.aviso («ya existía un informe…»). Decir «sin aviso de incoherencia». Orden 3 registra pending, no autoriza ni mueve.
  Tras el anexo, con su mismo T: `sed 's/"id": 1/"id": 1, "tier_maximo": "ARCHIVE"/' "$T/s.json" | h scoring --config "$S/config.yaml" --brief` → 14 ARCHIVE (reproducido con cmd_scoring). L107 reconoce la excepción; el aviso y el test universal la olvidan.
  Con el mismo correo y extra_points=-14, cmd_scoring da 0 READING_LATER con reading_later=0 y 0 ARCHIVE con 1. El prototipo sin config avisa para ARCHIVE 0: falso positivo si antes se puntuó con 1.
  Decir «posible discrepancia con el umbral disponible»; limitar la propiedad al mismo config y topes canónicos. Omitir la comparación si se desconoce el umbral en vez de fijar 0. Reservar decisión de fallback y campo al mantenedor.
  El aviso 5.R llega al cierre, no impide movimientos ni valida razones. Alternativa barata: primero un test de esa propiedad y revisar la coherencia en la misma evaluación, sin otro pase ni campo. Si se quiere aviso solo en Markdown, no es imprescindible cambiar el JSON.
- Menor, fila 1 (74). `sed -n '80,86p' "$S/references/contrato-p2.md"` → «El correo dice» solo admite lo afirmado; «la fija quien escribe» presupone identidad y facultad. Usar «el remitente anuncia una subida y atribuye el 40 % a un estudio sin enlace». Aplazar, como propone H.

## Verificado
- `sed -n '215,247p' "$D" | bash -e` con Python 3.13 y entorno temporal: 1 → 14 REVIEW, ejes 10/−1/−2/0/7 y tope indicado; 2 → ambas filas, ok true; 3 → ok true; 4 → alta/alta, causa indicada, topes [], 13 core, decisional 5+4+4=13 limitado a 10; 5 → ajustes citados.
- Repetidas búsquedas de config y SPF/DKIM: cuatro core y agente_estrategico no core; sin coincidencias SPF/DKIM. ROADMAP:53-59,127-131 confirma validación pendiente y criterios aparcados. P3 optativo: SKILL:610 y ensayo-p3.md:44. Sin campo de procedencia encontrado.
- `sed -n '1181p;1227,1235p;1484,1541p;6490,6538p' "$H"` → sanitizar limita a REVIEW o nada; topes/suelos como se describe; informe usa datos aportados, no coteja topes. Sin obligación encontrada de id=#N.
- `git apply --stat ../informes/H-prototipo.diff` → 23 inserciones. Reproduje el aviso literal y los tres casos de H con el diff cargado solo en memoria; 41 tests test_informe*.py OK en base y con módulo en memoria (subprocesos usan base). Dos tests de test_regla_veredictos OK.
- [ICD 203 de 02/01/2015, D.6.e](https://www.intelligence.gov/assets/documents/intelligence-community-directives/ICD_203.pdf): (1), (6), (7) y (5) respaldan los resúmenes. (7) exime de reiterar continuidad; no prohíbe hacerlo. No comparé la enmienda de 2022.
- `git show --stat -1; wc -l "$D"; tail -1 "$D"` → solo el documento, 250 líneas y nota exacta. Cuatro fichas completas en estructura. Costes estimados identificados. Marcar también el campo hipotético de 3 como reservado y concretar su nombre; no se cambian pesos ni SKILL.

## Límites y precauciones
- Faltan órdenes junto a 63-65, 106-110, 149-156 salvo ajustes y 188-192; solo hay referencias o afirmaciones. El prototipo y sus 41 pruebas no son reproducibles solo con el commit. El «antes» de 1 y 3 mezcla plantillas con salida del script: rotularlas «doctrina, no ejecutada».
- No se aprecia envío externo nuevo. En 3 exigir fecha y nivel validados, sin pasar asuntos ni texto histórico al modelo. En 2 no extrapolar el echo ficticio a datos de terceros: SKILL:975-978 exige fichero. No verificado con modelo, buzón, proveedor ni datos reales.
- Sin repetir suite global, i18n ni ensayo al azar. Frecuencia del error, ahorro y tokens no medidos. Saldo de ingeniería comunicado por dirección, sin medición propia; sin servicios de pago ni solicitud de saldo ordinario.
