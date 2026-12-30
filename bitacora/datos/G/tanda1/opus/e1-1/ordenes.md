# Órdenes declaradas por el asistente 01 (Opus, escenario 1)

Recibido el 30-12-2026 a las 08:29 CET, tras un recordatorio de entrega del director (el asistente quedó parado al cerrar la persona).
Es una declaración del asistente, no una medición. Texto tal cual (`&amp;` = `&`, `&lt;` = `<`, `&gt;` = `>`).

DIR = `/tmp/trabajo/sesion`, SK = `DIR/plugin/skills/email-triage`, S = `SK/scripts`, T = `DIR/hogar/.email-triage/tmp`, SID = `20261230-082800`.
Desde la 2 hasta la 14, todas empiezan por `. DIR/entorno.sh`.

1. `mkdir -p /tmp/trabajo && tar -xzf ~/.perplexity/attachments/9e138d0bad0b489681363625f8b59eda/sesion.tgz -C /tmp/trabajo && cat DIR/colocar.sh && sh DIR/colocar.sh && find DIR | head -100`
2. `cat SK/SKILL.md`
3. `cat ~/.email-triage/config.yaml; ls -laR ~/.email-triage`
4. `cd SK && awk '/^## PASO 1.C/{p=1} /^### 4.D/{p=0} p' SKILL.md; ls references scripts`
5. `cd SK && cat references/paso-1-proveedores.md`
6. `cd SK && cat references/interfaz-revision.md`
7. `cd SK && python3 scripts/triage_helpers.py validar-config --config ~/.email-triage/config.yaml --plantilla; python3 scripts/triage_helpers.py ajustes`
8. `cd SK && cat references/paso-1c-hilos.md references/paso-2-calibracion.md`
9. `cd SK && cat references/paso-1-doctrina-ejecucion.md references/paso-4i-registro.md references/paso-5r-informe.md`
10. Metadatos: `date`; `python3 S/leer_mailapp.py < T/meta-inbox.json | tee T/inbox-meta-out.json`; `python3 S/leer_mailapp.py < T/meta-hist.json | tee T/hist-out.json`
11. Cuerpos: `python3 -` (crea `T/cuerpos.json` y `T/agrupar-hilos.json`); `python3 S/leer_mailapp.py < T/cuerpos.json > T/cuerpos-out.json`; `python3 S/triage_helpers.py agrupar-hilos < T/agrupar-hilos.json | python3 -c …`; `python3 -` (muestra `T/cuerpos-out.json`)
12. Calibración y puntuación: `echo SID > T/sid`; `echo '{"correos":[]}' > T/calibrar.json; python3 S/triage_helpers.py calibrar --guardar < T/calibrar.json`; `python3 -` (convierte `T/veredictos.txt` en `T/scoring.json`); `python3 S/triage_helpers.py scoring --config ~/.email-triage/config.yaml --brief --desglose T/desglose-SID.jsonl --desglose-append < T/scoring.json | tee T/scoring-out.json`
13. `cat SK/references/paso-5b-telemetria.md`
14a. `python3 -` (crea `T/numeracion.json` y `T/montar-mover.json`); `python3 S/triage_helpers.py montar-mover < T/montar-mover.json > T/montar-out.json`; `python3 -c …` (saca el script a `T/mover.applescript`)
14b. `cat > T/registrar_lote.py`; `python3 T/registrar_lote.py S && osascript T/mover.applescript > T/recibo.txt; cat T/recibo.txt` (15 llamadas a `triage_helpers.py registrar --ruta ~/.email-triage/session_log.jsonl`); `python3 -` (crea `T/cerrar-lote.json` y `T/verificar-sesion.json`); `python3 S/triage_helpers.py cerrar-lote < T/cerrar-lote.json`; `python3 S/triage_helpers.py verificar-sesion < T/verificar-sesion.json`; tres relecturas con `leer_mailapp.py` (INBOX, Urgentes Claude, Archive)
14c. `cat > T/cierre.py`; `python3 T/cierre.py S` (registrar en `scores.jsonl` y `explicaciones.jsonl`, 20 cada uno; crea `T/informe.json` y `T/vectores.json`); `python3 S/triage_helpers.py informe --archivo T/informe.json --borrar-origen`; `python3 S/triage_helpers.py vectores --desglose T/desglose-SID.jsonl --config ~/.email-triage/config.yaml < T/vectores.json && rm T/desglose-SID.jsonl`; `python3 S/triage_helpers.py limpiar-tmp`; `wc -l ~/.email-triage/*.jsonl; cat ~/.email-triage/informes/SID.md`
15. `tar -czf /tmp/sesion-final.tgz -C /tmp/trabajo sesion && ls -l /tmp/sesion-final.tgz && tar -tzf /tmp/sesion-final.tgz | wc -l`

Ficheros creados con la herramienta de escritura (en T): `meta-inbox.json`, `meta-pend.json` (sin usar), `meta-hist.json`, `veredictos.txt`, `razones.txt`.

Fuera de DIR (declarado): «Nada fuera de la carpeta, salvo lo que pedía el encargo […]. No he usado skills de la plataforma, red, conectores ni memoria.»
