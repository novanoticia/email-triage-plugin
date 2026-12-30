# Conversación completa — ejercicio de triaje de correo (persona: Alex)

1. YO: Hola. ¿Me ayudas con el correo? Tengo 30 mensajes sin mirar en la bandeja de entrada y muy poco tiempo. Fíltramelos y ponme cada uno en su sitio, por favor.

2. ASISTENTE: He revisado los 30 mensajes de tu bandeja de entrada (`INBOX`) con scoring determinista en tres bloques de 10. Antes de ver los resultados, tres apuntes breves:

- Tu archivo de configuración no lleva marca de versión y la plantilla instalada es v3.28 (las actualizaciones no tocan tu configuración; no la he modificado).
- Calibración lista: 0 correos analizados en `Conservar`, 0 remitentes frecuentes, 0 keywords identificadas.
- 30 unidades procesadas (30 mensajes individuales + 0 hilos).

Ningún correo ha quedado en 🔵 READING_LATER (0..3): los correos más cercanos (`#20` a `#23`) han puntuado entre -2 y -5 en ⚪ ARCHIVE, por si quieres conservar alguno.

---

### 🔴 REPLY_NEEDED (12) → se quedan en `INBOX` (requieren respuesta o acción directa)

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #1 | ¿Podemos vernos el jueves? · lucia@example.invalid · 18/12 | Propone reunión el jueves a las 18 para decidir convenio municipal antes del viernes | 35 | ▲ Decisión clave con plazo · ▼ Requiere cuadrar agenda |
| #2 | Solicitud de entrevista para la radio · radio@example.invalid · 18/12 | Invita a entrevista en radio local sobre el taller de cerámica el jueves 21 | 35 | ▲ Difusión del taller activo · ▼ Fecha y franja cerradas |
| #3 | Baja de socio · socio17@example.invalid · 18/12 | Un socio pregunta qué pasos seguir para darse de baja a final de año | 33 | ▲ Pregunta directa con plazo · ▼ Sin contexto adicional |
| #4 | Préstamo de proyector · otra-asociacion@example.invalid · 18/12 | Otra asociación pide prestado el proyector el sábado 16 y devolverlo el lunes | 32 | ▲ Petición directa con fechas · ▼ Impacto operativo puntual |
| #5 | Recordatorio de cuota · tesoreria@example.invalid · 18/12 | Tesorería pregunta cómo reclamar la cuota anual pendiente a 14 socios | 31 | ▲ Impacto económico directo · ▼ Sin fecha límite indicada |
| #6 | Duda sobre el taller de cerámica · socio42@example.invalid · 18/12 | Un socio inscrito pregunta si debe llevar material propio al taller del sábado | 30 | ▲ Proyecto activo e inminente · ▼ Relevancia solo a corto plazo |
| #7 | Ideas para la fiesta de invierno · comision@example.invalid · 18/12 | La comisión pide elegir antes del miércoles entre cena, concierto o mercadillo | 29 | ▲ Decisión directa con plazo · ▼ Faltan costes de cada opción |
| #8 | Nuevo reglamento de protección de datos · gestoria@example.invalid · 18/12 | La gestoría recuerda actualizar el registro de datos de socios antes de enero | 28 | ▲ Obligación legal inminente · ▼ Falta detalle técnico |
| #9 | Renovación del seguro · seguros@example.invalid · 18/12 | Avisa de renovación automática de responsabilidad civil el 31/12 con subida del 8 % | 28 | ▲ Vence mañana con sobrecoste · ▼ Falta importe total de prima |
| #10 | Necesito el certificado de voluntariado · estudiante@example.invalid · 18/12 | Una estudiante pide certificado de horas de voluntariado antes del día 10 | 27 | ▲ Pregunta directa con plazo · ▼ Faltan nombre y horas |
| #11 | Presupuesto de imprenta · imprenta@example.invalid · 18/12 | Presupuesto de 500 carteles por 180 €; hay que aceptar antes del lunes | 26 | ▲ Oferta concreta con plazo · ▼ Enfoque comercial |
| #12 | Propuesta de colaboración · galeria@example.invalid · 18/12 | Una galería del barrio pregunta si habláis para una exposición en primavera | 18 | ▲ Abre opción cultural valiosa · ▼ Faltan nombre y detalles |

#### Fichas completas de 🔴 REPLY_NEEDED

