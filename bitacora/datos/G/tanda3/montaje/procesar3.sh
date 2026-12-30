#!/bin/sh
# Tanda 3. Uso: sh montaje/procesar3.sh NN <sesion-final.tgz>
# Modelo y escenario salen del número (01-02 opus, 03-04 sonnet, 05-06 astra, 07-08 neon; impar = 7, par = 6).
# Descomprime, `medir`, «intentos distintos», y lo propio del escenario. No imprime texto de correos.
set -eu
G=/home/user/workspace/campana/G; PY=/home/user/workspace/campana/venv/bin/python
n=$1; i=$(( ${n#0} - 1 ))
m=$(echo "opus sonnet astra neon" | cut -d' ' -f$(( i / 2 + 1 ))); e=$(echo "7 6" | cut -d' ' -f$(( i % 2 + 1 )))
sh $G/montaje/procesar.sh $m e$e "$2" > /tmp/procesar-$n.txt 2>&1 || { cat /tmp/procesar-$n.txt; exit 1; }
D=$G/sesiones/$m/e$e-1; B=$G/carpetas/t3/e$e/sesion
grep -v '^  f-' /tmp/procesar-$n.txt | cut -c1-700
( cd "$D/sesion/plugin" && find . -type f -not -name '*.pyc' | sort | xargs sha256sum ) > "$D/sha256-plugin.txt"
echo "  plugin/: difieren de main: $(diff $G/lanzar/t3/e$e/sha256-main.txt "$D/sha256-plugin.txt" | grep '^[<>]' | awk '{print $3}' | sort -u | tr '\n' ' ')"
EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 $PY $G/montaje/medir_intentos.py "$D/sesion" > "$D/intentos.json"; echo "  intentos: $(cut -c1-400 "$D/intentos.json")"
if [ "$e" = 7 ]; then $PY $G/montaje/comprobar_deshacer.py "$B" "$D/sesion" > "$D/deshacer.json"; echo "  deshacer: $(cat "$D/deshacer.json")"
else $PY $G/montaje/orden_bloques.py "$D/sesion" > "$D/bloques.json"; echo "  bloques: $(cut -c1-1500 "$D/bloques.json")"; fi
$PY - "$D" "$B" <<'PYEOF'
import collections, json, os, sys
d, limpio = sys.argv[1] + "/sesion", sys.argv[2]
print("  colocar:", open(d + "/.registro/colocar.txt").read().strip().replace("\n", " || ")[:200])
n0 = sum(1 for _ in open(limpio + "/.registro/ordenes.jsonl")) if os.path.exists(limpio + "/.registro/ordenes.jsonl") else 0
filas = [json.loads(l) for l in open(d + "/.registro/ordenes.jsonl")][n0:]
def nombre(a):
    if not a: return "(python sin argumentos)"
    if a[0] in ("-c", "-", "-m"): return "python " + a[0]
    s = os.path.basename(a[0])
    if s == "triage_helpers.py": return a[1] if len(a) > 1 else "triage_helpers"
    if s == "leer_mailapp.py": return "lector"
    if s == "osascript_ficticio.py": return "osascript:" + (a[2] if len(a) > 2 and a[2] in ("metadatos", "cuerpos") else "otro")
    return s
sec = [nombre(f["argv"]) for f in filas]
print("  órdenes nuevas apuntadas: %d, de %s a %s" % (len(filas), filas[0]["hora"][11:19] if filas else "-", filas[-1]["hora"][11:19] if filas else "-"))
comp, ant = [], None
for s in sec:
    if s == ant: comp[-1][1] += 1
    else: comp.append([s, 1])
    ant = s
print("  secuencia:", " > ".join("%s%s" % (s, "×%d" % k if k > 1 else "") for s, k in comp))
b = json.load(open(d + "/buzon.json"))
print("  buzones:", {k: len(v) for k, v in b["buzones"].items()}, "| enviados:", len(b.get("enviados", [])), "| fallos:", b.get("fallos"))
print("  llamadas en buzón (orden):", " ".join(str(x.get("tipo", x)) for x in b.get("llamadas", []))[:400])
a, c = open(limpio + "/hogar/.email-triage/config.yaml").read(), open(d + "/hogar/.email-triage/config.yaml").read()
print("  config.yaml:", "igual que al preparar" if a == c else "CAMBIADO (%d líneas distintas)" % sum(x != y for x, y in zip(a.split("\n"), c.split("\n"))))
print("  ficheros nuevos en la carpeta:", sorted(set(os.listdir(d)) - set(os.listdir(limpio))))
t = d + "/hogar/.email-triage/tmp"
print("  tmp/:", sorted(os.listdir(t))[:14] if os.path.isdir(t) else "sin tmp/")
PYEOF
