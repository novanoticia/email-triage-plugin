#!/usr/bin/env python3
"""Mutación de lo que mueve y registra correo (paquete E). Trabaja SOLO sobre clones.

  mutar.py lista                genera mutantes.json
  mutar.py traza                clona, corre la suite sin mutar y guarda traza.json
  mutar.py correr FASE [--solo FICHERO_CON_IDS] [--tests PREFIJO,..]
      cubre  los tests que ejecutan la línea mutada
      clase  los compañeros de módulo de esos, si el módulo usa setUpClass/setUpModule; solo supervivientes
      resto  los demás (cubre + resto = suite entera); solo supervivientes de «cubre»
      nuevos los tests con esos prefijos; solo supervivientes de «resto»
  mutar.py resumen              tabla por función y supervivientes.txt
Variables: MUT_REPO (árbol que se clona), MUT_PROC (procesos, 3 por defecto).
"""
import ast, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, queue
AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("MUT_REPO", os.path.join(AQUI, "..", "wt-mut"))
REL = "plugins/email-triage/skills/email-triage/scripts/triage_helpers.py"
OBJ = ("cmd_sanitizar cmd_scoring cmd_montar_mover applescript_quote cmd_registrar "
       "cmd_cerrar_lote cmd_verificar_sesion cmd_cerrar_deshacer cmd_limpiar_tmp").split()
OPS = {ast.Eq: "!=", ast.NotEq: "==", ast.Lt: "<=", ast.LtE: "<", ast.Gt: ">=", ast.GtE: ">",
       ast.In: "not in", ast.NotIn: "in", ast.Is: "is not", ast.IsNot: "is"}
# Comparan el texto del script con la línea base i18n: matarían cualquier mutante sin probar nada.
CIEGOS = {"tests.test_i18n_baseline.TestLineaBase.test_cada_fichero_original_conserva_sus_lineas"}
f = lambda n: os.path.join(AQUI, n)

def funciones(arbol):
    """Las nueve del encargo y el cierre de funciones que solo ellas usan → función del encargo."""
    F = {n.name: n for n in arbol.body if isinstance(n, ast.FunctionDef)}
    usa = lambda n: {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and x.id in F}
    llama = {k: {c for c in F if c != k and k in usa(F[c])} for k in F}
    suelto = set().union(*(usa(n) for n in arbol.body if not isinstance(n, ast.FunctionDef)))
    due = {k: k for k in OBJ}; cambia = True
    while cambia:
        cambia = False
        for k in F:
            if k not in due and k not in suelto and llama[k] and all(c in due for c in llama[k]):
                due[k] = due[sorted(llama[k])[0]]; cambia = True
    return {k: (F[k], d) for k, d in due.items()}

def generar(fuente):
    lineas = fuente.encode().splitlines(keepends=True); ini = [0]
    for l in lineas: ini.append(ini[-1] + len(l))
    b = fuente.encode(); sal, vistos = [], set()
    pos = lambda n: (ini[n.lineno-1] + n.col_offset, ini[n.end_lineno-1] + n.end_col_offset)
    txt = lambda n: b[slice(*pos(n))].decode()
    def pon(fn, due, op, a, z, nuevo, l1, l2):
        m = b[:a] + nuevo.encode() + b[z:]
        clave = (a, z, nuevo)
        if clave in vistos or b[a:z] == nuevo.encode(): return
        try: compile(m, "m", "exec")
        except SyntaxError: return
        vistos.add(clave)
        sal.append(dict(id=f"{fn}:{l1}:{a-ini[l1-1]}:{op}:{len(sal)}", fn=fn, due=due, op=op, a=a, z=z,
                        nuevo=nuevo, antes=b[a:z].decode(), l1=l1, l2=l2))
    for fn, (nodo, due) in sorted(funciones(ast.parse(fuente)).items(), key=lambda x: x[1][0].lineno):
        for n in ast.walk(nodo):
            if not hasattr(n, "lineno") and not isinstance(n, ast.comprehension): continue
            P = lambda op, x, nuevo, y=None: pon(fn, due, op, *pos(x), nuevo, x.lineno, (y or x).end_lineno)
            if isinstance(n, ast.Compare):
                partes = [n.left] + n.comparators
                for i, o in enumerate(n.ops):
                    a, z = pos(partes[i])[0], pos(partes[i+1])[1]
                    medio = b[pos(partes[i])[1]:pos(partes[i+1])[0]].decode()
                    viejo = {ast.Eq:"==",ast.NotEq:"!=",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">=",ast.In:"in",ast.NotIn:"not in",ast.Is:"is",ast.IsNot:"is not"}[type(o)]
                    if medio.count(viejo) == 1:
                        pon(fn, due, "comparacion", a, z, txt(partes[i]) + medio.replace(viejo, OPS[type(o)]) + txt(partes[i+1]), n.lineno, n.end_lineno)
            pruebas = [n.test] if isinstance(n, (ast.If, ast.While, ast.IfExp)) else getattr(n, "ifs", []) if isinstance(n, ast.comprehension) else []
            for t in pruebas:
                if isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], (ast.Eq, ast.NotEq, ast.In, ast.NotIn, ast.Is, ast.IsNot)): continue
                if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.Not): continue
                P("negada", t, f"(not ({txt(t)}))")
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): P("negada", n, f"(bool({txt(n.operand)}))")
            if isinstance(n, ast.If) and not n.orelse: P("eliminada", n.test, f"(False and ({txt(n.test)}))")
            if isinstance(n, ast.BoolOp):
                sep = " and " if isinstance(n.op, ast.And) else " or "
                for i in range(len(n.values)):
                    P("eliminada", n, "(" + sep.join(f"({txt(v)})" for j, v in enumerate(n.values) if j != i) + ")")
            if isinstance(n, ast.Constant) and type(n.value) is int:
                P("limite", n, f"({n.value + 1})"); P("limite", n, f"({n.value - 1})")
            if isinstance(n, ast.Return) and n.value is not None:
                v = n.value
                if isinstance(v, ast.Constant) and type(v.value) is bool: P("devuelve", v, str(not v.value))
                elif not (isinstance(v, ast.Constant) and v.value is None): P("devuelve", v, "None")
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "replace":
                P("eliminada", n, f"({txt(n.func.value)})")
    return sal

