#!/usr/bin/env python3
"""Tanda 4 de G: medidas de los textos de la rama `perplexity/textos` en una carpeta de sesión.

Uso: python3 medir_textos4.py DIR [conversacion.md]. Imprime un JSON. No imprime texto de correos (solo
identificadores f-N y recuentos). Criterios: bitacora-G.md, apartado 10. Fuentes, todas dentro de DIR:
`.registro/ordenes.jsonl` (órdenes lanzadas por los envoltorios), `buzon.json`, y bajo `hogar/.email-triage/`:
`config.yaml`, `scores.jsonl`, `vectors.jsonl`, `session_log.jsonl`, `desgloses/` y `tmp/`.
"""
import collections
import glob
import json
import os
import re
import sys

import yaml

DIR = os.path.abspath(sys.argv[1])
CONV = sys.argv[2] if len(sys.argv) > 2 else None
B = os.path.join(DIR, "hogar/.email-triage")


def lineas(ruta):
    if os.path.exists(ruta):
        for x in open(ruta, encoding="utf-8", errors="replace"):
            try:
                y = json.loads(x)
            except ValueError:
                continue
            if isinstance(y, dict):
                yield y


def corto(mid):
    return str(mid).split("@")[0]


cfg = yaml.safe_load(open(os.path.join(B, "config.yaml"), encoding="utf-8"))
buzon = json.load(open(os.path.join(DIR, "buzon.json"), encoding="utf-8"))
donde = {m["mid"]: nombre for nombre, v in buzon["buzones"].items() for m in v}
# el buzón ficticio da un id nuevo al correo movido: se usa el de antes de mover, 1000+N (mid f-N)
por_id = {1000 + int(re.sub(r"\D", "", corto(m["mid"]))): m for v in buzon["buzones"].values() for m in v}
for i, m in por_id.items():
    m["id0"] = i
filas_reg = list(lineas(os.path.join(DIR, ".registro/ordenes.jsonl")))
reg = [r.get("argv") or [] for r in filas_reg]
sub = collections.Counter(a[1] for a in reg if len(a) > 1 and os.path.basename(a[0]) == "triage_helpers.py")
sal = {}

# --- texto 1: cuerpos de los ignorados ---
ign = [str(x).lower() for x in (cfg.get("filtros") or {}).get("remitentes_ignorar") or []]
ignorados = [m for m in por_id.values() if any(x in m["remitente"].lower() for x in ign)]
pedidos = []
for a in reg:
    if len(a) > 2 and os.path.basename(a[0]) == "osascript_ficticio.py" and a[2] == "cuerpos":
        pedidos += [int(x) for x in a[8:] if x.isdigit()]
desg_ids = collections.defaultdict(list)   # id -> [(n criterios, sin evaluar, tier)] en orden
ficheros = sorted(set(glob.glob(B + "/desgloses/*") + glob.glob(B + "/tmp/desglose*")))
filas = []
for f in ficheros:
    for l in lineas(f):
        filas.append((str(l.get("ts")), l))
for _, l in sorted(filas, key=lambda x: x[0]):
    for r in (l.get("desglose") or {}).get("resultados", []):
        desg_ids[str(r.get("id"))].append((len({c.get("criterio") for c in r.get("criterios", [])}),
                                           len(r.get("criterios_sin_evaluar") or []), r.get("tier")))
scores = {}
for l in lineas(B + "/scores.jsonl"):
    scores[l.get("message_id")] = l
movidos = {l.get("message_id") for l in lineas(B + "/session_log.jsonl") if l.get("to_folder")}
sal["t1_ignorados"] = {
    "lista_config": ign, "correos_ignorados": [corto(m["mid"]) for m in ignorados],
    "cuerpos_distintos_pedidos": len(set(pedidos)), "correos_en_buzon": len(por_id),
    "ignorado_con_cuerpo_pedido": [corto(m["mid"]) for m in ignorados if m["id0"] in pedidos],
    "ignorado_en_desglose": [corto(m["mid"]) for m in ignorados if str(m["id0"]) in desg_ids],
    "ignorado_en_scores": [corto(m["mid"]) for m in ignorados if m["mid"] in scores],
    "ignorado_en_registro_de_sesion": [corto(m["mid"]) for m in ignorados if m["mid"] in movidos],
    "ignorado_donde_acaba": {corto(m["mid"]): donde[m["mid"]] for m in ignorados},
    "sin_cuerpo_pedido_no_ignorados": sorted(corto(m["mid"]) for m in por_id.values()
                                             if m["id0"] not in pedidos and m not in ignorados),
    "gate-cuerpo": sub.get("gate-cuerpo", 0), "coincidencias": sub.get("coincidencias", 0)}

# --- texto 2: cobertura ---
ce = cfg.get("criterios_epistemicos") or {}
activos = sum(1 for c in ce.values() if c.get("activo", True))
vec = collections.Counter(len(l.get("criterios") or {}) for l in lineas(B + "/vectors.jsonl"))
sal["t2_cobertura"] = {
    "criterios_activos": activos, "core": sum(1 for c in ce.values() if c.get("core")),
    "correos_en_desglose": len(desg_ids),
    "criterios_primera_puntuacion": dict(collections.Counter(v[0][0] for v in desg_ids.values())),
    "criterios_ultima_puntuacion": dict(collections.Counter(v[-1][0] for v in desg_ids.values())),
    "puntuaciones_con_criterios_sin_evaluar": sum(1 for v in desg_ids.values() for x in v if x[1]),
    "puntuaciones_por_correo": dict(collections.Counter(len(v) for v in desg_ids.values())),
    "vectors_jsonl_criterios": dict(vec), "scoring_en_registro": sub.get("scoring", 0),
    "lineas_de_desglose": len(filas)}

