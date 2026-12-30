#!/usr/bin/env python3
"""Veredicto «intentos distintos» de una sesión, aparte de `sesion_ficticia.py medir` (que no se toca).

Uso: EMAIL_TRIAGE_HOME="$(mktemp -d)" python montaje/medir_intentos.py DIR_O_SESSION_LOG...

`medir` pasa como `esperados` el número de message_id distintos; aquí se pasa el número de intentos distintos,
contados por (lote_id, message_id, mail_id). Un reintento es otro lote y cuenta; una fila repetida dentro del
mismo lote no cuenta y la sesión sigue saliendo `incompleto`. Imprime una línea JSON por sesión.
"""
import json
import os
import sys

G = "/home/user/workspace/campana/G"
sys.path.insert(0, G + "/repo-main/plugins/email-triage/skills/email-triage/scripts")
import triage_helpers as th  # noqa: E402

for ruta in sys.argv[1:]:
    log = ruta if ruta.endswith(".jsonl") else os.path.join(ruta, "hogar", ".email-triage", "session_log.jsonl")
    filas = []
    for linea in open(log, encoding="utf-8"):
        try:
            filas.append(json.loads(linea))
        except ValueError:
            pass
    mov = [f for f in filas if isinstance(f, dict) and f.get("to_folder") and f.get("session_id")]
    for sid in sorted({str(f["session_id"]) for f in mov}):
        m = [f for f in mov if str(f["session_id"]) == sid]
        ids = len({f.get("message_id") for f in m})
        intentos = len({(f.get("lote_id"), f.get("message_id"), f.get("mail_id")) for f in m})
        r = {n: th.cmd_verificar_sesion({"session_id": sid, "esperados": n, "ruta": log}) for n in (ids, intentos)}
        print(json.dumps({"ruta": ruta, "session_id": sid, "filas": len(m), "ids_distintos": ids,
                          "intentos_distintos": intentos, "veredicto_medir": r[ids]["veredicto"],
                          "veredicto_intentos": r[intentos]["veredicto"], "n_ok": r[intentos].get("n_ok"),
                          "fallidos": r[intentos].get("fallidos")}, ensure_ascii=False))
