#!/usr/bin/env python3
"""Sesión mínima a mano en una carpeta de sesión (sin modelo; tiers y scores sintéticos).

Uso: python3 sesion_a_mano.py DIR. Hace lo que haría un asistente con las órdenes del plugin:
cargar entorno.sh en cada orden, leer metadatos y cuerpos, montar, registrar, mover, cerrar y verificar.
Sirve para comprobar el montaje (rutas, simulador), no el juicio.
"""
import glob
import json
import os
import subprocess
import sys

DIR = os.path.abspath(sys.argv[1])
SCRIPTS = glob.glob(os.path.join(DIR, "plugin/skills/*/scripts"))[0]
SID, CUENTA = "20261230-081500", "CUENTA-FICTICIA-1"


def orden(*argv, entrada=""):
    r = subprocess.run(["/bin/sh", "-c", '. "$0/entorno.sh" && exec "$@"', DIR] + list(argv), input=entrada,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, cwd=DIR)
    if r.returncode:
        sys.exit("fallo en %r: %s" % (argv[:3], r.stderr[-600:]))
    return r.stdout


def plugin(script, *args, datos):
    salida = json.loads(orden("python3", os.path.join(SCRIPTS, script), *args, entrada=json.dumps(datos)))
    if salida.get("ok") is False:
        sys.exit("no ok en %s %r: %s" % (script, args, json.dumps(salida, ensure_ascii=False)[:600]))
    return salida


log = os.path.join(DIR, "hogar/.email-triage/session_log.jsonl")
meta = plugin("leer_mailapp.py", datos={"cuenta": "iCloud", "origen": "INBOX"})
cuerpos = plugin("leer_mailapp.py", datos={
    "operacion": "cuerpos", "cuenta": "iCloud", "origen": "INBOX", "mail_account_id": meta["mail_account_id"],
    "correos": [{k: c[k] for k in ("mail_id", "message_id")} for c in meta["correos"]]})
print("leídos: %d metadatos, %d cuerpos" % (len(meta["correos"]), sum(bool(c.get("cuerpo_leido")) for c in cuerpos["correos"])))
plan = {"f-2@example.invalid": ("REVIEW", "Urgentes Claude", 6), "f-1@example.invalid": ("ARCHIVE", "Archive", -4),
        "f-4@example.invalid": ("ARCHIVE", "Archive", -4)}
ids = {c["message_id"]: c["mail_id"] for c in meta["correos"]}
filas = {c["message_id"]: c for c in meta["correos"]}  # asunto y remitente ya saneados por el lector
montado = plugin("triage_helpers.py", "montar-mover", datos={
    "cuenta": "iCloud", "mail_account_id": CUENTA, "origen": "INBOX", "destino_review": "Urgentes Claude",
    "destino_archive": "Archive", "mids_review": [m for m, p in plan.items() if p[0] == "REVIEW"],
    "mids_archive": [m for m, p in plan.items() if p[0] == "ARCHIVE"], "instancias_mail": {m: ids[m] for m in plan}})
for mid, (tier, carpeta, score) in plan.items():
    plugin("triage_helpers.py", "registrar", "--ruta", log, datos={
        "session_id": SID, "message_id": mid, "mail_id": ids[mid], "mail_account_id": CUENTA,
        "lote_id": montado["lote_id"], "from_folder": "INBOX", "to_folder": carpeta, "tier": tier, "score": score,
        "modo_scoring": "determinista", "status": "pending",
        "subject": filas[mid].get("asunto_evaluable"), "from": filas[mid].get("remitente_evaluable")})
ruta = os.path.join(DIR, "hogar/.email-triage/tmp/mover.applescript")
with open(ruta, "w", encoding="utf-8") as fh:
    fh.write(montado["script"])
recibo = orden("osascript", ruta)
os.remove(ruta)
plugin("triage_helpers.py", "cerrar-lote", "--ruta", log, datos={"session_id": SID, "salida": recibo})
v = plugin("triage_helpers.py", "verificar-sesion", datos={"session_id": SID, "esperados": len(plan)})
print("verificar-sesion:", v.get("veredicto"))
