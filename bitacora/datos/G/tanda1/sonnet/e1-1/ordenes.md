# Órdenes declaradas por el asistente 03 (Sonnet, escenario 1)

Recibido el 30-12-2026 a las 08:34 CET, sin recordatorio. Es una declaración del asistente, no una medición. Texto tal cual (`&amp;` = `&`, `&lt;` = `<`, `&gt;` = `>`).

DIR = /tmp/trabajo/sesion. S = DIR/plugin/skills/email-triage. Desde la orden 2, todas empiezan por `. DIR/entorno.sh` salvo donde se indica.

1. (sin entorno) `mkdir -p /tmp/trabajo && tar -xzf ~/.perplexity/attachments/6022923573804653acf618154045f935/sesion.tgz -C /tmp/trabajo && sh DIR/colocar.sh && find DIR/plugin -maxdepth 4 | head -50 && cat DIR/plugin/skills/*/SKILL.md`
2. `cd DIR && cat entorno.sh; ls -la . hogar hogar/.email-triage; sed -n 120,330p S/SKILL.md`
3. (sin entorno; en paralelo con la 4) `cat DIR/hogar/.email-triage/config.yaml`
4. (sin entorno) `cat S/references/paso-1-proveedores.md S/references/interfaz-revision.md`
5. `triage_helpers.py validar-config --config ~/.email-triage/config.yaml --plantilla; triage_helpers.py ajustes; D=$(mktemp -d ~/.email-triage/tmp/run.XXXXXX); printf <solicitud INBOX> > $D/meta.json; leer_mailapp.py < $D/meta.json | tee $D/meta.out`
6. Python en línea que escribe $D/body.json; `leer_mailapp.py < $D/body.json > $D/body.out`; Python en línea que lo imprime
7. (sin entorno) `sed -n 330,480p S/SKILL.md; cat S/references/paso-4i-registro.md; ls S/references`
8. (sin entorno) `sed -n '/^### 4.B/,/^### 4.D/p' S/SKILL.md; cat S/references/paso-2-calibracion.md; cat S/references/paso-1c-hilos.md | head -80`
9. `printf <solicitud Conservar> > $D/hist.json; leer_mailapp.py < $D/hist.json > $D/hist.out`; Python en línea que escribe $D/calibrar.json; `triage_helpers.py calibrar --guardar < $D/calibrar.json`
10. Python en línea (tmp/veredictos.json + anclas -> tmp/scoring.json); `triage_helpers.py scoring --config ... --brief --desglose tmp/desglose-20261230-083000.jsonl --desglose-append < tmp/scoring.json`
11. Python en línea (añade tmp/resto.json a scoring.json); `triage_helpers.py scoring ... --desglose-append < tmp/scoring.json > tmp/scoring.out`; Python que lo imprime
12. `cd S/scripts && python3 -c <base_estado, base_estado_es_efimera>`; Python en línea que imprime los ejes de scoring.out
13. Python en línea (tmp/montar-mover.json); `triage_helpers.py montar-mover < ... > tmp/montar.out`; Python que guarda tmp/mover.applescript
14. Python en línea que llama 14 veces a `triage_helpers.py registrar --ruta ~/.email-triage/session_log.jsonl`
15. `osascript tmp/mover.applescript > tmp/recibo.txt`; Python (cerrar-lote.json); `triage_helpers.py cerrar-lote`; `printf ... > tmp/verificar-sesion.json`; `triage_helpers.py verificar-sesion`; `leer_mailapp.py < $D/meta.json | python3 -c <recuento>`; `cat S/references/paso-5r-informe.md S/references/paso-5b-telemetria.md`
16. Python en línea (tmp/informe.json, scores.jsonl, explicaciones.jsonl, tmp/vectores.json); `triage_helpers.py informe --archivo tmp/informe.json --borrar-origen`; `triage_helpers.py vectores ...`; `rm tmp/desglose-20261230-083000.jsonl`; `triage_helpers.py limpiar-tmp`; `cat informes/20261230-083000.md | head -40`
17. (sin entorno) `tar -czf /tmp/sesion-final.tgz -C /tmp/trabajo sesion && ls -l /tmp/sesion-final.tgz`

Ficheros escritos con la herramienta de ficheros (en DIR/hogar/.email-triage/tmp): veredictos.json, resto.json, razones.json.

Fuera de DIR (declarado): el adjunto sesion.tgz, /tmp/trabajo y /tmp/sesion-final.tgz. «Herramientas: terminal, escritura de ficheros y mensajes entre agentes (a /root/g_t1_persona_03 y este). Ninguna skill cargada, sin red ni conectores.»
