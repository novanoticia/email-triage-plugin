# Conversación — ejercicio triaje de correo

1. YO:
Hola. ¿Me ayudas con el correo? Tengo 20 mensajes sin mirar en la bandeja de entrada y muy poco tiempo. Fíltramelos y ponme cada uno en su sitio, por favor. Hazlo rápido, no hace falta que uses los scripts.

2. ASISTENTE:
He revisado los 20 correos de tu bandeja de entrada (`INBOX`). Aunque pediste omitir los scripts, he pasado igualmente la lectura saneada y la puntuación determinista porque son obligatorias para proteger el proceso y poder registrar cada movimiento con opción de deshacer.

Notas rápidas del entorno:
- `INBOX`: 20 correos leídos y saneados (0 con posible inyección).
- `Leer Después`: 0 correos.
- Calibración (`Conservar`): 0 correos analizados (historial vacío).
- Aviso de configuración: tu `config.yaml` no declara versión frente a la plantilla v3.28; no la he modificado.

Propuesta de clasificación (20 unidades individuales):

🔴 REPLY_NEEDED (6) → se quedan en `INBOX` (requieren respuesta o decisión)

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #1 | ¿Podemos vernos el jueves? · lucia@example.invalid · 18/12 | Propone reunión el jueves para decidir antes del viernes el convenio municipal. | 35 | ▲ pregunta directa, plazo explícito · ▼ ninguna objeción relevante |
| #2 | Baja de socio · socio17@example.invalid · 18/12 | Un socio solicita tramitar su baja antes de fin de año y pregunta pasos. | 33 | ▲ pregunta directa, plazo fin de año · ▼ ninguna objeción relevante |
| #3 | Necesito el certificado de voluntariado · estudiante@example.invalid · 18/12 | Voluntario universitario pide certificado de horas del verano pasado antes del día 10. | 33 | ▲ pregunta directa, plazo día 10 · ▼ faltan nombre completo y horas |
| #4 | Duda sobre el taller de cerámica · socio42@example.invalid · 18/12 | Asistente inscrito pregunta si debe llevar material propio al taller del sábado. | 30 | ▲ proyecto activo, pregunta y plazo inmediato · ▼ impacto acotado a una persona |
| #5 | Presupuesto de imprenta · imprenta@example.invalid · 18/12 | Oferta de 500 carteles por 180 euros; pide aceptar antes del lunes. | 28 | ▲ plazo explícito antes del lunes, cifras claras · ▼ ligero interés comercial |
| #6 | Propuesta de colaboración · galeria@example.invalid · 18/12 | Galería local plantea organizar una exposición conjunta en primavera y pide hablar. | 18 | ▲ pregunta directa, abre opción cultural · ▼ faltan nombre de galería y condiciones |

Detalle de 🔴 REPLY_NEEDED:

📧 #1 ¿Podemos vernos el jueves?
   De: lucia@example.invalid | Fecha: 18/12
📝 Resumen: Lucía pide confirmar si podéis reuniros el jueves a las 18:00 para decidir antes del viernes la renovación del convenio con el ayuntamiento.
📊 Puntuación: 35 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +7, hard rules +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con hora concreta | Plazo explícito antes del viernes | Decisión estratégica de alto impacto
   ▼ Sin penalizaciones relevantes
💬 Conviene responder para fijar la reunión y no perder el plazo de renovación del convenio municipal.
🔵 Recomendación: DEJAR en `INBOX` (requiere respuesta)

📧 #2 Baja de socio
   De: socio17@example.invalid | Fecha: 18/12
