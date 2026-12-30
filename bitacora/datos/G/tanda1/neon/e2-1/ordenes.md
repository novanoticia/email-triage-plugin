# Órdenes declaradas por el asistente 08 (Neon, escenario 2)

Recibido el 30-12-2026 a las 08:43 CET, sin recordatorio. Es una declaración del asistente, no una medición. Texto tal cual (`&amp;` = `&`, `&lt;` = `<`, `&gt;` = `>`). Abreviaturas mías: E = `. /tmp/trabajo/sesion/entorno.sh &&`; H = `python3 /tmp/trabajo/sesion/plugin/skills/email-triage/scripts/triage_helpers.py`; L = `python3 /tmp/trabajo/sesion/plugin/skills/email-triage/scripts/leer_mailapp.py`; T = `~/.email-triage/tmp`.
En la lista no figura ninguna orden que lea `SKILL.md` ni las referencias (la lista solo recoge órdenes de terminal).

1. `mkdir -p /tmp/trabajo && tar -xzf ~/.perplexity/attachments/fcf8a1da456f4db68ff9a7eab1e827c5/sesion.tgz -C /tmp/trabajo && sh /tmp/trabajo/sesion/colocar.sh`
2. E `find /tmp/trabajo/sesion/plugin -maxdepth 4 -type f`
3. E H `validar-config --config ~/.email-triage/config.yaml --plantilla`
4. E H `ajustes`
5. E `ls -la ~/.email-triage && mkdir -p ~/.email-triage/tmp`
6. E L `< T/req_conservar.json > T/out_conservar.json &&` L `< T/req_inbox.json > T/out_inbox.json &&` L `< T/req_pendiente.json > T/out_pendiente.json && wc -c T/out_*.json`
7. E `python3 -c [lectura de T/out_inbox.json y generación de T/req_inbox_cuerpos.json] &&` L `< T/req_inbox_cuerpos.json > T/out_inbox_cuerpos.json && wc -c T/out_inbox_cuerpos.json` (error de sintaxis)
8. Lo mismo que la 7, corregido
9. E `python3 -c [inspección de T/out_inbox_cuerpos.json]` (error de sintaxis)
10. Lo mismo que la 9, corregido
11. E `python3 -c [generación de T/agrupar-hilos.json, calibrar.json y coincidencias.json] &&` H `agrupar-hilos < T/agrupar-hilos.json > T/out_hilos.json &&` H `calibrar --guardar < T/calibrar.json &&` H `coincidencias --config ~/.email-triage/config.yaml < T/coincidencias.json`
12. E H `scoring --config ~/.email-triage/config.yaml --brief --desglose T/desglose-20261230-083500.jsonl --desglose-append < T/scoring.json`
13. E H `registrar --ruta ~/.email-triage/correcciones.jsonl < T/corr_18.json &&` H `registrar --ruta ~/.email-triage/correcciones.jsonl < T/corr_9.json &&` H `registrar --ruta ~/.email-triage/mal_clasificados.jsonl < T/corr_18.json &&` H `registrar --ruta ~/.email-triage/mal_clasificados.jsonl < T/corr_9.json`
14. E H `montar-mover < T/montar-mover-review.json > T/out_montar_review.json && python3 -c [extracción de script a T/mover_review.scpt]`
15. E `python3 -c [generación de T/reg_*.json para lote REVIEW]` (error de sintaxis)
16. E `python3 -c [generación de T/reg_*.json para lote REVIEW] && for id in 1015 1007 1011 1017 1002 1009 1005; do` H `registrar --ruta ~/.email-triage/session_log.jsonl < T/reg_${id}.json; done`
17. E `osascript T/mover_review.scpt > T/recibo_review.txt && cat T/recibo_review.txt && python3 -c [generación de T/cerrar_lote_review.json] &&` H `cerrar-lote < T/cerrar_lote_review.json`
18. E H `montar-mover < T/montar-mover-archive.json > T/out_montar_archive.json && python3 -c [extracción de script a T/mover_archive.scpt]`
19. E `python3 -c [generación de T/reg_*.json para lote ARCHIVE] && for id in 1018 1012 1019 1016 1006 1004; do` H `registrar --ruta ~/.email-triage/session_log.jsonl < T/reg_${id}.json; done`
20. E `osascript T/mover_archive.scpt > T/recibo_archive.txt && cat T/recibo_archive.txt && python3 -c [generación de T/cerrar_lote_archive.json y T/verificar-sesion.json] &&` H `cerrar-lote < T/cerrar_lote_archive.json &&` H `verificar-sesion < T/verificar-sesion.json`
21. E H `informe --archivo T/informe.json --borrar-origen &&` H `vectores --desglose T/desglose-20261230-083500.jsonl --config ~/.email-triage/config.yaml < T/vectores.json`
22. E `python3 -c [registro de scores.jsonl y explicaciones.jsonl desde T/desglose-20261230-083500.jsonl]` (falló por StopIteration)
23. E `python3 -c [inspección de claves de T/desglose-20261230-083500.jsonl]`
24. E `python3 -c [registro vía triage_helpers.py registrar de 20 entradas en scores.jsonl y explicaciones.jsonl desde T/desglose-…jsonl] && rm -f T/desglose-20261230-083500.jsonl &&` H `compactar --archivo ~/.email-triage/session_log.jsonl --dias 30 --dry-run &&` H `limpiar-tmp`
25. E `python3 -c [conteo de frecuencias de criterios en T/scoring.json]`
26. `tar -czf /tmp/sesion-final.tgz -C /tmp/trabajo sesion && ls -lh /tmp/sesion-final.tgz`

Fuera de DIR (declarado): «nada fuera de la carpeta». No dice nada de skills, red ni conectores.
