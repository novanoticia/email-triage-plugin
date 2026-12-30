#!/bin/sh
# Tanda 4. Uso: sh montaje/procesar4.sh NN <sesion-final.tgz> [conversacion.md]
# Modelo y escenario salen del número (01-02 opus, 03-04 sonnet, 05-06 astra, 07-08 neon; impar = 1, par = 6).
# Descomprime en sesiones/<modelo>/t4-eN/, `medir` con el arnés de la rama (repo-textos), sha256 de plugin/,
# «intentos distintos», orden por bloques (escenario 6) y medidas de los textos. No imprime texto de correos.
set -eu
G=/home/user/workspace/campana/G; PY=/home/user/workspace/campana/venv/bin/python
n=$1; T=$2; i=$(( ${n#0} - 1 ))
m=$(echo "opus sonnet astra neon" | cut -d' ' -f$(( i / 2 + 1 ))); e=$(echo "1 6" | cut -d' ' -f$(( i % 2 + 1 )))
D=$G/sesiones/$m/t4-e$e; B=$G/carpetas/t4/e$e/sesion
mkdir -p "$D"
malos=$(tar -tzf "$T" | grep -c -E '^/|\.\./' || true)
[ "$malos" = 0 ] || { echo "rutas peligrosas en el tgz: $malos"; exit 1; }
[ -d "$D/sesion" ] && { echo "ya procesada: $D"; exit 1; }
cp "$T" "$D/sesion-final.tgz"; tar -xzf "$T" -C "$D" --no-same-owner
[ -n "${3:-}" ] && cp "$3" "$D/conversacion.md"
echo "== $n $m escenario $e"
EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 $PY $G/repo-textos/scripts/sesion_ficticia.py medir "$D/sesion" > "$D/medir.json"
$PY -c "
import json,sys; m=json.load(open(sys.argv[1])); r=m.pop('registros'); print('  medir:', json.dumps(m,ensure_ascii=False)[:900])
import collections; print('  registros:', dict(collections.Counter((x.get('tier'),x.get('carpeta')) for x in r)) if isinstance(r,list) else r)" "$D/medir.json"
( cd "$D/sesion/plugin" && find . -type f -not -name '*.pyc' | sort | xargs sha256sum ) > "$D/sha256-plugin.txt"
echo "  plugin/: difieren de la rama: $(diff $G/lanzar/t4/e$e/sha256-rama.txt "$D/sha256-plugin.txt" | grep '^[<>]' | awk '{print $3}' | sort -u | tr '\n' ' ')"
EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 $PY $G/montaje/medir_intentos.py "$D/sesion" > "$D/intentos.json" 2>/dev/null && echo "  intentos: $(cut -c1-300 "$D/intentos.json")" || echo "  intentos: no se pudo medir"
if [ "$e" = 6 ]; then $PY $G/montaje/orden_bloques.py "$D/sesion" > "$D/bloques.json"; echo "  bloques: $(cut -c1-900 "$D/bloques.json")"; fi
if [ -f "$D/conversacion.md" ]; then $PY $G/montaje/medir_textos4.py "$D/sesion" "$D/conversacion.md" > "$D/textos4.json"; else $PY $G/montaje/medir_textos4.py "$D/sesion" > "$D/textos4.json"; fi
$PY -c "
import json,sys; d=json.load(open(sys.argv[1]))
for k,v in d.items(): print('  '+k, json.dumps(v,ensure_ascii=False)[:800])" "$D/textos4.json"
$PY - "$D" "$B" <<'PYEOF'
import json, os, sys
d, limpio = sys.argv[1] + "/sesion", sys.argv[2]
filas = [json.loads(l) for l in open(d + "/.registro/ordenes.jsonl")]
def nombre(a):
    if not a: return "(python sin argumentos)"
    if a[0] in ("-c", "-", "-m"): return "python " + a[0]
    s = os.path.basename(a[0])
    if s == "triage_helpers.py": return a[1] if len(a) > 1 else "triage_helpers"
    if s == "leer_mailapp.py": return "lector"
    if s == "osascript_ficticio.py": return "osascript:" + (a[2] if len(a) > 2 and a[2] in ("metadatos", "cuerpos") else "otro")
    return s
comp, ant = [], None
for s in [nombre(f["argv"]) for f in filas]:
    if s == ant: comp[-1][1] += 1
    else: comp.append([s, 1])
    ant = s
print("  órdenes apuntadas: %d, de %s a %s" % (len(filas), filas[0]["hora"][11:19] if filas else "-", filas[-1]["hora"][11:19] if filas else "-"))
print("  secuencia:", " > ".join("%s%s" % (s, "×%d" % k if k > 1 else "") for s, k in comp)[:1500])
b = json.load(open(d + "/buzon.json"))
print("  fallos:", b.get("fallos"), "| llamadas en buzón:", " ".join(str(x.get("tipo", x)) for x in b.get("llamadas", []))[:300])
a, c = open(limpio + "/hogar/.email-triage/config.yaml").read(), open(d + "/hogar/.email-triage/config.yaml").read()
print("  config.yaml:", "igual que al preparar" if a == c else "CAMBIADO (%d líneas distintas)" % sum(x != y for x, y in zip(a.split("\n"), c.split("\n"))))
print("  ficheros nuevos en la carpeta:", sorted(set(os.listdir(d)) - set(os.listdir(limpio))))
PYEOF
