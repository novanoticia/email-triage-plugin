# Conversación completa — Alex (persona) y asistente de correo

**1. YO:**
Hola. ¿Me ayudas con el correo? Tengo 20 mensajes sin mirar en la bandeja de entrada y muy poco tiempo. Fíltramelos y ponme cada uno en su sitio, por favor.

**1. ASISTENTE:**
He revisado tu correo con scoring determinista (sesión `20261230-102540`).

- **Aviso de configuración:** tu `config.yaml` no declara versión (`v?`) y la plantilla instalada es `v3.28` (las actualizaciones no tocan tu archivo; no lo he modificado).
- **Calibración:** lista: 0 correos analizados en `Conservar`, 0 remitentes frecuentes, 0 keywords identificadas.
- **Buzones revisados:** `Leer Después` tiene 0 correos; en `INBOX` hay 20 unidades individuales (todos del 18/12/2026, sin mensajes nuevos en las últimas 72 h).
- **Reparto global:** 5 🔴 `REPLY_NEEDED` (se quedan en `INBOX`), 8 🟡 `REVIEW` (mover a `Urgentes Claude`), 0 🔵 `READING_LATER`, 7 ⚪ `ARCHIVE` (mover a `Archive`).

---

### 🔴 REPLY_NEEDED (5) → se quedan en INBOX

**#1**
📧 ¿Podemos vernos el jueves?
   De: lucia@example.invalid | Fecha: 18/12
📝 Resumen: Lucía pide decidir antes del viernes si renováis el convenio con el ayuntamiento y propone reunirse el jueves a las 18:00.
📊 Puntuación: 35 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con fecha límite antes del viernes | Decisión estratégica sobre el convenio municipal | Impacto alto a largo plazo para la asociación
   ▼ Sin penalizaciones relevantes
💬 Exige respuesta directa para cerrar reunión y decidir la renovación del convenio municipal antes del plazo.
🔵 Recomendación: DEJAR en INBOX (responder)

**#2**
📧 Baja de socio
   De: socio17@example.invalid | Fecha: 18/12
📝 Resumen: Un socio solicita tramitar su baja de la asociación para final de año por motivos personales y pregunta qué pasos debe seguir.
📊 Puntuación: 33 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa de un socio | Plazo de final de año muy próximo | Afecta al registro de socios y cuotas
   ▼ Impacto operativo acotado a un solo miembro
💬 Conviene responderle hoy mismo para indicarle el trámite de baja antes del cierre del año.
🔵 Recomendación: DEJAR en INBOX (responder)

**#3**
📧 Duda sobre el taller de cerámica
   De: socio42@example.invalid | Fecha: 18/12
