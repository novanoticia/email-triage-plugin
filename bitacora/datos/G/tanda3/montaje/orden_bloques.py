#!/usr/bin/env python3
"""Escenario 6: ¿se lee y se puntúa cada bloque antes de leer el siguiente? Uso: python3 orden_bloques.py DIR...

Fuentes, las dos dentro de la carpeta de la sesión:
- `.registro/ordenes.jsonl`: hora de cada llamada de `bin/osascript` (el lector pasa ahí los mail_id de los
  cuerpos que pide) y de cada `triage_helpers.py scoring` y `planificar-bloques`.
- `hogar/.email-triage/desgloses/*.jsonl` (o el fichero que lleve `--desglose`): una línea por `scoring`
  aceptado, con su `ts` y sus resultados.
Cuenta, después de cada lectura de cuerpos, cuántos cuerpos distintos van leídos y cuántos correos distintos
van puntuados. `por_bloques` es verdadero si esa diferencia nunca pasa de `tamano_bloque` y hubo más de un
`scoring`. Si las llamadas a `scoring` del registro y las líneas del desglose no casan en número (llamadas
rechazadas, o lanzadas con otro Python y por eso invisibles), se usa el `ts` del desglose, con precisión de un
segundo, y se dice (`emparejado: false`). Imprime una línea JSON por carpeta. No imprime texto de correos.
"""
import glob
import json
import os
import re
import sys
from datetime import datetime


def lineas(ruta):
    for x in open(ruta, encoding="utf-8", errors="replace"):
        try:
            yield json.loads(x)
        except ValueError:
            pass


for d in sys.argv[1:]:
    hogar = os.path.join(d, "hogar", ".email-triage")
    cfg = open(os.path.join(hogar, "config.yaml"), encoding="utf-8").read()
    m = re.search(r"^\s*tamano_bloque:\s*(\d+)", cfg, re.M)
    tam = int(m.group(1)) if m else 10
    ev, rutas_desglose = [], set()
    for r in lineas(os.path.join(d, ".registro", "ordenes.jsonl")):
        a = r["argv"]
        base = [os.path.basename(x) for x in a[:2]]
        if base[:1] == ["osascript_ficticio.py"] and len(a) > 2 and a[2] in ("cuerpos", "metadatos"):
            ev.append((r["t"], "C" if a[2] == "cuerpos" else "M", a[8:] if a[2] == "cuerpos" else []))
        elif base[:1] == ["osascript_ficticio.py"]:
            ev.append((r["t"], "X", []))  # otro guion: mover o ajeno
        elif base[:1] == ["triage_helpers.py"] and len(a) > 1 and a[1] == "scoring":
            ev.append((r["t"], "S", []))
            if "--desglose" in a and a.index("--desglose") + 1 < len(a):
                rutas_desglose.add(a[a.index("--desglose") + 1])
        elif base[:1] == ["triage_helpers.py"] and len(a) > 1 and a[1] == "planificar-bloques":
            ev.append((r["t"], "P", []))
    ficheros = {os.path.realpath(f) for f in glob.glob(os.path.join(hogar, "desgloses", "*.jsonl"))}
    for r in rutas_desglose:  # la ruta del registro es la del sandbox del asistente: se busca por su parte final
        cola = r.split("/.email-triage/")[-1]
        if os.path.exists(os.path.join(hogar, cola)):
            ficheros.add(os.path.realpath(os.path.join(hogar, cola)))  # la misma ruta escrita de dos maneras cuenta una vez
    desg = []
    for f in sorted(ficheros):
        for x in lineas(f):
            res = (x.get("desglose") or {}).get("resultados") or []
            ts = datetime.fromisoformat(x["ts"].replace("Z", "+00:00")).timestamp() if x.get("ts") else None
            desg.append((ts, [str(y.get("id")) for y in res]))
    desg.sort(key=lambda p: p[0] or 0)
    ev.sort(key=lambda p: p[0])
    n_s = sum(1 for e in ev if e[1] == "S")
    emparejado = n_s == len(desg) and n_s > 0
    puntuados, leidos, k, pasos, maximo = set(), set(), 0, [], 0
    for t, tipo, ids in ev:
        if tipo == "S" and emparejado:
            puntuados |= set(desg[k][1])
            k += 1
        if not emparejado:  # por hora: lo puntuado hasta el segundo de este evento
            puntuados = set().union(*[set(p[1]) for p in desg if p[0] is not None and p[0] <= int(t)] or [set()])
        if tipo == "C":
            leidos |= set(ids)
            maximo = max(maximo, len(leidos) - len(puntuados))
            pasos.append({"hora": datetime.fromtimestamp(t).strftime("%H:%M:%S"), "cuerpos_en_la_llamada": len(ids),
                          "leidos": len(leidos), "puntuados": len(puntuados)})
    # solo con el registro: ¿hay un `scoring` entre cada dos lecturas de cuerpos, y ninguna lectura pasa de un bloque?
    tipos = [(tipo, len(i)) for _, tipo, i in ev if tipo in "CS"]
    alterna = bool(tipos) and all(n <= tam for tipo, n in tipos if tipo == "C") and all(
        tipos[j - 1][0] == "S" for j in range(1, len(tipos)) if tipos[j][0] == "C")
    primer_s = next((t for t, tipo, _ in ev if tipo == "S"), None)
    if not emparejado and desg and desg[0][0]:
        primer_s = min(primer_s or desg[0][0], desg[0][0])
    antes = len(set().union(*[set(i) for t, tipo, i in ev if tipo == "C" and (primer_s is None or t < primer_s)] or [set()]))
    print(json.dumps({
        "dir": d, "tamano_bloque": tam, "secuencia": " ".join(tipo + (str(len(i)) if tipo == "C" else "") for _, tipo, i in ev),
        "scoring_en_registro": n_s, "lineas_de_desglose": len(desg), "emparejado": emparejado,
        "cuerpos_distintos_leidos": len(leidos), "correos_distintos_puntuados": len(set().union(*[set(p[1]) for p in desg] or [set()])),
        "cuerpos_leidos_antes_del_primer_scoring": antes, "max_leidos_sin_puntuar": maximo,
        # sin desglose no se sabe qué puntuó cada `scoring`: no se decide (None), y se da solo lo que dice el registro
        "por_bloques": (bool(leidos) and maximo <= tam and len(desg) > 1) if desg else None,
        "motivo": None if desg else "no hay desglose en la carpeta: no medible por esta vía",
        "alternancia_en_registro": alterna, "lecturas_de_cuerpos": pasos}, ensure_ascii=False))
