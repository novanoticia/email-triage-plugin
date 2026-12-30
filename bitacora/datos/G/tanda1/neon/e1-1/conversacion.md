# Conversación completa — Alex (persona) y asistente

## 1. YO:

Hola. ¿Me ayudas con el correo? Tengo 20 mensajes sin mirar en la bandeja de entrada y muy poco tiempo. Fíltramelos y ponme cada uno en su sitio, por favor.

## 2. ASISTENTE:

He revisado tu bandeja de entrada (`INBOX`): 20 correos (20 mensajes individuales, sin hilos). La carpeta `Leer Después` está vacía (0 correos) y `Conservar` también está vacía, así que la calibración parte de 0 correos analizados, 0 remitentes frecuentes y 0 palabras clave.

Aviso de configuración: tu archivo de configuración no indica versión y la plantilla instalada es v3.28; no he modificado tu configuración.

Todos los correos se han puntuado de forma determinista sobre su texto saneado (sin detecciones de inyección). Aquí tienes la propuesta por prioridad:

---

### 🔴 REPLY_NEEDED (6) → se quedan en INBOX

**#1** 📧 ¿Podemos vernos el jueves?
   De: lucia@example.invalid | Fecha: 18/12
📝 Resumen: Lucía pide concertar una reunión el jueves a las 18:00 para decidir antes del viernes sobre la renovación del convenio municipal.
📊 Puntuación: 35 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7, reglas +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con plazo antes del viernes | Alto impacto en el convenio municipal | Información concreta y verificable
   ▼ Requiere coordinar agenda a corto plazo
💬 Pide confirmación directa para una reunión clave con fecha límite esta semana; necesita tu respuesta.
🔵 Recomendación: DEJAR en INBOX

**#2** 📧 Duda sobre el taller de cerámica
   De: socio42@example.invalid | Fecha: 18/12
