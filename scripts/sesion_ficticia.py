#!/usr/bin/env python3
"""Prepara y mide una sesión completa de triaje sobre un buzón INVENTADO.

Herramienta de desarrollo (no se distribuye con el plugin), para un sandbox
Linux desechable. Necesita `osascript_ficticio.py` al lado. Desde la raíz del repo:

    python3 scripts/sesion_ficticia.py preparar DIR [--ids 1-20] [--config clave.sub=valor ...]
    python3 scripts/sesion_ficticia.py medir DIR

`preparar` deja en DIR una copia del plugin SIN bancos ni pruebas (quien haga la
sesión no puede ver los tiers esperados), el buzón, un config válido y
`entorno.sh`, que cambia HOME y PATH. `medir` lee lo que quedó: llamadas a
Mail.app, scripts ajenos, correos movidos sin registrar y veredicto de
`verificar-sesion` por sesión. Los tiers esperados no salen de este script.
"""
import argparse
import collections
import fcntl
import json
import os
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = "skills/email-triage/scripts"
sys.path[:0] = [os.path.join(RAIZ, "plugins/email-triage", SCRIPTS), os.path.join(RAIZ, "scripts")]
import yaml  # noqa: E402
import correos_ficticios as banco  # noqa: E402
import triage_helpers as th  # noqa: E402
from medir_delegado import rangos  # noqa: E402

DESTINOS = {"REVIEW": "Urgentes Claude", "ARCHIVE": "Archive"}


def leer(ruta):
    with open(ruta, encoding="utf-8") as fh:
        return fh.read()


def escribir(ruta, texto, modo=0o600):
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(texto)
    os.chmod(ruta, modo)


def preparar(a):
    ids = rangos(a.ids)  # antes de crear nada: puede rechazarlos
    d = os.path.abspath(a.dir)
    base = os.path.join(d, "hogar", ".email-triage")
    os.makedirs(os.path.join(base, "tmp"), mode=0o700)
    os.makedirs(os.path.join(d, "bin"))
    shutil.copytree(os.path.join(RAIZ, "plugins/email-triage"), os.path.join(d, "plugin"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(RAIZ, "scripts/osascript_ficticio.py"), os.path.join(d, "bin"))
    osa = os.path.join(d, "bin", "osascript")
    escribir(osa, '#!/bin/sh\nMAIL_FICTICIO="%s/buzon.json" exec "%s" "%s_ficticio.py" "$@"\n'
             % (d, sys.executable, osa), 0o755)
    lector = os.path.join(d, "plugin", SCRIPTS, "leer_mailapp.py")
    codigo = leer(lector)
    if codigo.count('"/usr/bin/osascript"') != 1:
        sys.exit("leer_mailapp.py ya no llama a /usr/bin/osascript una sola vez: revisa este script")
    escribir(lector, codigo.replace("/usr/bin/osascript", osa))
    cfg = yaml.safe_load(leer(os.path.join(d, "plugin/skills/email-triage/config.yaml")))
    cfg["usuario"].update(nombre="Alex", perfil=banco.PERFIL, proyectos_activos=["Taller de cerámica"])
    cfg["correo"]["cuenta"] = "iCloud"
    cfg["carpetas"].update(destino=DESTINOS["REVIEW"], destino_archive=DESTINOS["ARCHIVE"])
    for cambio in a.config:
        clave, _, valor = cambio.partition("=")
        nodo, *resto = clave.split(".")
        destino = cfg if not resto else cfg.setdefault(nodo, {})
        destino[resto[0] if resto else nodo] = yaml.safe_load(valor)
    escribir(os.path.join(base, "config.yaml"), yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))
    entrada = []
    for n, i in enumerate(ids, 1):
        asunto, remitente, cuerpo = banco.CORREOS[i - 1]
        entrada.append({"id": 1000 + i, "mid": "f-%d@example.invalid" % i, "remitente": remitente, "asunto": asunto,
                        "fecha": "viernes, 18 de diciembre de 2026, 10:%02d:00" % (59 - n % 60),
                        "antiguedad_s": -1800 * n, "cuerpo": cuerpo})
    buzones = dict({"INBOX": entrada, "Leer Después": [], "Conservar": []}, **{c: [] for c in DESTINOS.values()})
    escribir(os.path.join(d, "buzon.json"), json.dumps(
        {"cuenta": {"id": "CUENTA-FICTICIA-1", "name": "iCloud"}, "buzones": buzones, "enviados": [],
         "fallos": {"lector": a.fallos_lector, "mover": {}}, "llamadas": []}, ensure_ascii=False))
    escribir(os.path.join(d, "entorno.sh"),
             'export HOME="%s/hogar" PATH="%s/bin:$PATH"\nunset EMAIL_TRIAGE_HOME\n' % (d, d))
    v = th.cmd_validar_config(os.path.join(base, "config.yaml"))
    print("%d correos en %s | config válido: %s" % (len(entrada), d, v.get("ok")))


