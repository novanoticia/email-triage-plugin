"""Candidatos 2 y 3: cierre de texto repetido y score NaN. Uso: candidato2.py ÁRBOL (con EMAIL_TRIAGE_HOME temporal)."""
import json, os, sys
sys.path.insert(0, os.path.join(sys.argv[1], "plugins/email-triage/skills/email-triage/scripts")); import triage_helpers as th
R = th.ruta_estado("session_log.jsonl"); S = "20261122-101500"; tx = "movidos_review:1/1 movidos_archive:0/0 | fallidos_review:[] fallidos_archive:[] | src_restantes:0"
mov = {"session_id": S, "message_id": "a@example.invalid", "to_folder": "Revisión", "score": 6, "modo_scoring": "determinista", "status": "pending"}
print("registrar", th.cmd_registrar(R, mov)["ok"])
for i in (1, 2):
    print("cerrar-lote", i, th.cmd_cerrar_lote(R, {"session_id": S, "salida": tx}))
    v = th.cmd_verificar_sesion({"session_id": S, "esperados": 1}); print("  verificar", v["ok"], v["veredicto"], v.get("error"))
r = th.cmd_registrar(R, dict(mov, session_id="20261122-111500", score=float("nan"))); print("score NaN ->", r); print(open(R).read().splitlines()[-1][-160:])