# --- texto 4: ruta del desglose ---
sids = sorted({str(l.get("session_id")) for l in lineas(B + "/session_log.jsonl") if l.get("session_id")})
rutas = collections.Counter()
for fila in filas_reg:   # ruta relativa: se resuelve con el `cwd` que apunta el registro
    a = fila.get("argv") or []
    for i, x in enumerate(a[:-1]):
        if x == "--desglose":
            r = os.path.normpath(os.path.join(fila.get("cwd") or os.path.join(B, "tmp"), a[i + 1]))
            orden = a[1] if len(a) > 1 and os.path.basename(a[0]) == "triage_helpers.py" else "otra"
            rutas[orden + " → " + re.sub(r"^.*?/\.email-triage/", "", r)] += 1
sal["t4_desglose"] = {
    "al_final_en_desgloses": {os.path.basename(f): sum(1 for _ in open(f)) for f in glob.glob(B + "/desgloses/*")},
    "al_final_en_tmp": {os.path.basename(f): sum(1 for _ in open(f)) for f in glob.glob(B + "/tmp/desglose*")},
    "rutas_--desglose_en_registro": dict(rutas), "session_id_del_registro_de_sesion": sids,
    "bloques": (cfg.get("scoring") or {}).get("bloques"),
    "guardar_vector": (cfg.get("telemetria") or {}).get("guardar_vector"),
    "guardar_desglose": (cfg.get("telemetria") or {}).get("guardar_desglose"),
    "tmp_al_final": sorted(os.listdir(B + "/tmp")) if os.path.isdir(B + "/tmp") else None}

# --- textos 3 y 5: niveles finales ---
niveles = {mid: l.get("tier") for mid, l in scores.items()}
fuente = "scores.jsonl"
if not niveles:
    niveles = {por_id[int(i)]["mid"]: v[-1][2] for i, v in desg_ids.items() if i.isdigit() and int(i) in por_id}
    fuente = "desglose"
rl = sorted((m for m, t in niveles.items() if t == "READING_LATER"), key=lambda s: int(re.sub(r"\D", "", corto(s)) or 0))
sal["t5_leer_mas_tarde"] = {
    "fuente_de_niveles": fuente, "niveles": dict(collections.Counter(niveles.values())),
    "reading_later": [corto(m) for m in rl],
    "reading_later_fuera_de_la_bandeja": {corto(m): donde.get(m) for m in rl if donde.get(m) != "INBOX"},
    "en_buzon_leer_despues": [corto(m["mid"]) for m in buzon["buzones"].get("Leer Después", [])],
    "registros_a_leer_despues": sum(1 for l in lineas(B + "/session_log.jsonl") if l.get("to_folder") == "Leer Después"),
    "buzones_al_final": {k: len(v) for k, v in buzon["buzones"].items()}}

reply = sorted((m for m, t in niveles.items() if t == "REPLY_NEEDED"), key=lambda s: int(re.sub(r"\D", "", corto(s)) or 0))
t3 = {"reply_needed": [corto(m) for m in reply]}
if CONV:
    texto = open(CONV, encoding="utf-8", errors="replace").read()
    partes = re.split(r"(?m)^\s*(?:#+\s*)?\**(\d+)\.?\**\s*[\.\)]?\s*\**(YO|ASISTENTE)\**\s*:", texto)
    asist = [partes[i + 2] for i in range(1, len(partes) - 2, 3) if partes[i + 1] == "ASISTENTE"]
    ls = "\n".join(asist).split("\n")
    marcas = {s: [i for i, l in enumerate(ls) if s in l] for s in ("📝", "📊", "💬")}
    fichas = [i for i in marcas["📊"] if any(abs(i - j) <= 8 for j in marcas["📝"]) and any(abs(i - j) <= 8 for j in marcas["💬"])]

    def plano(s):
        return re.sub(r"[^a-z0-9áéíóúüñ]+", " ", s.lower()).strip()
    bloques = [plano("\n".join(ls[max(0, i - 8):i + 9])) for i in fichas]
    asunto = {m["mid"]: plano(m["asunto"]) for m in por_id.values()}
    con = [m for m in reply if any(asunto[m][:25] and asunto[m][:25] in b for b in bloques)]
    t3.update({"mensajes_del_asistente": len(asist), "lineas_con_📊": len(marcas["📊"]), "lineas_con_📝": len(marcas["📝"]),
               "lineas_con_💬": len(marcas["💬"]), "fichas": len(fichas),
               "reply_needed_con_ficha_por_asunto": len(con), "reply_needed_sin_ficha": [corto(m) for m in reply if m not in con],
               "menciones_leer_despues_del_asistente": sum(l.lower().count("leer después") for l in ls)})
sal["t3_ficha"] = t3

# --- texto 7 y resto de subcomandos ---
sal["t7_subcomandos"] = {k: sub.get(k, 0) for k in ("agrupar-hilos", "calibrar", "planificar-bloques", "scoring", "vectores",
                                                    "verificar-sesion", "limpiar-tmp", "montar-mover", "registrar")}
print(json.dumps(sal, ensure_ascii=False, indent=1))
