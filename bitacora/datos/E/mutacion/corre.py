"""Corre tests del directorio actual en el orden pedido y para al primer fallo.

corre.py traza SALIDA.json      suite entera con las líneas que ejecuta cada test
corre.py orden IDS.json         esos tests, agrupados por clase; imprime quién mata
"""
import json, os, sys, time, unittest
sys.path.insert(0, os.getcwd())
modo, ruta = sys.argv[1], sys.argv[2]

def planos(s):
    for t in s:
        if isinstance(t, unittest.TestSuite):
            yield from planos(t)
        else:
            yield t

todos = list(planos(unittest.defaultTestLoader.discover("tests", top_level_dir=".")))

class R(unittest.TestResult):
    def __init__(self):
        super().__init__(); self.t = {}; self.lin = {}; self.v = set(); self.mata = None
    def startTest(self, t):
        super().startTest(t); os.environ["MUT_TEST"] = t.id(); self.t0 = time.time()
    def stopTest(self, t):
        super().stopTest(t); self.t[t.id()] = time.time() - self.t0
        if modo == "traza":
            self.lin[t.id()] = sorted(self.v); self.v.clear(); sys.monitoring.restart_events()
    def _mal(self, t, e):
        self.mata = self.mata or (t.id(), e[0].__name__); self.stop()
    def addFailure(self, t, e): super().addFailure(t, e); self._mal(t, e)
    def addError(self, t, e): super().addError(t, e); self._mal(t, e)
    def addSubTest(self, t, s, e):
        super().addSubTest(t, s, e)
        if e: self._mal(t, e)
    def addUnexpectedSuccess(self, t): self._mal(t, (AssertionError,))

r = R()
if modo == "traza":
    m = sys.monitoring; m.use_tool_id(4, "mut")
    def linea(code, n):
        if code.co_filename.endswith("triage_helpers.py"): r.v.add(n)
        return m.DISABLE
    m.register_callback(4, m.events.LINE, linea); m.set_events(4, m.events.LINE)
    unittest.TestSuite(todos).run(r)
    json.dump({"t": r.t, "lineas": r.lin, "fallo": r.mata}, open(ruta, "w"))
else:
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
    por = {}
    for t in todos: por.setdefault(t.id(), t)
    ids = json.load(open(ruta))
    if ids is None: ids = list(por)
    malos = [t for t in todos if type(t).__name__ == "_FailedTest"]
    unittest.TestSuite(malos + [por[i] for i in ids if i in por]).run(r)
    print("RESULTADO " + json.dumps({"mata": r.mata, "n": r.testsRun}), flush=True)
    os._exit(0)
