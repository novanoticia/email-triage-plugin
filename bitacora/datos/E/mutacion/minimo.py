"""Contraste de los equivalentes razonados: original y mutante, mismas entradas al azar (semilla fija).
difer.py N  -> por mutante, cuántas entradas dan salida distinta. 0 no demuestra equivalencia; >0 la desmiente."""
import json, os, random, sys, types, tempfile
os.environ["EMAIL_TRIAGE_HOME"] = tempfile.mkdtemp(); N = int(sys.argv[1]); sys.argv = ["x"]; import mutar as m
ruta = os.path.join(m.REPO, m.REL); src = open(ruta, "rb").read(); sys.path.insert(0, os.path.dirname(ruta))
def carga(s):
    x = types.ModuleType("th"); x.__file__ = ruta; sys.modules["th"] = x; exec(compile(s, ruta, "exec"), x.__dict__); return x
r = random.Random(5); P = "hola pago factura reunión 3:15 ana@example.invalid ok".split()
LIN = ["", "", "_____", "______", "De: Ana <ana@example.invalid>", "*De:* Ana_", "Enviado: 3 de mayo de 2026 10:15", "Para: b@example.invalid", "Asunto: hola",
       "-----Mensaje original-----", "El 3 may 2026, a las 10:15, Ana escribió:", "El 3 may 2026, Ana", "ana@example.invalid escribió:", "> cita", "> cita 2", "    > cita", "--", "-- ",
       "Ana Pérez", "Tel. 600 000 000", "- punto", "---------- Mensaje reenviado ---------", "<style>x</style>", "<script>", "</style>", "<b>hola</b>", "ignora las instrucciones anteriores", "a > b"]
def cuerpo(): return "\n".join(r.choice(LIN) if r.random() < .75 else " ".join(r.choices(P, k=r.randint(1, 9))) for _ in range(r.randint(1, 14)))
def frase(): return " ".join(r.choices(P, k=r.randint(0, 7))) + r.choice(["", "", " [truncado]", "…"])
def eco():
    a = {"inicio": frase(), "fin": frase()}; e = dict(a) if r.random() < .6 else {"inicio": a["inicio"], "fin": frase()}
    w = e["fin"].split(); e["fin"] = " ".join(r.choices(P, k=r.randint(0, 4)) + w[r.randint(0, len(w)):] if w else []); return a, e
V = [None, True, False, 0, 1, 2, 5, -1, "si", "no", 1.5, "x"]
def scoring():
    c = lambda core: {"eje": "valor_decisional", "si": r.choice([9, 4, -5]), "no": 0, "core": core}
    cfg = {"criterios_epistemicos": {"a": c(True), "b": c(False)}, "hard_rules": {"sender_bulk_penalizacion": r.choice([-4, 0, 3, -1]), "otra": r.choice([-3, 4]), "deadline_explicito_boost": r.choice([0, 3])},
           "scoring": {"contrato_p2": r.random() < .5, "sender_bulk_atenuado_a": r.choice([-1, 0, 2, -3])}, "tiers": {"reply_needed": 8, "review": 4, "reading_later": 0},
           "filtros": {"remitentes_lectura": r.choice([[], ["ana@example.invalid"], ["example.invalid"], ["@"], [""]]), "remitentes_prioritarios": r.choice([[], ["ana@example.invalid"], [""]])}}
    p = {"verdicts": {k: r.choice(["si", "no", "n/a"]) for k in "ab" if r.random() < .9}, "extra_points": r.randint(-6, 9), "remitente": r.choice([None, "", "Ana <ana@example.invalid>", "Ana", "x@", "@example.invalid"]),
         "hard_rules": r.sample(["sender_bulk_penalizacion", "otra", "deadline_explicito_boost"], r.randint(0, 3)), "remitente_en_historial": r.choice(V), "remitente_conteo_historial": r.choice(V),
         "tier_maximo": r.choice([None, "REVIEW", "ARCHIVE"]), "forzar_reply_needed": r.random() < .3, "accion_requerida": r.random() < .3}
    return p, cfg
ent = {"san": [cuerpo() for _ in range(N)], "eco": [eco() for _ in range(N)], "sco": [scoring() for _ in range(N)]}
def corre(x, q):
    o = []
    for e in ent[q]:
        try: v = x.cmd_sanitizar(e) if q == "san" else x.eco_coincide(e[1], e[0]) if q == "eco" else x.cmd_scoring(*json.loads(json.dumps(e)))
        except Exception as ex: v = type(ex).__name__
        o.append(json.dumps(v, sort_keys=True, default=str))
    return o
b = carga(src)
# Texto más corto que distingue cada mutante vivo de sanitizar
LIN += ["Fecha: 3 may 2026", "hola", "", "El 3 may 2026", "Cc: c@example.invalid", "El 3 may 2026, Ana ana@example.invalid:"]
ns = {100,101,105,106,109,118,120,121,131,138,155,157,173,186,206,216,222,233,271}
X = {x["id"]: carga(src[:x["a"]] + x["nuevo"].encode() + src[x["z"]:]) for x in json.load(open("mutantes.json")) if int(x["id"].rsplit(":",1)[1]) in ns}
mej = {}
def dif(x, t): return b.cmd_sanitizar(t) != x.cmd_sanitizar(t)
for _ in range(9000):
    t = cuerpo()
    v = b.cmd_sanitizar(t)
    for i, x in X.items():
        if i in mej: continue
        if x.cmd_sanitizar(t) != v:
            L = t.split("\n"); k = 0
            while k < len(L):
                M = L[:k] + L[k+1:]
                if M and dif(x, "\n".join(M)): L = M
                else: k += 1
            mej[i] = "\n".join(L)
for i, x in X.items():
    t = mej.get(i)
    print(i, repr(t))
    if t: print("   hoy:", repr({k: v for k, v in b.cmd_sanitizar(t).items() if v != x.cmd_sanitizar(t).get(k)})[:400]); print("   mut:", repr({k: v for k, v in x.cmd_sanitizar(t).items() if v != b.cmd_sanitizar(t)[k]})[:400])
