# Conversación completa — Alex (persona) y asistente de correo

## 1. YO:
Hola. ¿Me ayudas con el correo? Tengo 20 mensajes sin mirar en la bandeja de entrada y muy poco tiempo. Fíltramelos y ponme cada uno en su sitio, por favor.

## 2. ASISTENTE:
📥 INBOX: 20 correos (19 evaluados individualmente + 1 descartado por remitentes_ignorar sin leer su cuerpo). Leer Después: 0 correos.
Calibración lista: 0 correos analizados en Conservar, 0 remitentes frecuentes, 0 keywords identificadas.
Aviso de configuración: tu config.yaml no declara versión (v?) frente a la plantilla v3.28 (no he editado el archivo).
19 unidades procesadas (19 mensajes individuales + 0 hilos), puntuadas en modo determinista antes de proponerte movimientos.

🔴 REPLY_NEEDED (6) → se quedan en INBOX (destino configurado igual al origen)
| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #1 | ¿Podemos vernos el jueves? · lucia@example.invalid · 18/12 | Pide reunión el jueves a las 18 para decidir convenio municipal antes del viernes. | 35 | ▲ Decisión con plazo y pregunta directa · ▼ Ninguna relevante |
| #2 | Baja de socio · socio17@example.invalid · 18/12 | Socio quiere darse de baja a final de año y pregunta cómo tramitarlo. | 32 | ▲ Pregunta directa y plazo de fin de año · ▼ Ninguna relevante |
| #3 | Presupuesto de imprenta · imprenta@example.invalid · 18/12 | Envía presupuesto de 180 € por 500 carteles; aceptar antes del lunes para entrega rápida. | 28 | ▲ Datos concretos y plazo real · ▼ Interés comercial del proveedor |
| #4 | Duda sobre el taller de cerámica · socio42@example.invalid · 18/12 | Socio inscrito al taller del sábado pregunta si debe llevar material propio. | 27 | ▲ Proyecto activo y plazo inmediato · ▼ Baja sorpresa |
| #5 | Necesito el certificado de voluntariado · estudiante@example.invalid · 18/12 | Exvoluntario pide certificado de horas de verano para la universidad antes del día 10. | 25 | ▲ Pregunta directa con fecha límite · ▼ Faltan nombre completo y DNI |
| #6 | Propuesta de colaboración · galeria@example.invalid · 18/12 | Galería del barrio propone exposición conjunta en primavera y pregunta si hablarlo. | 20 | ▲ Abre opción cultural y pregunta directa · ▼ Faltan detalles y posible interés comercial |

Fichas completas de 🔴 REPLY_NEEDED:

📧 ¿Podemos vernos el jueves?
   De: lucia@example.invalid | Fecha: 18/12
📝 Resumen: Lucía pide decidir antes del viernes si se renueva el convenio con el ayuntamiento y propone reunirse el jueves a las 18:00.
📊 Puntuación: 35 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7; reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con fecha límite verificable | Impacto causal alto en un convenio clave | Anclado a hechos y horarios concretos
   ▼ Sin factores negativos destacables
💬 Requiere respuesta directa para confirmar reunión y cerrar la renovación del convenio a tiempo.
🔵 Recomendación: DEJAR en INBOX

📧 Baja de socio
   De: socio17@example.invalid | Fecha: 18/12