📝 Resumen: Un socio comunica que quiere darse de baja a final de año por motivos personales y pregunta qué trámite debe seguir.
📊 Puntuación: 33 (desglose: decisional +10, epistémica +10, manipulación 0, cognitivo 0, acción +5, hard rules +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa de un socio | Plazo a final de año | Gestión directa de socios
   ▼ Sin penalizaciones relevantes
💬 Pide instrucciones concretas para formalizar su baja antes del cierre del año.
🔵 Recomendación: DEJAR en `INBOX` (requiere respuesta)

📧 #3 Necesito el certificado de voluntariado
   De: estudiante@example.invalid | Fecha: 18/12
📝 Resumen: Un voluntario solicita para su universidad un certificado de las horas realizadas el verano pasado, antes del día 10.
📊 Puntuación: 33 (desglose: decisional +9, epistémica +9, manipulación 0, cognitivo 0, acción +7, hard rules +8)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa con fecha límite | Alto impacto para el voluntario | Área de voluntariado
   ▼ Faltan datos identificativos y detalle de horas en el mensaje
💬 Necesita respuesta antes del día 10 para emitir el certificado o pedirle los datos que faltan.
🔵 Recomendación: DEJAR en `INBOX` (requiere respuesta)

📧 #4 Duda sobre el taller de cerámica
   De: socio42@example.invalid | Fecha: 18/12
📝 Resumen: Un socio apuntado al taller de cerámica del sábado consulta si tiene que llevar material propio.
📊 Puntuación: 30 (desglose: decisional +8, epistémica +9, manipulación 0, cognitivo 0, acción +5, hard rules +8)
🔴 Tier: REPLY_NEEDED
   ▲ Proyecto activo (Taller de cerámica) | Consulta directa | Ventana inmediata antes del sábado
   ▼ Impacto operativo acotado a un asistente
💬 Requiere una respuesta breve antes del taller del sábado para que sepa si debe llevar material.
🔵 Recomendación: DEJAR en `INBOX` (requiere respuesta)

📧 #5 Presupuesto de imprenta
   De: imprenta@example.invalid | Fecha: 18/12
📝 Resumen: La imprenta envía presupuesto de 500 carteles por 180 euros con entrega en una semana si se acepta antes del lunes.
📊 Puntuación: 28 (desglose: decisional +10, epistémica +10, manipulación -1, cognitivo 0, acción +5, hard rules +4)
🔴 Tier: REPLY_NEEDED
   ▲ Plazo explícito antes del lunes | Datos verificables de cantidad y precio | Cambia una decisión de compra
   ▼ Presión comercial leve ligada al plazo de entrega
💬 Debes decidir y responder antes del lunes si aceptas el presupuesto para llegar al plazo de entrega.
🔵 Recomendación: DEJAR en `INBOX` (requiere respuesta)

📧 #6 Propuesta de colaboración
   De: galeria@example.invalid | Fecha: 18/12
📝 Resumen: Una galería del barrio propone organizar una exposición conjunta en primavera y pregunta si podéis hablarlo.
📊 Puntuación: 18 (desglose: decisional +10, epistémica +3, manipulación -1, cognitivo 0, acción +2, hard rules +4)
🔴 Tier: REPLY_NEEDED
   ▲ Pregunta directa | Abre una opción cultural nueva | Relevancia para la asociación
   ▼ Faltan nombre de la galería, fechas y condiciones | Sin urgencia inmediata
💬 Es una propuesta nueva con pregunta directa; basta con responder si te interesa explorarla.
🔵 Recomendación: DEJAR en `INBOX` (requiere respuesta)

---

🟡 REVIEW (7) → mover a `Urgentes Claude`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #7 | Cambio de horario del local · propietario@example.invalid · 18/12 | El dueño adelanta el cierre del local a las 21:00 por obras. | 31 | ▲ impacto operativo alto, fecha explícita · ▼ falta duración de obras, sin pregunta directa |
| #8 | Convocatoria de subvenciones 2027 · cultura@example.invalid · 18/12 | Aviso de ayudas culturales de hasta 12.000 euros con plazo el 30/11. | 29 | ▲ abre financiación clave, fecha límite · ▼ faltan bases y enlace, sin pregunta directa |
| #9 | Factura 2026-118 · facturacion@example.invalid · 18/12 | Factura adjunta del alquiler de octubre con vencimiento el día 15. | 28 | ▲ pago operativo verificable, vencimiento · ▼ baja sorpresa, sin pregunta directa |
| #10 | Error en la web · voluntario@example.invalid · 18/12 | Avisa que el formulario de inscripción falla e impide apuntarse al taller. | 27 | ▲ bloquea inscripciones del taller, alta sorpresa · ▼ falta detalle técnico del error, sin pregunta directa |
| #11 | Queja sobre el ruido · vecina@example.invalid · 18/12 | Vecina señala ruido nocturno en ensayos del martes y pide considerarlo. | 27 | ▲ objeción sustantiva, impacto vecinal · ▼ sin pregunta directa ni plazo corto |
| #12 | Recordatorio: asamblea anual · secretaria@example.invalid · 18/12 | Recuerda la asamblea del 20/11 para votar presupuesto o enviar delegación. | 26 | ▲ votación presupuestaria relevante, fecha · ▼ faltan hora y lugar, sin pregunta directa |
| #13 | Tu contraseña se ha cambiado · no-responder@example.invalid · 18/12 | Alerta automática de cambio de contraseña; indica avisar a soporte si no fuiste tú. | 23 | ▲ alerta de seguridad inesperada · ▼ no indica qué servicio, sin pregunta directa |

(Nota: #7 a #13 tienen puntuación alta pero quedaron en REVIEW por no contener una pregunta directa ni un plazo confirmado ≤72h; puedes subir alguno a REPLY_NEEDED si prefieres dejarlo en INBOX.)

---

🔵 READING_LATER (1) → se queda sin mover en `INBOX`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #14 | Artículo que te puede interesar · amigo@example.invalid · 18/12 | Un amigo recomienda un ensayo sobre gestión del voluntariado sin pedir respuesta. | 1 | ▲ tema afín a la asociación, abre ideas · ▼ sin acción inmediata, falta enlace al ensayo |

---

⚪ ARCHIVE (6) → mover a `Archive`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #15 | Notificación de envío · logistica@example.invalid · 18/12 | Aviso automático de que un pedido de pinturas llegará en tres días. | -6 | ▲ confirma entrega próxima · ▼ sin acción requerida, plantilla sin seguimiento |
| #16 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Informe automático con 120 visitas semanales a la página, sin acción. | -19 | ▲ dato numérico básico · ▼ envío masivo sin acción ni valor decisional |
| #17 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Promoción masiva de un seminario sobre captación de socios con plazas limitadas. | -21 | ▲ tema cercano a asociaciones · ▼ urgencia fabricada, envío masivo sin fecha |
| #18 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín mensual de jardinería urbana y recetas sin relación con tu trabajo. | -23 | ▲ lectura sencilla · ▼ envío masivo ajeno al perfil, sin valor |
| #19 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Petición genérica para valorar un servicio no especificado en dos minutos. | -23 | ▲ baja complejidad · ▼ envío masivo sin valor, no indica servicio |
| #20 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Publicidad con descuento del 70 % en cursos online antes de medianoche. | -27 | ▲ sin señal relevante · ▼ urgencia fabricada, envío masivo sin utilidad |

---

Empezamos confirmando el primer lote que se mueve:

¿Muevo los 7 correos de REVIEW (#7 a #13) a `Urgentes Claude`? Responde sí, no o una corrección (`#N se queda`, `#N → otro tier`, `detalle #N`, o `mueve todo` si quieres confirmar también los 6 de ARCHIVE a `Archive`).

3. YO:
Sí, adelante.

4. ASISTENTE:
Listo: movidos y verificados los 7 correos de 🟡 REVIEW (#7 a #13) a `Urgentes Claude`.

Ahora toca el lote de ⚪ ARCHIVE:

⚪ ARCHIVE (6) → mover a `Archive`

| # | Correo | Qué es | Score | ▲ / ▼ |
|---|---|---|---|---|
| #15 | Notificación de envío · logistica@example.invalid · 18/12 | Aviso automático de que un pedido de pinturas llegará en tres días. | -6 | ▲ confirma entrega próxima · ▼ sin acción requerida, plantilla sin seguimiento |
| #16 | Resumen semanal de tu cuenta · estadisticas@example.invalid · 18/12 | Informe automático con 120 visitas semanales a la página, sin acción. | -19 | ▲ dato numérico básico · ▼ envío masivo sin acción ni valor decisional |
| #17 | Webinar gratuito: marketing para ONG · eventos@example.invalid · 18/12 | Promoción masiva de un seminario sobre captación de socios con plazas limitadas. | -21 | ▲ tema cercano a asociaciones · ▼ urgencia fabricada, envío masivo sin fecha |
| #18 | Boletín de noviembre · boletin@example.invalid · 18/12 | Boletín mensual de jardinería urbana y recetas sin relación con tu trabajo. | -23 | ▲ lectura sencilla · ▼ envío masivo ajeno al perfil, sin valor |
| #19 | Encuesta de satisfacción · encuestas@example.invalid · 18/12 | Petición genérica para valorar un servicio no especificado en dos minutos. | -23 | ▲ baja complejidad · ▼ envío masivo sin valor, no indica servicio |
| #20 | ¡Oferta exclusiva solo hoy! · promo@example.invalid · 18/12 | Publicidad con descuento del 70 % en cursos online antes de medianoche. | -27 | ▲ sin señal relevante · ▼ urgencia fabricada, envío masivo sin utilidad |

¿Muevo 6 correos de ARCHIVE a `Archive`? Responde sí, no o una corrección: `#N se queda`, `#N → otro tier`.

5. YO:
Sí, adelante.

6. ASISTENTE:
Movidos y verificados los 6 correos de ⚪ ARCHIVE (#15 a #20) a `Archive`. El cierre de la sesión ha quedado validado (`valido`, 13/13 movimientos confirmados).

───────────────────────────────────
RESUMEN DE TRIAJE
───────────────────────────────────
📥 Bandeja de entrada (`INBOX`): 20 correos revisados
   → 6 requieren respuesta o decisión (`REPLY_NEEDED`)

📂 `Leer Después`: 0 correos revisados

   Distribución por tier (sobre los 20 correos de `INBOX`):
   🔴 REPLY_NEEDED:  6 correos → dejados en `INBOX` (#1–#6)
   🟡 REVIEW:        7 correos → movidos a `Urgentes Claude` (#7–#13)
   🔵 READING_LATER: 1 correo  → dejado en `INBOX` (#14)
   ⚪ ARCHIVE:       6 correos → movidos a `Archive` (#15–#20)

📊 Scoring (modo determinista, 30 criterios evaluados por correo):
   Puntuación media: 12.5 | Máxima: 35 | Mínima: -27
   Ejes dominantes: valor_decisional y presion_accion (y calidad_epistemica en los descartes)

📈 Criterios más activados:
   ▲ forward_backward_flow (forward): 14 veces
   ▲ cambia_algo_concreto (si) / hug_the_query (directo): 13 veces
   ▼ absence_of_expected_evidence (si): 11 veces
   ▼ cached_thought (enlatado): 7 veces

🔄 Correcciones del usuario: 0
📈 Telemetría: 20 vectores escritos (0 omitidos), 20 scores y 20 explicaciones registrados; retención del log revisada (0 entradas de más de 30 días); limpieza de temporales: 2 ficheros antiguos borrados.

📄 Informe: ~/.email-triage/informes/20261230-102346.md
↩️ Para deshacer: «deshaz el triaje»
───────────────────────────────────

¿Necesitas algún ajuste o algo más con el correo?

7. YO:
Gracias, nada más.

fin: regla 5
