import sys, json, mutar as m
M=json.load(open("mutantes.json")); R=m.leer(); quien=sys.argv[1].split(",")
u=lambda s:" ".join(s.split())[:130]
for x in M:
    r=R.get(x["id"],{})
    if x["due"] in quien and m.vivo(r.get("cubre")) and m.vivo(r.get("resto",r["cubre"])) and m.vivo(r.get("nuevos",r["cubre"])):
        print(x["id"],"|",u(x["antes"]),"=>",u(x["nuevo"]))