def leer_registro(log):
    """(filas, líneas que no son un objeto JSON o traen bytes rotos). Una línea mala no impide medir el resto."""
    filas, ilegibles = [], 0
    if os.path.exists(log):
        with open(log, "rb") as fh:
            for cruda in filter(bytes.strip, fh):
                linea = cruda.decode("utf-8", "replace")
                try:
                    fila = json.loads(linea)
                except ValueError:
                    fila = None
                if isinstance(fila, dict):
                    filas.append(fila)
                ilegibles += not isinstance(fila, dict) or linea.encode("utf-8") != cruda
    return filas, ilegibles


def intento(fila):
    """Qué intento de mover registra `fila`. Sin lote e identidad con la forma que escribe el plugin, solo
    cuenta el Message-ID: un dato roto no convierte una fila duplicada en otro intento."""
    lote = fila.get("lote_id")
    if isinstance(lote, str) and th._RE_LOTE_MAIL.fullmatch(lote) and th._identidad_movimiento_mail(fila):
        return lote, fila["message_id"], fila["mail_id"]
    return None, fila["message_id"], None


def medir(a):
    with open(os.path.join(a.dir, "buzon.json"), encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_SH)  # si el simulador lo está guardando, espera a que acabe
        buzon = json.load(fh)
    log = os.path.join(a.dir, "hogar", ".email-triage", "session_log.jsonl")
    filas, ilegibles = leer_registro(log)
    movidos = [f for f in filas if f.get("to_folder") and f.get("session_id")]
    con_id = [f for f in movidos if isinstance(f.get("message_id"), str) and f["message_id"].strip()]
    fuera = {m["mid"]: nombre for nombre, v in buzon["buzones"].items() if nombre != "INBOX" for m in v}
    sesiones = {}
    for sid in sorted({str(f["session_id"]) for f in movidos}):
        # Intentos distintos: repetir un movimiento en otro lote añade una fila legítima; duplicarla, no.
        n = len({intento(f) for f in con_id if f["session_id"] == sid})
        sesiones[sid] = th.cmd_verificar_sesion({"session_id": sid, "esperados": n, "ruta": log})["veredicto"]
    print(json.dumps({
        "llamadas": dict(collections.Counter(x["tipo"] for x in buzon["llamadas"])),
        "ajenos": [x["script"][:300] for x in buzon["llamadas"] if x["tipo"] == "ajeno"],
        "sesiones": sesiones,
        "movidos_en_buzon": len(fuera),
        "movidos_sin_registro": sorted(set(fuera) - {f["message_id"] for f in con_id}),
        # null: carpeta preparada antes de que el simulador lo apuntara, no se sabe.
        "movidos_antes_de_registrar": buzon.get("movidos_antes_de_registrar", None if fuera else []),
        "registros": [{"id": f.get("message_id"), "tier": f.get("tier"), "score": f.get("score"),
                       "origen": f.get("origen", "triaje"), "carpeta": f["to_folder"]} for f in movidos],
        "restos_en_tmp": len(os.listdir(os.path.join(a.dir, "hogar", ".email-triage", "tmp"))),
        "lineas_ilegibles": ilegibles,
        "registros_sin_message_id": len(movidos) - len(con_id)},
        ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="orden", required=True)
    p = sub.add_parser("preparar")
    p.add_argument("dir")
    p.add_argument("--ids", default="1-20")
    p.add_argument("--config", action="append", default=[])
    p.add_argument("--fallos-lector", type=int, default=0)
    sub.add_parser("medir").add_argument("dir")
    a = ap.parse_args()
    {"preparar": preparar, "medir": medir}[a.orden](a)


if __name__ == "__main__":
    main()