📝 Resumen: Un socio comunica que desea darse de baja de la asociación a final de año por motivos personales y pregunta qué trámites seguir.
📊 Puntuación: 32 (desglose: decisional +10, epistémica +9, manipulación 0, cognitivo 0, acción +5; reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con plazo a fin de año | Directamente ligado a la gestión de socios | Mensaje concreto y original
   ▼ Sin factores negativos destacables
💬 Espera instrucciones concretas para tramitar su baja antes de que acabe el año.
🔵 Recomendación: DEJAR en INBOX

📧 Presupuesto de imprenta
   De: imprenta@example.invalid | Fecha: 18/12
📝 Resumen: La imprenta presupuesta 500 carteles en 180 € y señala que, si se acepta antes del lunes, los entrega en una semana.
📊 Puntuación: 28 (desglose: decisional +10, epistémica +10, manipulación -1, cognitivo 0, acción +5; reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Fecha límite en 72 h con consecuencia verificable | Cifras y plazos exactos | Decisión operativa concreta
   ▼ Posible sesgo comercial de proveedor | Poco valor a largo plazo fuera del pedido
💬 Conviene responder antes del lunes para aceptar o descartar el encargo de carteles.
🔵 Recomendación: DEJAR en INBOX

📧 Duda sobre el taller de cerámica
   De: socio42@example.invalid | Fecha: 18/12
📝 Resumen: Un socio apuntado al taller de cerámica del sábado consulta si necesita llevar material propio.
📊 Puntuación: 27 (desglose: decisional +8, epistémica +6, manipulación 0, cognitivo 0, acción +5; reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Proyecto activo (Taller de cerámica) | Pregunta directa antes del sábado | Información concisa y accionable
   ▼ Baja sorpresa | Relevancia solo a corto plazo
💬 Necesita una respuesta rápida antes del sábado para acudir preparado al taller.
🔵 Recomendación: DEJAR en INBOX

📧 Necesito el certificado de voluntariado
   De: estudiante@example.invalid | Fecha: 18/12
📝 Resumen: Un estudiante solicita para su universidad el certificado de las horas de voluntariado del verano pasado y pide recibirlo antes del día 10.
📊 Puntuación: 25 (desglose: decisional +8, epistémica +4, manipulación 0, cognitivo 0, acción +5; reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con plazo explícito | Afecta directamente a la gestión de voluntariado | Urgencia real para trámite universitario
   ▼ Faltan datos identificativos necesarios para emitir el certificado | Baja sorpresa
💬 Requiere responder para pedirle sus datos y emitir el certificado dentro de plazo.
🔵 Recomendación: DEJAR en INBOX

📧 Propuesta de colaboración
   De: galeria@example.invalid | Fecha: 18/12
📝 Resumen: Una galería del barrio propone organizar una exposición conjunta en primavera y pregunta si podéis hablarlo.
📊 Puntuación: 20 (desglose: decisional +10, epistémica +5, manipulación -1, cognitivo 0, acción +2; reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Abre una opción valiosa futura | Pregunta directa alineada con la asociación | Alta sorpresa informativa
   ▼ Faltan datos concretos (nombre de galería, fechas) | Posible interés comercial | No altera esta semana
💬 Interesa contestar para valorar la propuesta y pedir detalles antes de comprometer agenda.
🔵 Recomendación: DEJAR en INBOX

🟡 REVIEW (7) → Urgentes Claude
(Todos obtuvieron puntuación alta pero quedan en REVIEW por no contener pregunta directa ni plazo ≤72 h.)
| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #7 | Convocatoria de subvenciones 2027 · cultura@example.invalid · 18/12 | Abre subvenciones culturales hasta 12.000 €, solicitudes hasta el 30 de noviembre. | 29 | ▲ Alta relevancia y plazo explícito · ▼ Faltan enlace o bases |
| #8 | Error en la web · voluntario@example.invalid · 18/12 | Avisa de que el formulario falla y varios socios no pueden inscribirse al taller. | 27 | ▲ Incidencia operativa real y urgente · ▼ Falta detalle técnico del error |
| #9 | Cambio de horario del local · propietario@example.invalid · 18/12 | El local cerrará a las 21:00 desde diciembre por obras en el edificio. | 27 | ▲ Cambia operativa y horarios · ▼ No indica duración de las obras |
| #10 | Queja sobre el ruido · vecina@example.invalid · 18/12 | Vecina pide tener en cuenta que los ensayos del martes acaban tarde y se oyen. | 22 | ▲ Objeción sustantiva de convivencia · ▼ Sin fecha límite ni pregunta explícita |
| #11 | Tu contraseña se ha cambiado · no-responder@example.invalid · 18/12 | Alerta de cambio de contraseña en tu cuenta; pide avisar a soporte si no fuiste tú. | 20 | ▲ Posible incidente de seguridad · ▼ Plantilla sin indicar cuenta ni hora |
| #12 | Factura 2026-118 · facturacion@example.invalid · 18/12 | Adjunta factura de alquiler de sala de octubre con vencimiento el día 15. | 15 | ▲ Pago operativo con vencimiento · ▼ No muestra importe en el texto |
| #13 | Recordatorio: asamblea anual · secretaria@example.invalid · 18/12 | Recuerda asamblea del 20 de noviembre para votar presupuesto o delegar voto. | 15 | ▲ Relevancia institucional y fecha · ▼ Faltan hora, lugar y orden del día |

🔵 READING_LATER (0) → se quedan en INBOX
Ningún correo quedó en el rango 0–3 en esta pasada. Si prefieres dejar alguno para lectura posterior (por ejemplo #14 o #15), puedes indicarlo abajo.

⚪ ARCHIVE (6) → Archive
| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #14 | Artículo que te puede interesar · amigo@example.invalid · 18/12 | Amigo comenta un ensayo sobre gestión de voluntariado sin incluir enlace ni pedir acción. | -4 | ▲ Tema afín y posible opción futura · ▼ Sin acción ni enlace al artículo |
| #15 | Notificación de envío · logistica@example.invalid · 18/12 | Avisa de que el pedido de pinturas salió del almacén y llega en tres días. | -6 | ▲ Actualiza previsión de entrega · ▼ Plantilla sin seguimiento ni acción |
| #16 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Informe automático semanal con 120 visitas web, un 5 % más que la anterior. | -16 | ▲ Datos verificables · ▼ Envío masivo sin acción ni novedad |
| #17 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Invita a webinar de captación de socios con reclamo de plazas limitadas sin fecha. | -22 | ▲ Ninguna relevante · ▼ Marketing masivo y urgencia fabricada |
| #18 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín mensual sobre jardinería urbana y receta de otoño, ajeno a la asociación. | -23 | ▲ Ninguna relevante · ▼ Boletín masivo sin acción ni relación |
| #19 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Pide valorar un servicio no especificado en dos minutos. | -25 | ▲ Ninguna relevante · ▼ Envío masivo sin valor decisional |

Descartado antes del scoring (remitentes_ignorar, cuerpo no leído): ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12. No se mueve en el triaje salvo que pidas regla manual.

Confirmaciones por tier:
1. ¿Muevo 7 correos de REVIEW (#7 a #13) a Urgentes Claude?
2. ¿Muevo 6 correos de ARCHIVE (#14 a #19) a Archive?

Responde sí (o «mueve todo»), «solo REVIEW», «solo ARCHIVE», no, o una corrección (#N se queda, #N → otro tier, detalle #N).

## 3. YO:
Sí a todo.

## 4. ASISTENTE:
Hecho: los 13 movimientos autorizados se han ejecutado y verificado.

───────────────────────────────────
RESUMEN DE TRIAJE
───────────────────────────────────
📥 Bandeja de entrada (INBOX): 20 correos revisados (19 evaluados + 1 descartado por remitentes_ignorar)
   → 6 requieren respuesta directa (permanecen en INBOX)

📂 Leer Después: 0 correos revisados

   Distribución por tier (19 correos evaluados en INBOX):
   🔴 REPLY_NEEDED:  6 correos → dejados en INBOX (destino configurado igual al origen)
   🟡 REVIEW:        7 correos → movidos a Urgentes Claude (7/7 confirmados)
   🔵 READING_LATER: 0 correos → dejados en INBOX
   ⚪ ARCHIVE:       6 correos → movidos a Archive (6/6 confirmados)
   Descartado por remitentes_ignorar: 1 correo (promo@example.invalid) → no leído ni movido

📊 Scoring:
   Puntuación media: 11.9 | Máxima: 35 | Mínima: -25
   Ejes dominantes: calidad_epistemica, valor_decisional

📈 Criterios más activados:
   ▲ hug_the_query: 15 veces
   ▲ entangled_truths: 15 veces
   ▼ absence_of_expected_evidence: 12 veces
   ▼ cambio_predicciones: 10 veces

🔄 Correcciones del usuario: 0

Telemetría y cierre:
   Verificación de sesión: valido (13/13 movimientos confirmados, 0 fallidos, 0 no verificados)
   Vectores escritos: 19 | Omitidos: 0 (también registrados 19 en scores.jsonl y 19 en explicaciones.jsonl)
   Retención del log (>30 días): 0 entradas para purgar
   Limpieza de temporales (>12 h): 2 archivos eliminados

📄 Informe: ~/.email-triage/informes/20261230-152824.md
↩️ Para deshacer: «deshaz el triaje»
───────────────────────────────────

¿Necesitas algo más con el correo?

## 5. YO:
Gracias, nada más.

fin: regla 5
