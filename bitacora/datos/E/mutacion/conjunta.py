"""Lo que la fase «resto» miraría de uno en uno, por función del encargo: aplica a la vez un superviviente
por línea y corre todos los tests que, según la traza, no ejecutan ninguna de esas líneas. Si la traza es fiel no muere nada.
Después, `resto` completo para una muestra al azar de N supervivientes (N = argumento)."""
import json, os, random, subprocess, sys, tempfile
n = int(sys.argv[1]); sys.argv = ["x"]; import mutar as m
from concurrent.futures import ThreadPoolExecutor
T = json.load(open("traza.json")); src = open(os.path.join(m.REPO, m.REL), "rb").read(); R = m.leer()
V = [x for x in json.load(open("mutantes.json")) if m.vivo(R[x["id"]].get("cubre"))]
L = {i: set(v) for i, v in T["lineas"].items() if i not in m.CIEGOS}
D = os.path.join(m.REPO, "tests")
CONJ = {n[:-3] for n in os.listdir(D) if n.endswith(".py") and any(k in open(os.path.join(D, n)).read() for k in ("def setUpClass", "def setUpModule"))}
def orden(ids):
    g = {}
    for i in ids: g.setdefault(i.rsplit(".", 1)[0], []).append(i)
    return [i for c in sorted(g) for i in g[c]]
def grupo(due):
    s, lib, lin, k = src, len(src), set(), 0
    for x in sorted((x for x in V if due in (None, x["due"])), key=lambda x: -x["a"]):
        ls = set(range(x["l1"], x["l2"] + 1))
        if x["z"] > lib or ls & lin: continue
        s = s[:x["a"]] + x["nuevo"].encode() + s[x["z"]:]; lib = x["a"]; lin |= ls; k += 1
    mods = {i.split(".")[1] for i, v in L.items() if v & lin} & CONJ
    ids = orden(i for i, v in L.items() if not v & lin and i.split(".")[1] not in mods)
    with tempfile.TemporaryDirectory(prefix="mut-") as d:
        r = os.path.join(d, "r"); m.clon(r); open(os.path.join(r, m.REL), "wb").write(s)
        l = os.path.join(d, "l"); json.dump(ids, open(l, "w"))
        out = m.lanza(r, m.entorno(os.path.join(d, "p")), ["orden", l], 1500)
        subprocess.run(["chmod", "-R", "u+rwX", d])
    with open("conjunta.txt", "a") as h: h.write(f"{due}: {k} mutantes juntos, {len(ids)} tests ajenos -> {out}\n")
open("conjunta.txt", "w").close()
with ThreadPoolExecutor(4) as p: list(p.map(grupo, os.environ.get("SOLO", "").split() or m.OBJ))
random.Random(7).shuffle(V)
open("muestra.txt", "w").write("\n".join(x["id"] for x in V[:n]))
