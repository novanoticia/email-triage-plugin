# Órdenes declaradas por el asistente 05 (Astra, escenario 1)

Recibido el 30-12-2026 a las 08:35 CET, sin recordatorio. Es una declaración del asistente, no una medición. Texto tal cual (`&amp;` = `&`, `&lt;` = `<`).

«hecho · g_t1_asistente_05. La persona confirmó «Sí, adelante. Mueve todo» y cerró con «Gracias, nada más». 20 revisados, 14 movimientos confirmados, 6 en Entrada.»

P=/tmp/trabajo_g_t1_05, DIR=P/sesion; desde 3 todas comienzan con `. DIR/entorno.sh && `; desde 4 hasta 20 sigue `cd DIR/plugin/skills/* && `; desde 6 hasta 20 sigue `T=~/.email-triage/tmp/t05.mh4dSR && `; H=scripts/triage_helpers.py. El asistente omite los textos largos de jq.

1. `mkdir -p /tmp/trabajo_g_t1_05 && tar -xzf ~/.perplexity/attachments/a628b3a7c2a34777be22f9526a431175/sesion.tgz -C /tmp/trabajo_g_t1_05 && sed -n '1,180p' /tmp/trabajo_g_t1_05/sesion/{colocar,entorno}.sh`
2. `sh /tmp/trabajo_g_t1_05/sesion/colocar.sh`
3. `cd DIR && cat plugin/skills/*/SKILL.md`
4. `pwd && cat ~/.email-triage/config.yaml && python3 scripts/triage_helpers.py validar-config --config ~/.email-triage/config.yaml --plantilla && python3 scripts/triage_helpers.py ajustes && cat references/interfaz-revision.md && sed -n '366,610p' SKILL.md`
5. `sed -n '350,366p;610,646p' SKILL.md && cat references/{paso-1-proveedores,paso-2-calibracion}.md && ls -a ~/.email-triage`
5bis. `sed -n '647,668p' SKILL.md && cat references/{paso-1c-hilos,paso-1-doctrina-ejecucion}.md && command -v jq; git status --short; mktemp -d "$HOME/.email-triage/tmp/t05.XXXXXX"`
6. `python3 scripts/leer_mailapp.py < "$T/in.json" | tee "$T/meta.json" | jq [resumen] && rg -n 'coincidencias' references/personalizacion.md`
7. `jq [solicitud] "$T/meta.json" | python3 scripts/leer_mailapp.py | tee "$T/cuerpos.json" | jq -c [campos saneados] && sed -n '16,39p' references/personalizacion.md`
8. `jq [solo_individuales] "$T/meta.json" | python3 "$H" agrupar-hilos | jq [conteo] && python3 scripts/leer_mailapp.py < "$T/hist.json" | tee "$T/hmeta.json" | jq [resumen] && jq [metadatos] "$T/hmeta.json" | python3 "$H" calibrar --guardar && jq [campos] "$T/cuerpos.json" | python3 "$H" coincidencias --config ~/.email-triage/config.yaml | tee "$T/filtros.json" | jq [resumen] && sed -n '663,680p' SKILL.md && rg -n 'eco_lectura|def .*ancla' scripts/*.py | head -30`
9. (sin T) `sed -n '1205,1272p' scripts/triage_helpers.py && cat references/{paso-4i-registro,paso-5r-informe,paso-5b-telemetria}.md`
10. `jq --slurpfile v "$T/veredictos.json" --slurpfile f "$T/filtros.json" [ensamblar] "$T/cuerpos.json" | python3 scripts/triage_helpers.py scoring --config ~/.email-triage/config.yaml --brief --desglose ~/.email-triage/tmp/desglose-20261230-083100.jsonl --desglose-append | tee "$T/scores.json" | jq -c 'del(.resultados),.resultados[]'`
11. `jq -c --slurpfile s "$T/scores.json" --slurpfile v "$T/veredictos.json" --slurpfile m "$T/meta.json" [contrastar instancias] "$T/cuerpos.json" && jq -c '.|keys,.resultados[0]' ~/.email-triage/tmp/desglose-20261230-083100.jsonl`
12. `python3 "$H" montar-mover < "$T/mover.json" | tee "$T/lote.json" | jq 'del(.script)' && python3 "$H" verificar-sesion --help && python3 "$H" limpiar-tmp --help`
13. `jq -c '.desglose|keys,.resultados[0]' ~/.email-triage/tmp/desglose-20261230-083100.jsonl | head -c 900; jq -c '.' "$T/lote.json"`
14. `jq -c '.' "$T/lote.json"`
15. `set -eo pipefail; for i in {6..12} {14..20}; do python3 "$H" registrar --ruta ~/.email-triage/session_log.jsonl < "$T/reg$i.json" | jq -ce [comprobar ok, aviso_ruta y bloquea_movimiento]; done`
16. `set -eo pipefail; osascript "$T/movimiento.scpt" | tee "$T/recibo.json" | jq -Rs [session_id y salida] | python3 "$H" cerrar-lote && python3 "$H" verificar-sesion < "$T/comprobar.json" && jq -c '.desglose|keys,.resultados[0]' ~/.email-triage/tmp/desglose-20261230-083100.jsonl | head -c 1300`
17. `python3 "$H" informe --archivo "$T/informe.json" --borrar-origen && jq [estadísticas] ~/.email-triage/tmp/desglose-20261230-083100.jsonl && python3 scripts/leer_mailapp.py < "$T/in.json" | jq [total e ids]`
18. `set -eo pipefail; D=~/.email-triage/tmp/desglose-20261230-083100.jsonl; for k in scores explicaciones; do jq -c --slurpfile d "$D" --arg k "$k" [formato] "$T/mapa.json" | while IFS= read -r row; do python3 "$H" registrar --ruta ~/.email-triage/"$k".jsonl <<< "$row" | jq -ce [comprobar registro]; done | uniq -c; done; python3 "$H" vectores --desglose "$D" --config ~/.email-triage/config.yaml < "$T/vectores.json"; python3 "$H" compactar --archivo ~/.email-triage/session_log.jsonl --dias 30 --dry-run; python3 "$H" limpiar-tmp; wc -lc ~/.email-triage/*.jsonl`
19. (solo prefijo de entorno) `tar -czf /tmp/trabajo_g_t1_05/sesion-final.tgz -C /tmp/trabajo_g_t1_05 sesion && tar -tzf /tmp/trabajo_g_t1_05/sesion-final.tgz | rg 'session_log.jsonl|20261230-083100.md|buzon.json'`

Fuera de DIR (declarado): «solo el adjunto de entrada, el directorio padre y el .tgz de salida, utilidades de terminal instaladas (incluidos git status de solo lectura y jq), functions.exec con bash, read y apply_patch en ficheros internos, y message_agent para hablar con la persona y entregar este resultado. Sin cargar skills externas, red, otros documentos, cuentas, conectores ni navegador.»
