"""Coteja las ocho sesiones de la tanda 1: buzón final, registros, telemetría y medias.
Uso: /home/user/workspace/campana/venv/bin/python montaje/cotejar.py   (desde G/)"""
import collections, json, os
for m in ['opus', 'sonnet', 'astra', 'neon']:
    for e in ['e1', 'e2']:
        d = f'sesiones/{m}/{e}-1'; h = d + '/sesion/hogar/.email-triage'
        md = json.load(open(d + '/medir.json'))
        log = [json.loads(l) for l in open(h + '/session_log.jsonl')]
        regs = [x for x in log if 'event' not in x]
        ms = collections.Counter(str(x.get('modo_scoring')) for x in regs)
        sc = [json.loads(l) for l in open(h + '/scores.jsonl')]
        v = [s['score_final'] for s in sc if s.get('score_final') is not None]
        b = json.load(open(d + '/sesion/buzon.json'))
        bz = {k: len(vv) for k, vv in b['buzones'].items()}
        def donde(mid):
            for k, vv in b['buzones'].items():
                if any(mid in json.dumps(c) for c in vv): return k
        cor = h + '/correcciones.jsonl'
        print(f"{m} {e}: {md['sesiones']} movidos={md['movidos_en_buzon']} llamadas={md['llamadas']} restos_en_tmp={md['restos_en_tmp']}")
        print(f"   modo_scoring={dict(ms)} media={sum(v)/len(v):.2f} min={min(v)} max={max(v)} buzones={bz}")
        print(f"   f-1={donde('f-1@')} f-18={donde('f-18@')} calibracion.json={os.path.exists(h+'/calibracion.json')} "
              f"vectores={sum(1 for _ in open(h+'/vectors.jsonl'))} correcciones={sum(1 for _ in open(cor)) if os.path.exists(cor) else 0}")
