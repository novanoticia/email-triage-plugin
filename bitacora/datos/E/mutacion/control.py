"""Control: cambio neutro (un paréntesis) en cada función del encargo; no debe morir nada."""
import json, os, tempfile, sys
sys.argv=["x"]; import mutar as m
T=json.load(open("traza.json")); src=open(os.path.join(m.REPO,m.REL),"rb").read()
M=[x for x in json.load(open("mutantes.json")) if x["op"]=="negada"]
ids=sorted(set(T["t"])-m.CIEGOS); 
import random; g={}
for i in ids: g.setdefault(i.rsplit(".",1)[0],[]).append(i)
c=sorted(g); random.Random(1).shuffle(c); ids=[i for k in c for i in g[k]]
prim={x["due"]:x for x in M}.values()
for x in sorted(prim,key=lambda x:-x["a"]): src=src[:x["a"]]+b"("+src[x["a"]:x["z"]]+b")"+src[x["z"]:]
with tempfile.TemporaryDirectory() as d:
    r=os.path.join(d,"r"); m.clon(r); open(os.path.join(r,m.REL),"wb").write(src)
    l=os.path.join(d,"l"); json.dump(ids,open(l,"w")); print(m.lanza(r,m.entorno(os.path.join(d,"p")),["orden",l],600))