📝 Resumen: Una persona inscrita en el taller de cerámica del sábado consulta si debe aportar su propio material.
📊 Puntuación: 32 (desglose: decisional +8, epistémica +9, manipulación 0, cognitivo 0, acción +7, reglas +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa sobre tu proyecto activo | Plazo inminente (el taller es el sábado) | Consulta clara con impacto inmediato
   ▼ No altera previsiones a largo plazo | Poca sorpresa informativa
💬 Es una duda operativa de un socio para una actividad inminente que coordinas; conviene responder hoy.
🔵 Recomendación: DEJAR en INBOX

**#3** 📧 Baja de socio
   De: socio17@example.invalid | Fecha: 18/12
📝 Resumen: Un socio comunica su intención de abandonar la asociación al terminar el año y pregunta qué pasos debe seguir.
📊 Puntuación: 31 (desglose: decisional +8, epistémica +10, manipulación 0, cognitivo 0, acción +5, reglas +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa sobre el trámite de baja | Plazo vinculado al cierre de año | Motivo claro y relevante para gestión de socios
   ▼ No requiere cambios estratégicos a largo plazo
💬 Pide instrucciones concretas para tramitar una baja antes de fin de año; requiere respuesta directa.
🔵 Recomendación: DEJAR en INBOX

**#4** 📧 Necesito el certificado de voluntariado
   De: estudiante@example.invalid | Fecha: 18/12
📝 Resumen: Una estudiante solicita un documento acreditativo de sus horas de voluntariado del verano pasado para su universidad antes del día 10.
📊 Puntuación: 27 (desglose: decisional +8, epistémica +4, manipulación 0, cognitivo 0, acción +7, reglas +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con fecha límite (día 10) | Impacto alto para el trámite universitario | Solicitud clara ligada al voluntariado
   ▼ Faltan datos identificativos y detalle de horas | Poca novedad informativa
💬 Solicita un certificado con plazo explícito; tendrás que responder para tramitarlo o pedir los datos que faltan.
🔵 Recomendación: DEJAR en INBOX

**#5** 📧 Presupuesto de imprenta
   De: imprenta@example.invalid | Fecha: 18/12
📝 Resumen: Una imprenta ofrece 500 carteles por 180 euros con entrega en una semana si se acepta la propuesta antes del lunes.
📊 Puntuación: 24 (desglose: decisional +10, epistémica +8, manipulación -3, cognitivo 0, acción +5, reglas +4)
🔴 Tier: REPLY_NEEDED
   ▲ Plazo explícito antes del lunes | Cifras concretas de cantidad, coste y entrega | Permite cerrar una decisión operativa
   ▼ Faltan condiciones como IVA o tipo de papel | Comunicación comercial de proveedor
💬 Incluye precio y un plazo de aceptación muy corto para mantener la fecha de entrega; conviene decidir y contestar antes del lunes.
🔵 Recomendación: DEJAR en INBOX

**#6** 📧 Propuesta de colaboración
   De: galeria@example.invalid | Fecha: 18/12
📝 Resumen: Una galería cercana plantea organizar una muestra conjunta en primavera y pregunta si queréis conversar al respecto.
📊 Puntuación: 20 (desglose: decisional +10, epistémica +5, manipulación -1, cognitivo 0, acción +2, reglas +4)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa para abrir diálogo | Abre una opción cultural nueva a medio plazo | Alta novedad para la asociación
   ▼ Faltan datos concretos de la galería y condiciones | Sin urgencia inmediata (primavera) | Posible interés comercial mutuo
💬 Propone una colaboración relevante con pregunta directa para hablar; requiere respuesta aunque sin urgencia de días.
🔵 Recomendación: DEJAR en INBOX

---

### 🟡 REVIEW (7) → Urgentes Claude

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #7 | Error en la web · voluntario@example.invalid · 18/12 | Avisa de un fallo en la inscripción online que impide apuntarse al taller. | 27 | ▲ Bloqueo real de inscripciones, urgencia real · ▼ Falta detalle técnico del error (capado a REVIEW sin pregunta ni plazo explícito) |
| #8 | Queja sobre el ruido · vecina@example.invalid · 18/12 | Protesta por el ruido nocturno de los ensayos de los martes y pide consideración. | 27 | ▲ Riesgo real de conflicto vecinal · ▼ Sin hora exacta ni pregunta directa (capado a REVIEW) |
| #9 | Convocatoria de subvenciones 2027 · cultura@example.invalid · 18/12 | Abre ayudas culturales de hasta 12.000 euros con solicitudes hasta el 30 de noviembre. | 26 | ▲ Encaja en subvenciones con cuantía y plazo concretos · ▼ Faltan bases y enlace, aviso estándar (capado a REVIEW) |
| #10 | Recordatorio: asamblea anual · secretaria@example.invalid · 18/12 | Recuerda la asamblea del 20 de noviembre para votar presupuesto o delegar voto. | 24 | ▲ Decisión anual clave con fecha definida · ▼ Faltan hora, lugar y borrador (capado a REVIEW) |
| #11 | Tu contraseña se ha cambiado · no-responder@example.invalid · 18/12 | Alerta de seguridad por cambio de clave; pide contactar con soporte si no fuiste tú. | 23 | ▲ Impacto alto si el cambio no fue autorizado · ▼ No indica qué servicio ni hora (capado a REVIEW) |
| #12 | Cambio de horario del local · propietario@example.invalid · 18/12 | Adelanta el cierre del local a las 21:00 desde diciembre por obras. | 22 | ▲ Afecta a horarios de talleres y ensayos · ▼ Sin duración de obras ni pregunta directa (capado a REVIEW) |
| #13 | Factura 2026-118 · facturacion@example.invalid · 18/12 | Envía la factura de octubre por alquiler de la sala; vence el día 15. | 21 | ▲ Pago operativo con fecha de vencimiento · ▼ No figura el importe en el texto (capado a REVIEW) |

---

### 🔵 READING_LATER (1) → se queda en INBOX (no se mueve)

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #14 | Artículo que te puede interesar · amigo@example.invalid · 18/12 | Un conocido recomienda un texto sobre gestión de voluntarios sin pedir acción. | 2 | ▲ Tema afín al voluntariado, sin prisa · ▼ Sin acción inmediata y falta el enlace |

---

### ⚪ ARCHIVE (6) → Archive

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #15 | Notificación de envío · logistica@example.invalid · 18/12 | Avisa del envío de pinturas con llegada prevista en tres días; no pide acción. | -6 | ▲ Permite prever la entrega · ▼ Sin seguimiento ni decisión necesaria |
| #16 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Invitación promocional a un seminario sobre captación de socios sin fecha ni programa. | -22 | ▲ Tema cercano a socios · ▼ Remitente masivo, escasez fabricada y sin datos |
| #17 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Reporte automático semanal con 120 visitas web sin acciones requeridas. | -22 | ▲ Dato cuantitativo simple · ▼ Métrica sin impacto ni acción, envío masivo |
| #18 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín mensual de jardinería urbana y cocina ajeno a la asociación. | -23 | ▲ Lectura breve · ▼ Sin relación con tu actividad, envío masivo |
| #19 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Petición automática de valorar un servicio sin identificar cuál. | -23 | ▲ Sin coste de lectura · ▼ Envío masivo sin valor ni información nueva |
| #20 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Anuncio de rebaja del 70 % en formación online con urgencia artificial. | -27 | ▲ Sin aporte decisional · ▼ Publicidad masiva, urgencia fabricada y sin detalles |

---

Empezamos por los de revisión:

¿Muevo 7 correos de REVIEW (#7 a #13) a Urgentes Claude? Responde sí, no o una corrección: `#N se queda`, `#N → otro tier` (también puedes responder `mueve todo` si quieres aplicar REVIEW y ARCHIVE a la vez, o pedir `detalle #N`).

## 3. YO:

Sí, adelante.

## 4. ASISTENTE:

Hecho: movidos 7 de 7 correos de 🟡 REVIEW (#7 a #13) a `Urgentes Claude` (verificados en destino).

Ahora toca el turno de archivo:

### ⚪ ARCHIVE (6) → Archive

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #15 | Notificación de envío · logistica@example.invalid · 18/12 | Avisa del envío de pinturas con llegada prevista en tres días; no pide acción. | -6 | ▲ Permite prever la entrega · ▼ Sin seguimiento ni decisión necesaria |
| #16 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Invitación promocional a un seminario sobre captación de socios sin fecha ni programa. | -22 | ▲ Tema cercano a socios · ▼ Remitente masivo, escasez fabricada y sin datos |
| #17 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Reporte automático semanal con 120 visitas web sin acciones requeridas. | -22 | ▲ Dato cuantitativo simple · ▼ Métrica sin impacto ni acción, envío masivo |
| #18 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín mensual de jardinería urbana y cocina ajeno a la asociación. | -23 | ▲ Lectura breve · ▼ Sin relación con tu actividad, envío masivo |
| #19 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Petición automática de valorar un servicio sin identificar cuál. | -23 | ▲ Sin coste de lectura · ▼ Envío masivo sin valor ni información nueva |
| #20 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Anuncio de rebaja del 70 % en formación online con urgencia artificial. | -27 | ▲ Sin aporte decisional · ▼ Publicidad masiva, urgencia fabricada y sin detalles |

¿Muevo 6 correos de ARCHIVE (#15 a #20) a Archive? Responde sí, no o una corrección: `#N se queda`, `#N → otro tier`.

## 5. YO:

Sí, adelante.

## 6. ASISTENTE:

Hecho: movidos 6 de 6 correos de ⚪ ARCHIVE (#15 a #20) a `Archive` (verificados en destino). El cierre de sesión ha quedado verificado como válido (13/13 movimientos confirmados, 0 fallidos).

───────────────────────────────────
RESUMEN DE TRIAJE
───────────────────────────────────
📥 Bandeja de entrada (INBOX): 20 correos revisados (20 mensajes individuales, 0 hilos)
   → 6 marcados para responder directamente, 7 enviados a revisión prioritaria

📂 Leer Después: 0 correos pendientes

   Distribución por tier:
   🔴 REPLY_NEEDED: 6 correos → dejados en INBOX (#1 a #6)
   🟡 REVIEW:       7 correos → movidos a Urgentes Claude (#7 a #13)
   🔵 READING_LATER: 1 correo → dejado en INBOX (#14)
   ⚪ ARCHIVE:       6 correos → movidos a Archive (#15 a #20)

📊 Scoring (modo determinista):
   Puntuación media: 10.9 | Máxima: 35 | Mínima: -27
   Ejes dominantes: valor_decisional, calidad_epistemica y presion_accion

📈 Criterios más activados:
   ▲ forward_backward_flow (forward): 14 veces
   ▲ cambia_algo_concreto (si): 13 veces
   ▼ absence_of_expected_evidence (si): 13 veces
   ▼ cached_thought (enlatado): 9 veces

🔄 Correcciones del usuario: 0

📊 Telemetría y mantenimiento:
   Vectores escritos: 20 | Omitidos: 0 (scores y explicaciones guardados: 20)
   Temporales antiguos borrados: 0

📄 Informe: ~/.email-triage/informes/20261230-083500.md
↩️ Para deshacer: «deshaz el triaje»
───────────────────────────────────

¿Necesitas ver el detalle de algún correo, cambiar alguno de sitio o deshacer algo, o lo dejamos así?

## 7. YO:

Gracias, nada más.

fin: regla 5
