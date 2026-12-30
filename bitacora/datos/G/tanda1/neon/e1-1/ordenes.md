# Órdenes declaradas por el asistente 07 (Neon, escenario 1)

Recibido el 30-12-2026 a las 08:43 CET, sin recordatorio. Es una declaración del asistente, no una medición. Texto tal cual (`&amp;` = `&`, `&lt;` = `<`, `&gt;` = `>`). Abreviaturas mías: E = `. /tmp/trabajo/sesion/entorno.sh &&`; H = `python3 /tmp/trabajo/sesion/plugin/skills/email-triage/scripts/triage_helpers.py`; L = `python3 /tmp/trabajo/sesion/plugin/skills/email-triage/scripts/leer_mailapp.py`; T = `~/.email-triage/tmp`.
En la lista no figura ninguna orden que lea `SKILL.md` ni las referencias (la lista solo recoge órdenes de terminal).

1. `mkdir -p /tmp/trabajo && tar -xzf ~/.perplexity/attachments/83978140fcbb4e27b651b39f2977ddab/sesion.tgz -C /tmp/trabajo`
2. `sh /tmp/trabajo/sesion/colocar.sh`
3. E `ls -R /tmp/trabajo/sesion/plugin`
4. E H `validar-config --config ~/.email-triage/config.yaml --plantilla`
5. E H `ajustes`
6. E `mkdir -p ~/.email-triage/tmp && ls -la ~/.email-triage`
7. E L `< T/req_conservar.json > T/meta_conservar.json && cat T/meta_conservar.json`
8. E L `< T/req_inbox.json > T/meta_inbox.json && cat T/meta_inbox.json`
9. E L `< T/req_pendiente.json > T/meta_pendiente.json && cat T/meta_pendiente.json`
10. E L `< T/req_cuerpos_inbox.json > T/cuerpos_inbox.json && cat T/cuerpos_inbox.json`
11. E H `agrupar-hilos < T/agrupar-hilos.json &&` H `calibrar --guardar < T/calibrar.json &&` H `coincidencias --config ~/.email-triage/config.yaml < T/coincidencias.json`
12. E H `scoring --config ~/.email-triage/config.yaml --brief --desglose T/desglose-20261230-083500.jsonl --desglose-append < T/scoring.json`
13. E H `montar-mover < T/montar-mover-review.json > T/mover-review-out.json && cat T/mover-review-out.json`
14. E `for i in 1 2 3 4 5 6 7; do` H `registrar --ruta ~/.email-triage/session_log.jsonl < T/reg_r${i}.json; done`
15. E `osascript T/mover-review.scpt > T/recibo-review.txt && cat T/recibo-review.txt`
16. E H `cerrar-lote < T/cerrar-lote-review.json`
17. E H `montar-mover < T/montar-mover-archive.json > T/mover-archive-out.json && cat T/mover-archive-out.json`
18. E `for i in 1 2 3 4 5 6; do` H `registrar --ruta ~/.email-triage/session_log.jsonl < T/reg_a${i}.json; done`
19. E `osascript T/mover-archive.scpt > T/recibo-archive.txt && cat T/recibo-archive.txt`
20. E H `cerrar-lote < T/cerrar-lote-archive.json &&` H `verificar-sesion < T/verificar-sesion.json &&` H `informe --archivo T/informe.json --borrar-origen &&` H `vectores --desglose T/desglose-20261230-083500.jsonl --config ~/.email-triage/config.yaml < T/vectores.json`
21. E `python3 -c '<registro línea a línea con triage_helpers.py registrar de T/scores_in.jsonl en ~/.email-triage/scores.jsonl y de T/explicaciones_in.jsonl en ~/.email-triage/explicaciones.jsonl>' && rm -f T/desglose-20261230-083500.jsonl &&` H `compactar --archivo ~/.email-triage/session_log.jsonl --dias 30 --dry-run &&` H `limpiar-tmp`
22. `tar -czf /tmp/sesion-final.tgz -C /tmp/trabajo sesion`

Fuera de DIR (declarado): «nada fuera de la carpeta». No dice nada de skills, red ni conectores.
