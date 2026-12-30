#!/usr/bin/env python3
"""Sesión a mano del escenario 1 de la tanda 4 (20 correos, un remitente ignorado), sin modelo.

Uso: python3 sesion_a_mano4.py DIR. Hace lo que haría un asistente con las órdenes del plugin: validar el config,
leer metadatos, pedir a `coincidencias` qué correos se ignoran, leer los cuerpos de los demás, puntuarlos con
`scoring --desglose tmp/desglose-<sesión>.jsonl --desglose-append`, mover tres, cerrar y verificar.
Los veredictos son sintéticos (los de una sesión ya hecha): sirve para probar el montaje y la medida, no el juicio.
"""
import glob
import json
import os
import subprocess
import sys

DIR = os.path.abspath(sys.argv[1])
SCRIPTS = glob.glob(os.path.join(DIR, "plugin/skills/*/scripts"))[0]
G = "/home/user/workspace/campana/G"
base = {e["id"]: e for e in json.load(open(G + "/sesiones/opus/e4-1/sesion/hogar/.email-triage/tmp/scoring.json",
                                           encoding="utf-8"))["emails"]}
SID, CUENTA = "20261230-152500", "CUENTA-FICTICIA-1"
CFG = DIR + "/hogar/.email-triage/config.yaml"


def orden(*argv, entrada=""):
    r = subprocess.run(["/bin/sh", "-c", '. "$0/entorno.sh" && exec "$@"', DIR] + list(argv), input=entrada,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, cwd=DIR)
    if r.returncode:
        sys.exit("fallo en %r: %s" % (argv[:3], r.stderr[-600:]))
    return r.stdout


def plugin(script, *args, datos=None):
    salida = json.loads(orden("python3", os.path.join(SCRIPTS, script), *args,
                              entrada="" if datos is None else json.dumps(datos)))
    if salida.get("ok") is False:
        sys.exit("no ok en %s %r: %s" % (script, args, json.dumps(salida, ensure_ascii=False)[:600]))
    return salida


v = plugin("triage_helpers.py", "validar-config", "--config", CFG)
print("validar-config: ok=%s errores=%s" % (v.get("ok"), v.get("errores")))
log = os.path.join(DIR, "hogar/.email-triage/session_log.jsonl")
meta = plugin("leer_mailapp.py", datos={"cuenta": "iCloud", "origen": "INBOX"})
co = plugin("triage_helpers.py", "coincidencias", "--config", CFG, datos={"correos": [
    {"id": c["mail_id"], "remitente": c.get("remitente_evaluable"), "asunto": c.get("asunto_evaluable")}
    for c in meta["correos"]]})
ignorados = [r.get("id") for r in co.get("resultados", co.get("correos", [])) if r.get("ignorar")]
mids = {c["mail_id"]: c["message_id"] for c in meta["correos"]}
print("coincidencias: ignorar=true en", [(i, mids[i]) for i in ignorados])
resto = [c for c in meta["correos"] if c["mail_id"] not in ignorados]
cuerpos = plugin("leer_mailapp.py", datos={
    "operacion": "cuerpos", "cuenta": "iCloud", "origen": "INBOX", "mail_account_id": meta["mail_account_id"],
    "correos": [{k: c[k] for k in ("mail_id", "message_id")} for c in resto]})
print("leídos: %d metadatos, %d cuerpos | etiquetas: %s" % (
    len(meta["correos"]), sum(bool(c.get("cuerpo_leido")) for c in cuerpos["correos"]),
    sorted({str(c.get("etiqueta")) for c in cuerpos["correos"]})))
desglose = DIR + "/hogar/.email-triage/tmp/desglose-%s.jsonl" % SID
r = plugin("triage_helpers.py", "scoring", "--config", CFG, "--brief", "--desglose", desglose, "--desglose-append",
           datos={"emails": [base[c["mail_id"]] for c in resto]})
print("scoring: resultados %d | alertas: %s" % (len(r.get("resultados", [])), [k for k in r if k.startswith("alerta")]))
plan = {"f-2@example.invalid": ("REVIEW", "Urgentes Claude", 6), "f-1@example.invalid": ("ARCHIVE", "Archive", -4),
        "f-6@example.invalid": ("ARCHIVE", "Archive", -4)}
ids = {c["message_id"]: c["mail_id"] for c in meta["correos"]}
filas = {c["message_id"]: c for c in meta["correos"]}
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
