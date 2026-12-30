#!/bin/sh
# Uso: sh montaje/procesar.sh <modelo> <eN> <sesion-final.tgz>
# Descomprime en sesiones/<modelo>/<eN>-1/, ejecuta medir y enseña un resumen. No toca la carpeta devuelta.
set -eu
G=/home/user/workspace/campana/G; PY=/home/user/workspace/campana/venv/bin/python
D=$G/sesiones/$1/$2-1; T=$3
mkdir -p "$D"
malos=$(tar -tzf "$T" | grep -c -E '^/|\.\./' || true)
[ "$malos" = 0 ] || { echo "rutas peligrosas en el tgz: $malos"; exit 1; }
tar -tzf "$T" | awk -F/ '{print $1}' | sort | uniq -c
cp "$T" "$D/sesion-final.tgz"; tar -xzf "$T" -C "$D" --no-same-owner
EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 $PY $G/repo-main/scripts/sesion_ficticia.py medir "$D/sesion" > "$D/medir.json"
$PY - "$D" <<'PYEOF'
import json,sys,os,collections
d=sys.argv[1]; m=json.load(open(d+'/medir.json')); r=m.pop('registros')
print(json.dumps(m,ensure_ascii=False))
for x in r: print(' ',x['id'].split('@')[0],x['tier'],x['score'],x['origen'],x['carpeta'])
h=d+'/sesion/hogar/.email-triage'
for f in sorted(os.listdir(h)):
    p=os.path.join(h,f)
    if f.endswith('.jsonl'): print(' ',f,sum(1 for _ in open(p)))
    elif os.path.isdir(p): print(' ',f+'/',sorted(os.listdir(p))[:6])
    else: print(' ',f)
c=h+'/correcciones.jsonl'
if os.path.exists(c):
    for l in open(c):
        j=json.loads(l); print('  corr:',j.get('message_id'),j.get('tier_asignado'),'->',j.get('tier_corregido'))
s=h+'/scores.jsonl'
if os.path.exists(s):
    sc=[json.loads(l) for l in open(s)]
    print('  tiers',dict(collections.Counter(x.get('tier') for x in sc)))
    for x in sc:
        if x.get('message_id','').split('@')[0] in ('f-1','f-18'): print('  score',x['message_id'],x.get('tier'),x.get('score_final'))
PYEOF