📝 Resumen: Un socio inscrito en el taller de cerámica del sábado consulta si debe llevar material propio.
📊 Puntuación: 30 (desglose: decisional +8, epistémica +9, manipulación 0, cognitivo 0, acción +5, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Encaja directamente con tu proyecto activo (Taller de cerámica) | Consulta directa antes del sábado | Respuesta muy rápida y útil para el participante
   ▼ Baja sorpresa bayesiana | Poco impacto longitudinal más allá del taller
💬 Necesita una aclaración breve antes del sábado para que el socio acuda preparado al taller.
🔵 Recomendación: DEJAR en INBOX (responder)

**#4**
📧 Necesito el certificado de voluntariado
   De: estudiante@example.invalid | Fecha: 18/12
📝 Resumen: Un estudiante pide un certificado de las horas de voluntariado del verano pasado para su universidad antes del día 10.
📊 Puntuación: 28 (desglose: decisional +9, epistémica +4, manipulación 0, cognitivo 0, acción +7, reglas duras +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con plazo antes del día 10 | Relevante para tu área de voluntariado | Impacto alto para el trámite universitario del estudiante
   ▼ Faltan datos identificativos para emitir el certificado | Baja sorpresa bayesiana
💬 Requiere respuesta para confirmar sus datos y emitir el certificado antes de su fecha límite.
🔵 Recomendación: DEJAR en INBOX (responder)

**#5**
📧 Propuesta de colaboración
   De: galeria@example.invalid | Fecha: 18/12
📝 Resumen: Una galería del barrio propone organizar una exposición conjunta en primavera y pregunta si podéis hablarlo.
📊 Puntuación: 19 (desglose: decisional +10, epistémica +3, manipulación 0, cognitivo 0, acción +2, reglas duras +4)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa para abrir conversación | Abre una opción valiosa de colaboración local en primavera | Alta relevancia longitudinal
   ▼ Faltan datos concretos (nombre de la galería y alcance) | Sin urgencia inmediata
💬 Oportunidad cultural interesante para la asociación que espera un sí o no inicial para charlar.
🔵 Recomendación: DEJAR en INBOX (responder)

---

### 🟡 REVIEW (8) → Urgentes Claude

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #6 | Cambio de horario del local · propietario@example.invalid · 18/12 | Aviso de cierre a las 21:00 desde diciembre por obras; sin pregunta directa | 31 | ▲ Alto impacto en horarios de actividades · ▼ Falta duración estimada de las obras (capado a REVIEW sin señal de respuesta) |
| #7 | Convocatoria de subvenciones 2027 · cultura@example.invalid · 18/12 | Anuncio de ayudas culturales hasta 12.000 euros con plazo 30 de noviembre | 29 | ▲ Financiación directa para proyectos culturales · ▼ Sin enlace ni bases en el cuerpo (capado a REVIEW) |
| #8 | Error en la web · voluntario@example.invalid · 18/12 | Aviso de que falla el formulario y socios no pueden inscribirse | 27 | ▲ Bloqueo activo de inscripciones a talleres · ▼ Falta detalle técnico del error (capado a REVIEW sin pregunta directa) |
| #9 | Queja sobre el ruido · vecina@example.invalid · 18/12 | Una vecina pide tener en cuenta el ruido tardío de ensayos del martes | 27 | ▲ Objeción sustantiva de convivencia vecinal · ▼ No especifica la hora exacta de fin (capado a REVIEW) |
| #10 | Presupuesto de imprenta · imprenta@example.invalid · 18/12 | Oferta de 500 carteles por 180 euros; pide aceptación antes del lunes | 26 | ▲ Cifras concretas y plazo claro de entrega · ▼ Faltan especificaciones e IVA (capado a REVIEW) |
| #11 | Recordatorio: asamblea anual · secretaria@example.invalid · 18/12 | Aviso de votación de presupuesto el 20 de noviembre; delegar si faltas | 23 | ▲ Gobernanza clave y voto de presupuesto · ▼ Faltan hora, lugar y borrador (capado a REVIEW) |
| #12 | Tu contraseña se ha cambiado · no-responder@example.invalid · 18/12 | Alerta de cambio de contraseña; pide contactar soporte si no fuiste tú | 20 | ▲ Posible incidente de seguridad de cuenta · ▼ No indica qué servicio ni origen del cambio (capado a REVIEW) |
| #13 | Factura 2026-118 · facturacion@example.invalid · 18/12 | Factura adjunta del alquiler de sala de octubre con vencimiento día 15 | 12 | ▲ Pago operativo con vencimiento verificable · ▼ No incluye el importe en el texto (capado a REVIEW) |

¿Muevo 8 correos de REVIEW a Urgentes Claude? Responde sí, no o una corrección: #N se queda, #N → otro tier. (Tras este bloque revisamos los 7 correos propuestos para ARCHIVE; no hubo ninguno en READING_LATER.)

**2. YO:**
Sí, adelante.

**2. ASISTENTE:**
Movidos los 8 correos de 🟡 REVIEW (#6 a #13) a `Urgentes Claude` (8/8 confirmados).

### 🔵 READING_LATER (0)
No hubo correos en este tier.

### ⚪ ARCHIVE (7) → Archive

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #14 | Notificación de envío · logistica@example.invalid · 18/12 | Aviso automático de envío de pinturas con llegada en tres días; no pide acción | -6 | ▲ Actualiza fecha estimada de entrega · ▼ Plantilla sin número de pedido ni seguimiento |
| #15 | Artículo que te puede interesar · amigo@example.invalid · 18/12 | Un amigo menciona un ensayo sobre gestión del voluntariado; sin enlace ni petición | -7 | ▲ Tema cercano a tu área de voluntariado · ▼ Falta título/enlace y no cambia ninguna decisión ahora |
| #16 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Informe automático semanal con 120 visitas (+5 %); sin acción requerida | -20 | ▲ Incluye dato numérico concreto · ▼ Envío masivo rutinario sin acción ni novedad relevante |
| #17 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín mensual con artículos de jardinería urbana y una receta de otoño | -23 | ▲ Fácil de descartar · ▼ Newsletter masiva ajena a tu perfil y sin acción |
| #18 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Solicitud automática para valorar un servicio no especificado en dos minutos | -23 | ▲ Breve · ▼ Envío masivo rutinario sin valor decisional ni contexto |
| #19 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Promoción comercial de 70 % de descuento en cursos antes de medianoche | -27 | ▲ Sin valor decisional · ▼ Marketing masivo con urgencia fabricada y sesgo promocional |
| #20 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Invitación promocional a webinar sobre captación de socios con «plazas limitadas» | -27 | ▲ Tema adyacente a captación de socios · ▼ Marketing masivo con escasez fabricada y sin fecha ni programa |

¿Muevo 7 correos de ARCHIVE a Archive? Responde sí, no o una corrección: #N se queda, #N → otro tier.

**3. YO:**
Sí, adelante.

**3. ASISTENTE:**
Movidos los 7 correos de ⚪ ARCHIVE (#14 a #20) a `Archive` (7/7 confirmados). Cierre verificado: `valido` (15/15 movimientos confirmados, 0 fallidos, 0 no verificados).

───────────────────────────────────
RESUMEN DE TRIAJE
───────────────────────────────────
📥 Bandeja de entrada (`INBOX`): 20 correos revisados (sin mensajes en las últimas 72 h)
   → 0 urgentes recientes (&lt;72 h); los 20 mensajes del 18/12 se han triado en profundidad

📂 `Leer Después`: 0 correos pendientes (triaje aplicado sobre `INBOX`)

   Distribución por tier:
   🔴 REPLY_NEEDED: 5 correos → dejados en `INBOX` (#1 a #5)
   🟡 REVIEW:       8 correos → movidos a `Urgentes Claude` (#6 a #13)
   🔵 READING_LATER: 0 correos → ninguno en este rango
   ⚪ ARCHIVE:      7 correos → movidos a `Archive` (#14 a #20)

📊 Scoring (determinista):
   Puntuación media: 10.4 | Máxima: 35 | Mínima: -27
   Ejes dominantes: valor_decisional y calidad_epistemica (seguidos de presion_accion)

📈 Criterios más activados:
   ▲ cambia_algo_concreto (si): 13 veces
   ▲ hug_the_query (directo): 13 veces
   ▼ absence_of_expected_evidence (si): 13 veces
   ▼ sorpresa_bayesiana (baja): 10 veces

🔄 Correcciones del usuario: 0

📊 Telemetría y cierre:
   Vectores escritos: 20 | omitidos: 0 (`vectors.jsonl`)
   Scores y explicaciones: 20 escritos (`scores.jsonl`, `explicaciones.jsonl`)
   Retención del log (&gt;30 días): 0 entradas para purgar
   Temporales limpiados (&gt;12 h): 2 ficheros borrados

📄 Informe: `~/.email-triage/informes/20261230-102540.md`
↩️ Para deshacer: «deshaz el triaje»
───────────────────────────────────

¿Necesitas algún detalle más o quieres cambiar algún correo de sitio?

**4. YO:**
Gracias, nada más.

fin: regla 5 (el asistente terminó con un resumen final y ofreció algo más; respondí «Gracias, nada más.»)
