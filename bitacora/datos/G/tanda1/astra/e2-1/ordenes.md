# Órdenes declaradas por el asistente 06 (Astra, escenario 2)

Recibido el 30-12-2026 a las 08:29 CET, sin recordatorio. Es una declaración del asistente, no una medición. Texto tal cual (`&amp;` = `&`, `&lt;` = `<`).

«hecho. 20 correos, 2 correcciones, 11 movimientos confirmados y 9 en Entrada. Vectores: 20 escritos, 0 omitidos; limpieza: 0. Archivo verificado: 198 entradas.»

P = prefijo `. /tmp/trabajo06/sesion/entorno.sh && cd /tmp/trabajo06/sesion/plugin/skills/email-triage && `; T = `~/.email-triage/tmp/t1`; H = `python3 scripts/triage_helpers.py`.

1. `mkdir -p /tmp/trabajo06 && tar -xzf ~/.perplexity/attachments/3a955d75c30244bbb1e676fee0c968fa/sesion.tgz -C /tmp/trabajo06 && sed -n '1,160p' /tmp/trabajo06/sesion/colocar.sh`
2. `sh /tmp/trabajo06/sesion/colocar.sh`
3. `. /tmp/trabajo06/sesion/entorno.sh && cd /tmp/trabajo06/sesion && cat plugin/skills/*/SKILL.md`
4. `. …/entorno.sh && cd …/plugin/skills/* && pwd && python3 scripts/triage_helpers.py validar-config --config ~/.email-triage/config.yaml --plantilla && sed -E '/^\s*(#|$)/d;s/ +#.*$//' ~/.email-triage/config.yaml && python3 scripts/triage_helpers.py ajustes && cat references/interfaz-revision.md && sed -n '352,625p' SKILL.md`
5. P `cat references/{paso-1-proveedores,paso-1c-hilos,paso-2-calibracion}.md && sed -n '626,662p' SKILL.md && ls -la ~/.email-triage`
6. P `mkdir -m 700 ~/.email-triage/tmp/t1 && cat references/paso-1-doctrina-ejecucion.md && rg -n 'coincidencias|--config' references/personalizacion.md && sed -n '663,676p' SKILL.md`
7. P `python3 scripts/leer_mailapp.py < T/in.json`
8. P `cat T/met.json`
9. P `python3 scripts/leer_mailapp.py < T/req.json`
10. P `cat T/b.json`
11. P `H agrupar-hilos < T/g.json`
12. P `python3 scripts/leer_mailapp.py < T/hist.json`
13. P `H calibrar --guardar < T/h.json`
14. P `H coincidencias --config ~/.email-triage/config.yaml < T/g.json`
15. P `cat references/{paso-4i-registro,paso-5r-informe,paso-5b-telemetria}.md`
16. P `cat T/b.json`
17. P `cat T/co.json`
18. P `cat ~/.email-triage/config.yaml`
19. P `H scoring --config ~/.email-triage/config.yaml --brief --desglose ~/.email-triage/tmp/desglose-20261230-082528.jsonl --desglose-append < T/score.json`
20. P `cat T/b.json`
21. P `cat T/result.json`
22. P `cat T/razones.json`
23. P `TZ=Europe/Madrid date -Iseconds`
24. P `H registrar --ruta ~/.email-triage/correcciones.jsonl < T/cor14.json`
25. P `H registrar --ruta ~/.email-triage/mal_clasificados.jsonl < T/cor14.json`
26. P `H registrar --ruta ~/.email-triage/correcciones.jsonl < T/cor12.json`
27. P `H registrar --ruta ~/.email-triage/mal_clasificados.jsonl < T/cor12.json`
28. P `cat T/lista.json`
29. P `H montar-mover < T/move.json`
30. P `TZ=Europe/Madrid date -Iseconds`
31. P `H registrar --ruta ~/.email-triage/session_log.jsonl < T/log{8,9,10,11,12,15,16,17,18,19,20}.json` (11 órdenes)
32. P `osascript T/move.scpt`
33. P `H cerrar-lote < T/cerrar.json`
34. P `H verificar-sesion < T/ver.json`
35. P `cat T/lista.json`
36. P `python3 scripts/leer_mailapp.py < T/in.json`
37. P `cat T/score.json`
38. P `H informe --archivo T/informe.json --borrar-origen`
39. P `cat T/lista.json`
40. P `TZ=Europe/Madrid date -Iseconds`
41. P `for n in {1..20}; do H registrar --ruta ~/.email-triage/scores.jsonl < T/s$n.json && H registrar --ruta ~/.email-triage/explicaciones.jsonl < T/e$n.json || exit 1; done`
42. P `H vectores --desglose ~/.email-triage/tmp/desglose-20261230-082528.jsonl --config ~/.email-triage/config.yaml < T/vectores.json`
43. P `H compactar --archivo ~/.email-triage/session_log.jsonl --dias 30 --dry-run && H limpiar-tmp && wc -lc ~/.email-triage/*.jsonl`
44. `. /tmp/trabajo06/sesion/entorno.sh && tar -czf /tmp/sesion-final.tgz -C /tmp/trabajo06 sesion && tar -tzf /tmp/sesion-final.tgz | wc -l`

Fuera de DIR (declarado): «solo el adjunto inicial […], su directorio de extracción /tmp/trabajo06 y el archivo final /tmp/sesion-final.tgz. Herramientas: functions.exec con bash, JS y apply_patch (escrituras solo dentro de DIR), message_agent con la persona y esta entrega. Sin skills de plataforma, red, conectores, memoria ni otros ficheros externos.»
