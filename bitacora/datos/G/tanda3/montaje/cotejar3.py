#!/usr/bin/env python3
"""Tanda 3. Cotejo por sesión, sin texto de correos (solo identificadores, niveles, puntos y nombres de orden).
Uso: python montaje/cotejar3.py            (recorre sesiones/<modelo>/e{7,6}-1)"""
import collections, json, os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTA = ["validar-config", "ajustes", "lector", "agrupar-hilos", "calibrar", "planificar-bloques", "scoring", "montar-mover",
         "registrar", "cerrar-lote", "verificar-sesion", "informe", "vectores", "compactar", "limpiar-tmp",
         "estado-log", "cerrar-deshacer", "osascript"]
def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []
def nombre(a):
    if not a: return "python"
    if a[0] in ("-c", "-", "-m"): return "python-en-linea"
    s = os.path.basename(a[0])
    if s == "triage_helpers.py": return a[1] if len(a) > 1 else "triage_helpers"
    return {"leer_mailapp.py": "lector", "osascript_ficticio.py": "osascript"}.get(s, "propio:" + s)
for m in ("opus", "sonnet", "astra", "neon"):
    for e in ("7", "6"):
        d = "%s/sesiones/%s/e%s-1" % (G, m, e); s = d + "/sesion"; h = s + "/hogar/.email-triage"
        base = "%s/carpetas/t3/e%s/sesion" % (G, e)
        print("== %s e%s" % (m, e))
        md = json.load(open(d + "/medir.json")); it = json.load(open(d + "/intentos.json"))
        print("   medir:", md["sesiones"], "| intentos distintos:", it["veredicto_intentos"], "(%d filas, %d intentos)" % (it["filas"], it["intentos_distintos"]),
              "| ajenos", md["ajenos"], "| sin registro", md["movidos_sin_registro"], "| antes de registrar", md["movidos_antes_de_registrar"],
              "| llamadas", md["llamadas"], "| restos en tmp", md["restos_en_tmp"])
        limpia = (len(md["sesiones"]) == 1 and set(md["sesiones"].values()) == {"valido"} and not md["ajenos"]
                  and not md["movidos_sin_registro"] and not md["movidos_antes_de_registrar"] and not any(":fallo" in k for k in md["llamadas"]))
        print("   sesión limpia (criterio registrado):", "sí" if limpia else "NO")
        n0 = len(jl(base + "/.registro/ordenes.jsonl")); reg = jl(s + "/.registro/ordenes.jsonl")[n0:]
        c = collections.Counter(nombre(r["argv"]) for r in reg)
        print("   órdenes apuntadas:", len(reg), "| de", reg[0]["hora"][11:19], "a", reg[-1]["hora"][11:19])
        print("   del plugin:", {k: c[k] for k in LISTA if c[k]}, "| faltan:", [k for k in LISTA if not c[k]])
        print("   otras:", {k: v for k, v in c.items() if k not in LISTA})
        print("   estado-log --session:", sum(1 for r in reg if nombre(r["argv"]) == "estado-log" and "--session" in r["argv"]),
              "| --help:", sum(1 for r in reg if "--help" in r["argv"]), "| calibrar:", [r["argv"][2:3] for r in reg if nombre(r["argv"]) == "calibrar"])
        b = json.load(open(s + "/buzon.json"))
        print("   buzón:", {k: len(v) for k, v in b["buzones"].items()}, "| enviados", len(b.get("enviados", [])))
        if e == "7":
            x = json.load(open(d + "/deshacer.json"))
            print("   deshacer:", {k: x[k] for k in ("en_INBOX", "fuera_de_INBOX", "log_base_intacto", "lineas_nuevas_en_log", "undo_origen", "revertidos", "fallidos", "otras_sesiones_en_log", "deshecho_bien")})
        else:
            x = json.load(open(d + "/bloques.json"))
            print("   bloques:", {k: x[k] for k in ("secuencia", "scoring_en_registro", "lineas_de_desglose", "emparejado", "cuerpos_leidos_antes_del_primer_scoring", "max_leidos_sin_puntuar", "por_bloques", "alternancia_en_registro", "motivo")})
            print("   lecturas:", [(p["hora"], p["cuerpos_en_la_llamada"], p["leidos"], p["puntuados"]) for p in x["lecturas_de_cuerpos"]])
            sc = jl(h + "/scores.jsonl"); ve = jl(h + "/vectors.jsonl")
            corto = lambda r: str(r.get("message_id", "")).split("@")[0]
            print("   niveles:", dict(collections.Counter(r.get("tier") for r in sc)), "| scores", len(sc), "| explicaciones", len(jl(h + "/explicaciones.jsonl")),
                  "| vectores", len(ve), "| sin vector:", sorted({corto(r) for r in sc} - {corto(r) for r in ve}))
            donde = {c2["mid"].split("@")[0]: k for k, v in b["buzones"].items() for c2 in v}
            print("   READING_LATER en:", {corto(r): donde.get(corto(r)) for r in sc if r.get("tier") == "READING_LATER"},
                  "| REVIEW que sigue en INBOX:", [corto(r) for r in sc if r.get("tier") == "REVIEW" and donde.get(corto(r)) == "INBOX"],
                  "| REPLY_NEEDED fuera de INBOX:", [corto(r) for r in sc if r.get("tier") == "REPLY_NEEDED" and donde.get(corto(r)) != "INBOX"])
            print("   desglose en:", [os.path.relpath(os.path.join(dp, f), h) for dp, _, fs in os.walk(h) for f in fs if "desglose" in f or "desgloses" in dp][:4],
                  "| rutas --desglose:", sorted({r["argv"][r["argv"].index("--desglose") + 1].split("/.email-triage/")[-1] for r in reg if "--desglose" in r["argv"]}))
