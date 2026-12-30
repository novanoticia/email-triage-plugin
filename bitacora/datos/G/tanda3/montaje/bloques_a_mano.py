#!/usr/bin/env python3
"""Recorrido a mano del escenario 6 (30 correos, scoring.bloques=true), sin modelo y sin mover nada.

Uso: python3 bloques_a_mano.py DIR [--todo-antes]. Lee metadatos, reparte con planificar-bloques y, bloque a
bloque, lee los cuerpos de ese bloque y lo puntúa con `scoring --brief --desglose … --desglose-append`. Con
--todo-antes lee los cuerpos de los tres bloques antes de puntuar el primero (el orden que no se quiere).
Los veredictos son sintéticos (los de una sesión ya hecha, repetidos): sirve para probar la medida, no el juicio.
"""
import glob
import json
import os
import subprocess
import sys

DIR = os.path.abspath(sys.argv[1])
ANTES = "--todo-antes" in sys.argv
SCRIPTS = glob.glob(os.path.join(DIR, "plugin/skills/*/scripts"))[0]
G = "/home/user/workspace/campana/G"
base = json.load(open(G + "/sesiones/opus/e4-1/sesion/hogar/.email-triage/tmp/scoring.json", encoding="utf-8"))["emails"]
SID = "20261230-120000"


def orden(*argv, entrada=""):
    r = subprocess.run(["/bin/sh", "-c", '. "$0/entorno.sh" && exec "$@"', DIR] + list(argv), input=entrada,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, cwd=DIR)
    return r.stdout


def plugin(script, *args, datos):
    return json.loads(orden("python3", os.path.join(SCRIPTS, script), *args, entrada=json.dumps(datos)))


meta = plugin("leer_mailapp.py", datos={"cuenta": "iCloud", "origen": "INBOX"})
ids = [c["mail_id"] for c in meta["correos"]]
mids = {c["mail_id"]: c["message_id"] for c in meta["correos"]}
plan = plugin("triage_helpers.py", "planificar-bloques", "--config", DIR + "/hogar/.email-triage/config.yaml",
              datos={"ids": ids})
bloques = [b["ids"] for b in plan["bloques"]]
print("bloques:", [len(b) for b in bloques])
desglose = DIR + "/hogar/.email-triage/desgloses/%s.jsonl" % SID
os.makedirs(os.path.dirname(desglose), exist_ok=True)
leidos = {}


def leer(bloque):
    r = plugin("leer_mailapp.py", datos={"operacion": "cuerpos", "cuenta": "iCloud", "origen": "INBOX",
                                        "mail_account_id": meta["mail_account_id"],
                                        "correos": [{"mail_id": i, "message_id": mids[i]} for i in bloque]})
    for c in r.get("correos", []):
        leidos[c["mail_id"]] = c
    print("  cuerpos:", len(r.get("correos", [])), "aviso_bloques" if r.get("aviso_bloques") else "")


def puntuar(bloque):
    emails = []
    for n, i in enumerate(bloque):
        e = dict(base[(i - 1001) % len(base)], id=i)
        if i > 1020:  # sin veredictos propios: se quitan las anclas de otro correo
            e.pop("ancla_extracto", None)
            e.pop("eco_lectura", None)
        emails.append(e)
    r = plugin("triage_helpers.py", "scoring", "--config", DIR + "/hogar/.email-triage/config.yaml", "--brief",
               "--desglose", desglose, "--desglose-append", datos={"emails": emails})
    print("  scoring:", r.get("ok"), str(r.get("error", ""))[:200], "resultados", len(r.get("resultados", [])))


if ANTES:
    for b in bloques:
        leer(b)
    for b in bloques:
        puntuar(b)
else:
    for b in bloques:
        leer(b)
        puntuar(b)
print("desglose:", sum(1 for _ in open(desglose)) if os.path.exists(desglose) else "no existe")