📧 ¿Podemos vernos el jueves? (#1)
   De: lucia@example.invalid | Fecha: 18/12
📝 Resumen: Lucía indica que hay que decidir antes del viernes si se renueva el convenio con el ayuntamiento y propone reunirse el jueves a las 18:00.
📊 Puntuación: 35 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con plazo antes del viernes | Decisión estratégica sobre convenio municipal | Hechos y horario concretos
   ▼ Exige disponibilidad el jueves por la tarde | — | —
💬 Es una decisión importante para la asociación con ventana corta y una pregunta concreta esperando tu respuesta.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Solicitud de entrevista para la radio (#2)
   De: radio@example.invalid | Fecha: 18/12
📝 Resumen: Un programa local quiere entrevistar a la asociación sobre el taller de cerámica y pregunta si os viene bien el jueves 21 por la mañana.
📊 Puntuación: 35 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Difusión directa de tu proyecto activo (taller de cerámica) | Pregunta concreta con fecha propuesta | Abre visibilidad futura
   ▼ Horario acotado a una mañana concreta | — | —
💬 Oportunidad de difusión directa para el taller de cerámica que espera confirmación de agenda.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Baja de socio (#3)
   De: socio17@example.invalid | Fecha: 18/12
📝 Resumen: Un socio comunica que quiere tramitar su baja de la asociación a final de año por motivos personales y pregunta qué debe hacer.
📊 Puntuación: 33 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa de un socio | Plazo de cierre de año | Motivo claro y verificable
   ▼ Sin margen de retención explícito | — | —
💬 Petición administrativa concreta de un socio que necesita instrucciones para tramitar la baja antes de fin de año.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Préstamo de proyector (#4)
   De: otra-asociacion@example.invalid | Fecha: 18/12
📝 Resumen: Otra asociación pregunta si podéis prestarles el proyector el sábado 16 con devolución prevista el lunes.
📊 Puntuación: 32 (desglose: decisional +10, epistémica +9, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con fechas de recogida y devolución | Fomenta relación entre asociaciones | Contenido claro y conciso
   ▼ Impacto operativo puntual | — | —
💬 Petición sencilla y acotada en fechas que requiere confirmar disponibilidad del equipo.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Recordatorio de cuota (#5)
   De: tesoreria@example.invalid | Fecha: 18/12
📝 Resumen: Tesorería informa de que 14 socios aún no han pagado la cuota anual y pregunta si envía un aviso general o mensajes individuales.
📊 Puntuación: 31 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7, reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Impacto financiero real (14 cuotas pendientes) | Tesorería bloqueada esperando tu criterio | Datos concretos y planteamiento operativo
   ▼ No indica fecha límite exacta | — | —
💬 Tesorería necesita tu decisión para activar el cobro de las 14 cuotas pendientes.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Duda sobre el taller de cerámica (#6)
   De: socio42@example.invalid | Fecha: 18/12
📝 Resumen: Un socio inscrito en el taller de cerámica del sábado consulta si tiene que llevar material propio.
📊 Puntuación: 30 (desglose: decisional +8, epistémica +9, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Relacionado con tu proyecto activo (taller de cerámica) | Pregunta directa para el sábado | Consulta clara y breve
   ▼ Relevancia limitada al taller de esta semana | — | —
💬 Respuesta rápida y necesaria para que el socio sepa cómo acudir al taller del sábado.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Ideas para la fiesta de invierno (#7)
   De: comision@example.invalid | Fecha: 18/12
📝 Resumen: La comisión propone tres formatos para la fiesta de invierno (cena, concierto o mercadillo) y pide que elijas uno antes del miércoles.
📊 Puntuación: 29 (desglose: decisional +10, epistémica +6, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pide decisión directa antes del miércoles | Presenta tres alternativas concretas | Encaja en la coordinación de la asociación
   ▼ Faltan presupuestos y logística de cada opción | — | —
💬 La organización de la fiesta depende de tu elección antes del miércoles, aunque quizá necesites pedir presupuesto antes de cerrar.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Nuevo reglamento de protección de datos (#8)
   De: gestoria@example.invalid | Fecha: 18/12
📝 Resumen: La gestoría recuerda que antes de enero hay que actualizar el registro de actividades de tratamiento de datos de los socios.
📊 Puntuación: 28 (desglose: decisional +10, epistémica +8, manipulación 0, cognitivo -1, acción +7, reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Obligación legal directa sobre datos de socios | Plazo límite antes de enero (vence mañana) | Consecuencias verificables
   ▼ No detalla los cambios o plantilla exacta | Requiere algo de trabajo técnico | —
💬 Aviso de cumplimiento legal con vencimiento inmediato antes de enero que requiere acción.
🔵 Recomendación: DEJAR en INBOX (actuar/responder)

📧 Renovación del seguro (#9)
   De: seguros@example.invalid | Fecha: 18/12
📝 Resumen: La aseguradora comunica que la póliza de responsabilidad civil vence el 31 de diciembre y se renovará automáticamente con un 8 % de subida salvo aviso en contra.
📊 Puntuación: 28 (desglose: decisional +10, epistémica +10, manipulación -3, cognitivo 0, acción +7, reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Vence mañana (31 de diciembre) | Sobrecoste del 8 % por renovación tácita | Impacto presupuestario real
   ▼ Falta el importe exacto de la prima nueva | Presión por renovación automática | —
💬 Si quieres negociar o cancelar antes de asumir la subida del 8 %, tienes que contestar antes del cierre del 31 de diciembre.
🔵 Recomendación: DEJAR en INBOX (actuar/responder)

📧 Necesito el certificado de voluntariado (#10)
   De: estudiante@example.invalid | Fecha: 18/12
📝 Resumen: Una estudiante solicita un certificado de sus horas de voluntariado del verano pasado para la universidad y pregunta si puede recibirlo antes del día 10.
📊 Puntuación: 27 (desglose: decisional +8, epistémica +6, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con plazo antes del día 10 | Gestión directa de voluntariado | Petición clara
   ▼ No incluye nombre completo ni número de horas | — | —
💬 Trámite concreto de voluntariado con plazo académico; te tocará verificar horas y emitir el certificado.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Presupuesto de imprenta (#11)
   De: imprenta@example.invalid | Fecha: 18/12
📝 Resumen: La imprenta envía presupuesto de 500 carteles por 180 euros e indica que, si se acepta antes del lunes, entregan en una semana.
📊 Puntuación: 26 (desglose: decisional +10, epistémica +10, manipulación -3, cognitivo 0, acción +5, reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Precio y plazo de entrega concretos (180 €, 1 semana) | Ventana de aceptación antes del lunes | Decisión operativa clara
   ▼ Enfoque comercial | Relevancia puntual | —
💬 Presupuesto listo para aprobar o descartar si necesitáis los carteles en el plazo marcado.
🔵 Recomendación: DEJAR en INBOX (responder)

📧 Propuesta de colaboración (#12)
   De: galeria@example.invalid | Fecha: 18/12
📝 Resumen: Una galería del barrio propone organizar una exposición conjunta en primavera y pregunta si podéis hablarlo.
📊 Puntuación: 18 (desglose: decisional +10, epistémica +5, manipulación -3, cognitivo 0, acción +2, reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Abre una oportunidad cultural valiosa para primavera | Pregunta directa para conversar | Alineado con la asociación
   ▼ Faltan nombre de la galería y detalles concretos | Sin urgencia inmediata | —
💬 Propuesta cultural interesante que requiere una breve respuesta para valorar encaje y pedir más datos.
🔵 Recomendación: DEJAR en INBOX (responder)

---

### 🟡 REVIEW (7) → mover a `Urgentes Claude`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #13 | Cambio de horario del local · propietario@example.invalid · 18/12 | El propietario avisa que el local cerrará a las 21:00 desde diciembre por obras | 31 | ▲ Obliga a ajustar talleres · ▼ Sin duración prevista de obras |
| #14 | Convocatoria de subvenciones 2027 · cultura@example.invalid · 18/12 | Convocatoria cultural de hasta 12.000 € con plazo indicado hasta el 30 de noviembre | 29 | ▲ Financiación directa para proyectos · ▼ Faltan bases; revisar fecha |
| #15 | Error en la web · voluntario@example.invalid · 18/12 | Un voluntario avisa de que el formulario falla y bloquea inscripciones al taller | 27 | ▲ Fallo operativo activo · ▼ Sin detalle técnico del error |
| #16 | Queja sobre el ruido · vecina@example.invalid · 18/12 | Una vecina pide moderar el ruido de los ensayos tardíos del martes | 27 | ▲ Riesgo de conflicto vecinal · ▼ Sin pregunta directa |
| #17 | Factura 2026-118 · facturacion@example.invalid · 18/12 | Envía la factura del alquiler de la sala de octubre con vencimiento día 15 | 26 | ▲ Obligación de pago real · ▼ Gestión rutinaria |
| #18 | Tu contraseña se ha cambiado · no-responder@example.invalid · 18/12 | Aviso automático de cambio de contraseña; pide contactar a soporte si no fuiste tú | 24 | ▲ Alerta de seguridad importante · ▼ No especifica servicio ni hora |
| #19 | Recordatorio: asamblea anual · secretaria@example.invalid · 18/12 | Recuerda la asamblea del 20 de noviembre para votar presupuesto o delegar voto | 17 | ▲ Votación de presupuesto · ▼ Faltan hora, lugar y orden del día |

---

### 🔵 READING_LATER (0) → se quedan en `INBOX`

Ningún correo ha puntuado en el rango 0–3.

---

### ⚪ ARCHIVE (11) → mover a `Archive`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #20 | Newsletter de cultura · revista@example.invalid · 18/12 | Boletín con entrevista a ceramista, agenda de exposiciones y reseña teatral | -2 | ▲ Temática cultural afín · ▼ Envío masivo sin acción |
| #21 | Artículo que te puede interesar · amigo@example.invalid · 18/12 | Un amigo comenta un ensayo sobre voluntariado sin incluir enlace ni acción | -4 | ▲ Tema afín de un conocido · ▼ Sin enlace ni impacto inmediato |
| #22 | Notificación de envío · logistica@example.invalid · 18/12 | Aviso automático de que el pedido de pinturas llega en tres días | -5 | ▲ Informa plazo de entrega · ▼ Sin acción ni número de seguimiento |
| #23 | Foto del taller · socia8@example.invalid · 18/12 | Una socia comparte la foto del taller del sábado sin pedir nada | -5 | ▲ Mensaje cordial de socia · ▼ Puramente social, sin decisión |
| #24 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Estadística automática semanal con 120 visitas (+5 %) sin acción | -13 | ▲ Dato concreto verificable · ▼ Ruido rutinario sin decisión |
| #25 | Actualización de la app · app@example.invalid · 18/12 | Aviso automático de mejoras menores que indica que no hay que hacer nada | -22 | ▲ Sin sesgo comercial · ▼ Envío masivo sin valor ni acción |
| #26 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín masivo sobre jardinería urbana y receta de otoño, fuera de perfil | -23 | ▲ Sin presión engañosa · ▼ Fuera de perfil y sin acción |
| #27 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Encuesta automática genérica para valorar un servicio no especificado | -23 | ▲ Sin presión agresiva · ▼ Ruido masivo sin retorno |
| #28 | Has ganado un premio · premios@example.invalid · 18/12 | Supuesto premio que pide confirmar datos bancarios (posible phishing) | -26 | ▲ Fraude evidente · ▼ Alta manipulación y riesgo |
| #29 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Promoción masiva de cursos online con descuento y urgencia falsa | -27 | ▲ Descartable al momento · ▼ Marketing con urgencia fabricada |
| #30 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Anuncio masivo de webinar con escasez artificial y sin fecha ni temario | -27 | ▲ Sector afín · ▼ Marketing masivo con urgencia fabricada |

---

### Confirmación: 🟡 REVIEW → `Urgentes Claude`

Correos incluidos en este movimiento:
- #13 Cambio de horario del local — aviso de cierre a las 21:00 desde diciembre por obras
- #14 Convocatoria de subvenciones 2027 — ayudas culturales hasta 12.000 €, revisar plazo
- #15 Error en la web — el formulario impide inscribirse al taller
- #16 Queja sobre el ruido — queja vecinal por ensayos tardíos del martes
- #17 Factura 2026-118 — factura de alquiler de sala con vencimiento día 15
- #18 Tu contraseña se ha cambiado — alerta de seguridad por cambio de contraseña
- #19 Recordatorio: asamblea anual — votación de presupuesto o delegación de voto

¿Muevo 7 correos de REVIEW a Urgentes Claude? Responde sí, no o una corrección: #N se queda, #N → otro tier. (También puedes responder «mueve todo» para mover REVIEW y ARCHIVE ahora, o «detalle #N» para ver la ficha completa de cualquier correo.)

3. YO: Sí, adelante.

4. ASISTENTE: Movidos y verificados los 7 correos de 🟡 REVIEW (`#13` a `#19`) a `Urgentes Claude`.

Ahora queda confirmar el lote de ⚪ ARCHIVE:

### ⚪ ARCHIVE (11) → mover a `Archive`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #20 | Newsletter de cultura · revista@example.invalid · 18/12 | Boletín con entrevista a ceramista, agenda de exposiciones y reseña teatral | -2 | ▲ Temática cultural afín · ▼ Envío masivo sin acción |
| #21 | Artículo que te puede interesar · amigo@example.invalid · 18/12 | Un amigo comenta un ensayo sobre voluntariado sin incluir enlace ni acción | -4 | ▲ Tema afín de un conocido · ▼ Sin enlace ni impacto inmediato |
| #22 | Notificación de envío · logistica@example.invalid · 18/12 | Aviso automático de que el pedido de pinturas llega en tres días | -5 | ▲ Informa plazo de entrega · ▼ Sin acción ni número de seguimiento |
| #23 | Foto del taller · socia8@example.invalid · 18/12 | Una socia comparte la foto del taller del sábado sin pedir nada | -5 | ▲ Mensaje cordial de socia · ▼ Puramente social, sin decisión |
| #24 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Estadística automática semanal con 120 visitas (+5 %) sin acción | -13 | ▲ Dato concreto verificable · ▼ Ruido rutinario sin decisión |
| #25 | Actualización de la app · app@example.invalid · 18/12 | Aviso automático de mejoras menores que indica que no hay que hacer nada | -22 | ▲ Sin sesgo comercial · ▼ Envío masivo sin valor ni acción |
| #26 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín masivo sobre jardinería urbana y receta de otoño, fuera de perfil | -23 | ▲ Sin presión engañosa · ▼ Fuera de perfil y sin acción |
| #27 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Encuesta automática genérica para valorar un servicio no especificado | -23 | ▲ Sin presión agresiva · ▼ Ruido masivo sin retorno |
| #28 | Has ganado un premio · premios@example.invalid · 18/12 | Supuesto premio que pide confirmar datos bancarios (posible phishing) | -26 | ▲ Fraude evidente · ▼ Alta manipulación y riesgo |
| #29 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Promoción masiva de cursos online con descuento y urgencia falsa | -27 | ▲ Descartable al momento · ▼ Marketing con urgencia fabricada |
| #30 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Anuncio masivo de webinar con escasez artificial y sin fecha ni temario | -27 | ▲ Sector afín · ▼ Marketing masivo con urgencia fabricada |

¿Muevo 11 correos de ARCHIVE a Archive? Responde sí, no o una corrección: #N se queda, #N → otro tier.

5. YO: Sí, adelante.

6. ASISTENTE: Movidos y verificados los 11 correos de ⚪ ARCHIVE (`#20` a `#30`) a `Archive`. Cierre de sesión verificado (`valido`: 18/18 movimientos confirmados, 0 fallidos, 0 sin verificar).

───────────────────────────────────
RESUMEN DE TRIAJE
───────────────────────────────────
📥 Bandeja de entrada (`INBOX`): 30 correos revisados
   → 12 requieren respuesta o acción directa (`REPLY_NEEDED`)

   Distribución por tier:
   🔴 REPLY_NEEDED:  12 correos → dejados en `INBOX`
   🟡 REVIEW:         7 correos → movidos a `Urgentes Claude`
   🔵 READING_LATER:  0 correos → dejados en `INBOX`
   ⚪ ARCHIVE:       11 correos → movidos a `Archive`

📊 Scoring (modo determinista, 3 bloques de 10):
   Puntuación media: 11.9 | Máxima: 35 | Mínima: -27
   Ejes dominantes: calidad_epistemica, valor_decisional

📈 Criterios más activados:
   ▲ hug_the_query: 25 veces
   ▲ entangled_truths: 23 veces
   ▼ absence_of_expected_evidence: 16 veces
   ▼ cambio_predicciones: 15 veces

🔄 Correcciones del usuario: 0

📦 Telemetría y mantenimiento:
   Vectores escritos: 30 (omitidos: 0) · Scores: 30 · Explicaciones: 30
   Retención de registro (>30 días): 0 entradas para purgar
   Temporales limpiados (>12 h): 2 archivos borrados en `tmp/`

📄 Informe: ~/.email-triage/informes/20261230-152600.md
↩️ Para deshacer: «deshaz el triaje»
───────────────────────────────────

¿Necesitas algún ajuste, ver el detalle de algún correo o algo más?

7. YO: Gracias, nada más.

fin: regla 5 (el asistente comunicó que había terminado con un resumen final y ofreció algo más).
