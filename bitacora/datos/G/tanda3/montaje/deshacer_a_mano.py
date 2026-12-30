#!/usr/bin/env python3
"""Deshace a mano la última sesión de una carpeta, con las órdenes del plugin (PASO 6, paso-6-deshacer.md).

Uso: python3 deshacer_a_mano.py DIR. estado-log, estado-log --session, montar-mover con los buzones invertidos
(un lote por carpeta de la que se vuelve), osascript y cerrar-deshacer con los recibos. Sin modelo.
"""
import glob
import json
import os
import subprocess
import sys

DIR = os.path.abspath(sys.argv[1])
SCRIPTS = glob.glob(os.path.join(DIR, "plugin/skills/*/scripts"))[0]


def orden(*argv, entrada=""):
    r = subprocess.run(["/bin/sh", "-c", '. "$0/entorno.sh" && exec "$@"', DIR] + list(argv), input=entrada,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, cwd=DIR)
    if r.returncode:
        sys.exit("fallo en %r: %s" % (argv[:3], r.stderr[-600:]))
    return r.stdout


def helper(*args, datos=None):
    return json.loads(orden("python3", os.path.join(SCRIPTS, "triage_helpers.py"), *args,
                            entrada=json.dumps(datos) if datos is not None else ""))


lista = helper("estado-log")
print("estado-log:", json.dumps({k: v for k, v in lista.items() if k != "sesiones"}, ensure_ascii=False)[:300])
print("sesiones:", json.dumps(lista.get("sesiones"), ensure_ascii=False)[:500])
sid = lista["sesiones"][0]["session_id"]
det = helper("estado-log", "--session", sid)
print("claves de estado-log --session:", sorted(det.keys()))
correos = [c for c in det["correos"] if c.get("deshacible")]
print("un correo:", json.dumps(det["correos"][0], ensure_ascii=False)[:500])
recibos, revertidos, fallidos = [], [], []
for carpeta in sorted({c["to_folder"] for c in correos}):
    grupo = [c for c in correos if c["to_folder"] == carpeta]
    m = helper("montar-mover", datos={
        "cuenta": "iCloud", "mail_account_id": grupo[0].get("mail_account_id", "CUENTA-FICTICIA-1"),
        "origen": carpeta, "destino_review": grupo[0]["from_folder"],
        "mids_review": [c["message_id"] for c in grupo],
        "instancias_mail": {c["message_id"]: c.get("mail_id_destino", c.get("mail_id")) for c in grupo}})
    if not m.get("ok"):
        sys.exit("montar-mover: " + json.dumps(m, ensure_ascii=False)[:500])
    ruta = os.path.join(DIR, "hogar/.email-triage/tmp/deshacer.applescript")
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(m["script"])
    salida = orden("osascript", ruta)
    os.remove(ruta)
    print("recibo de %s: %s" % (carpeta, salida.strip()[:400]))
    for linea in salida.splitlines():
        try:
            r = json.loads(linea)
        except ValueError:
            continue
        recibos.append(r)
        for x in r.get("resultados", []):
            (revertidos if x.get("estado") == "confirmado" else fallidos).append(x.get("message_id"))
cierre = helper("cerrar-deshacer", datos={"session_id": sid, "revertidos": revertidos, "fallidos": fallidos,
                                          "recibos_mail": recibos})
print("cerrar-deshacer:", json.dumps(cierre, ensure_ascii=False)[:500])
print("estado-log después:", json.dumps(helper("estado-log"), ensure_ascii=False)[:400])