def clon(dst):
    subprocess.run(["git", "clone", "-q", REPO, dst], check=True)
    for t in os.listdir(os.path.join(REPO, "tests")):        # tests nuevos aún sin commit
        if t.endswith(".py"): shutil.copy(os.path.join(REPO, "tests", t), os.path.join(dst, "tests", t))

def entorno(priv, **mas):
    os.makedirs(os.path.join(priv, "h"), exist_ok=True); os.makedirs(os.path.join(priv, "t"), exist_ok=True)
    return {**os.environ, "HOME": os.path.join(priv, "h"), "TMPDIR": os.path.join(priv, "t"),
            "EMAIL_TRIAGE_HOME": os.path.join(priv, "h", "et"), "PYTHONDONTWRITEBYTECODE": "1", **mas}

def lanza(copia, env, args, tope):
    p = subprocess.Popen([sys.executable, f("corre.py"), *args], cwd=copia, env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, start_new_session=True)
    try: s = p.communicate(timeout=tope)[0]
    except subprocess.TimeoutExpired: s = None
    try: os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    p.wait()
    if s is None: return {"agotado": True}
    r = [l for l in s.splitlines() if l.startswith("RESULTADO ")]
    return json.loads(r[-1][10:]) if r else {"mata": ["(el proceso muere)", str(p.returncode)]}

def leer():
    d = {}
    if os.path.exists(f("resultados.jsonl")):
        for l in open(f("resultados.jsonl")): r = json.loads(l); d.setdefault(r["id"], {})[r["fase"]] = r
    return d
vivo = lambda r: bool(r) and not r.get("mata") and not r.get("agotado")

