<!-- Nuevo en v3.22.14: bloque condicional (solo con `scoring.bloques: true`).
El SKILL.md deja un stub con la condición de entrada y la regla que rige
aunque no se lea esto. -->

**Evaluación por bloques** (opt-in, `scoring.bloques: true`)

Por qué: en 8 de 10 sesiones reales con 30 criterios, evaluar unas 50
unidades de una vez y puntuarlas juntas dejó huella de plantilla. Con bloques,
cada paso es corto y las huellas se miden sobre toda la sesión.

1. En el PASO 1 lee **solo los metadatos**, sin cuerpos (v3.28.22; prueba
   real 2026-11-29: con los 401 cuerpos leídos de entrada, se evaluaron
   todos antes de puntuar el primer bloque). El PASO 1.C agrupa los hilos
   con metadatos. Después reparte las unidades (un hilo es una unidad) en el
   orden en que vas a evaluarlas:
   `echo '{"ids": ["u1", "u2", ...]}' | python3 triage_helpers.py planificar-bloques`.
   Devuelve `bloques` equilibrados de como mucho `tamano_bloque`.
2. Lee los cuerpos **solo de los correos del bloque 1**: en Mail.app,
   `leer_mailapp.py` con `operacion: "cuerpos"` y solo esas filas; en
   Gmail, solo esos mensajes. Evalúalo criterio a criterio y puntúalo con
   `scoring --brief --desglose ~/.email-triage/desgloses/<session_id>.jsonl
   --desglose-append` (también en simulación).
3. Solo entonces lee los cuerpos del bloque 2, y así hasta el último. Puedes
   repuntuar un correo de un bloque anterior: cuenta su última pasada.
4. `scoring` rechaza (`ok: false`) un lote mayor que `tamano_bloque` o una
   llamada sin el desglose acumulado, y no escribe nada. Sigue el plan; no
   lo esquives puntuando de cabeza.
5. Las huellas de cada respuesta miden la sesión entera
   (`huellas_acumuladas`), y también los veredictos idénticos. Si
   `plantilla_cercana` o un grupo de `alerta_plantilla` traen `ids_previos`,
   aplica la regla de las plantillas del PASO 4: esos correos de bloques
   anteriores también frenan.
6. Si el lector devuelve `aviso_bloques`, pediste más cuerpos que
   `tamano_bloque` en una llamada. Si no se debe a los hilos del bloque en
   curso, leíste de más: dilo en el informe.

Que vayas bloque a bloque no prueba que leas con cuidado: lo vigilan las
huellas acumuladas, no el orden.