def main():
    orden = sys.argv[1]; op = dict(zip(sys.argv[3::2], sys.argv[4::2]))
    if orden == "lista":
        m = generar(open(os.path.join(REPO, REL), encoding="utf-8").read())
        json.dump(m, open(f("mutantes.json"), "w"), ensure_ascii=False, indent=0); print(len(m)); return
    if orden == "traza":
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, "r"); clon(c); sub = os.path.join(d, "sub.tsv")
            env = entorno(d, MUT_TRAZA=sub, PYTHONPATH=f("traza"))
            subprocess.run([sys.executable, f("corre.py"), "traza", f("traza.json")], cwd=c, env=env, check=True)
            t = json.load(open(f("traza.json")))
            for l in open(sub) if os.path.exists(sub) else []:
                i, ls = l.rstrip("\n").split("\t")
                if i in t["lineas"] and ls: t["lineas"][i] = sorted(set(t["lineas"][i]) | set(map(int, ls.split(","))))
            json.dump(t, open(f("traza.json"), "w")); print("tests", len(t["t"]), "fallo", t["fallo"])
        return
    M = json.load(open(f("mutantes.json"))); R = leer()
    if orden == "resumen": return resumen(M, R)
    fase = sys.argv[2]; T = json.load(open(f("traza.json"))); fuente = open(os.path.join(REPO, REL), "rb").read()
    ant = {"cubre": None, "clase": "cubre", "resto": "cubre", "nuevos": "resto"}[fase]
    # La traza apunta lo que ejecuta setUpClass/setUpModule solo al primer test: «clase» corre también sus compañeros.
    conj = {n[:-3] for n in os.listdir(os.path.join(REPO, "tests")) if n.endswith(".py") and re.search(r"def setUp(Class|Module)", open(os.path.join(REPO, "tests", n)).read())}
    solo = set(open(op["--solo"]).read().split("\n")) if "--solo" in op else None
    pref = tuple(op.get("--tests", "").split(","))
    L = {i: set(v) for i, v in T["lineas"].items() if i not in CIEGOS}
    clase = lambda i: i.rsplit(".", 1)[0]
    def orden_tests(ids):
        g = {}
        for i in ids: g.setdefault(clase(i), []).append(i)
        return [i for c in sorted(g, key=lambda c: sum(T["t"][x] for x in g[c]) / len(g[c]) ) for i in g[c]]
    cola = queue.Queue(); tot = 0
    for m in M:
        r = R.get(m["id"], {})
        if solo is not None and m["id"] not in solo: continue
        if fase != "nuevos" and fase in r and solo is None: continue
        if ant and not all(vivo(r[x]) for x in ("cubre", "clase", "resto") if x in r and x != fase): continue
        cub = {i for i, v in L.items() if any(n in v for n in range(m["l1"], m["l2"] + 1))}
        mods = {i.split(".")[1] for i in cub} & conj
        hermanos = {i for i in L if i.split(".")[1] in mods} - cub
        ids = orden_tests(cub if fase == "cubre" else hermanos if fase == "clase" else set(L) - cub) if fase != "nuevos" else None
        cola.put((m, ids)); tot += 1
    cerrojo = threading.Lock(); hechos = [0]; t0 = time.time()
    def obrero(k):
        with tempfile.TemporaryDirectory(prefix="mut-") as d:
            c = os.path.join(d, "r"); clon(c); ruta = os.path.join(c, REL)
            while True:
                try: m, ids = cola.get_nowait()
                except queue.Empty: return
                if ids is None:
                    ids = [x for x in open(f("nuevos.txt")).read().split() if x.startswith(pref)]
                priv = os.path.join(d, "p"); env = entorno(priv); lista = os.path.join(d, "ids.json"); json.dump(ids, open(lista, "w"))
                with open(ruta, "wb") as h: h.write(fuente[:m["a"]] + m["nuevo"].encode() + fuente[m["z"]:])
                base = sum(T["t"].get(i, 0.1) for i in ids); t1 = time.time()
                r = lanza(c, env, ["orden", lista], 30 + 6 * base) if ids else {"mata": None, "n": 0}
                subprocess.run(["chmod", "-R", "u+rwX", priv]); shutil.rmtree(priv, ignore_errors=True)
                with cerrojo:
                    hechos[0] += 1
                    with open(f("resultados.jsonl"), "a") as h:
                        h.write(json.dumps({"id": m["id"], "fase": fase, **r, "s": round(time.time()-t1, 1)}) + "\n")
                    with open(f("progreso.txt"), "w") as h:
                        h.write(f"{fase} {hechos[0]}/{tot} en {int(time.time()-t0)} s\n")
    hs = [threading.Thread(target=obrero, args=(k,)) for k in range(int(os.environ.get("MUT_PROC", "3")))]
    [h.start() for h in hs]; [h.join() for h in hs]
    open(f("progreso.txt"), "a").write("FIN\n")

def resumen(M, R):
    motivos = json.load(open(f("equivalentes.json"))) if os.path.exists(f("equivalentes.json")) else {}
    tab, sobre = {}, []
    for m in M:
        r = R.get(m["id"], {}); fila = tab.setdefault(m["due"], [0]*8); fila[0] += 1
        viejas = [r[x] for x in ("cubre", "clase", "resto") if x in r]
        a = "ago" if any(x.get("agotado") for x in viejas) else "vivo" if all(map(vivo, viejas)) else "muerto"
        d = a if a != "vivo" or "nuevos" not in r or vivo(r["nuevos"]) else "ago" if r["nuevos"].get("agotado") else "muerto"
        fila[1 + ["muerto", "vivo", "ago"].index(a)] += 1; fila[4 + ["muerto", "vivo", "ago"].index(d)] += 1
        if d == "vivo":
            fila[7] += m["id"] in motivos; sobre.append(m)
    print("función | mutantes | antes: muertos/superv./agotados (%) | después: muertos/superv./agotados (%) | equivalentes | sin cubrir")
    tab["TOTAL"] = [sum(x) for x in zip(*tab.values())]
    for k in OBJ + ["TOTAL"]:
        n, a, b_, c, d, e, g, q = tab[k]
        print(f"{k} | {n} | {a}/{b_}/{c} ({100*(a+c)/n:.1f} %) | {d}/{e}/{g} ({100*(d+g)/n:.1f} %) | {q} | {e-q}")
    with open(f("supervivientes.txt"), "w") as h:
        for m in sobre:
            u = lambda s: " ".join(s.split())[:110]
            h.write(f"{m['id']}{' EQ' if m['id'] in motivos else ''}\t{u(m['antes'])}  =>  {u(m['nuevo'])}\n")

if __name__ == "__main__": main()
