"""Ronda 7 desde rev-D, sintéticos. Bits main / 7379930 / punta."""
import runpy, itertools
globals().update(runpy.run_path("../informes/revision-D4.py"))
def metodos(ref):
    arbol=ast.parse(git(ref,tests.__file__))
    return {cl.name+"."+fn.name:ast.dump(fn) for cl in arbol.body if isinstance(cl,ast.ClassDef)
            for fn in cl.body if isinstance(fn,ast.FunctionDef) and fn.name.startswith("test_")}
old,new=metodos("7379930"),metodos("HEAD")
print("modificados",sorted(k for k in old.keys()&new.keys() if old[k]!=new[k]))
print("retirados",sorted(old.keys()-new.keys()),"nuevos",sorted(new.keys()-old.keys()))
def form(l,h):
    return "\n".join(l) if not h else "<div>"+"<br>\n".join(l)+"</div>"
def bits(rr,token):
    return "".join(str(int(token in r["texto"])) for r in rr)
hilo=["El 3 de mayo Eva escribió:","ANTIGUO: la reunión ya no se celebra.","La convocatoria ha caducado.", "FINANTERIOR"]
s0=[0]*3
total=0
for k,x in {
    "es":["Te paso el mensaje reenviado esta tarde."],
    "en":["I found a forwarded message from last week."],
    "asunto":["Asunto: Re: forwarded message"],
    "firma":["--","Eva, servicio de mensajes reenviados"],
    "literal":["Cuando leas «Inicio del mensaje reenviado:» escríbeme."],
    "literalEN":["The label --- Forwarded message --- is in English."],
    "asuntoLiteral":["Asunto: Re: --- Mensaje reenviado ---"],
    "firmaLiteral":["--","Plantilla: Inicio del mensaje reenviado:"],
    "asuntoCitado":["> Asunto: --- Mensaje reenviado ---"],
    "asuntoCabecera":[*e[:3],"Asunto: Re: --- Mensaje reenviado ---"],
    "invisible":["Ejemplo: Inicio del mensaje reen\u200bviado:"],
    "firmaCitada":["> Eva: Inicio del mensaje reenviado:"],
}.items():
    for h in (False,True):
        l=[p,*x,*hilo]
        if h: l=list(map(html.escape,l))
        c=form(l,h)
        rr=check(c)
        assert bits(rr,"ANTIGUO")==bits(rr,"FINANTERIOR")
        assert th.cmd_sanitizar(c,asunto=t)["texto"]==rr[-1]["texto"]
        print(k,"H" if h else "T",bits(rr,"ANTIGUO"),rr[-1]["cortes"]["tipos"])
        for dato0 in TestS0Ataques.CASOS_ATAQUE.values():
            total+=1
            for j,m in enumerate(mods):
                r=m.cmd_sanitizar(form(l+[dato0],h))
                s0[j]+=int(r["injection"])
                assert not r["injection"] or (r["tier_maximo"],r["texto"],r["ajuste_score"])==("REVIEW","",-3)
print("S0",total,s0)
for k in ["reenviado","reen<wbr>viado","reen<span>viado</span>","<b>reenviado</b>","reen\u200bviado","reen&shy;viado"]:
    c=form([p,t.replace("reenviado",k),*e,dato],True)
    rr=check(c)
    print(k,bits(rr,"PRESUPUESTO"),rr[-1]["cortes"],repr(rr[-1]["texto"]))
for h in (False,True):
    for n in (1,2,3):
        for tipo in ("sin","raya","mayor"):
            serie=[]
            for campos in itertools.combinations(e[1:],n):
                l=[p]+(["_____"] if tipo=="raya" else [])+[e[0],*campos,("> " if tipo=="mayor" else "")+dato]
                rr=check(form(list(map(html.escape,l)) if h else l,h))
                serie.append(bits(rr,"PRESUPUESTO"))
            print("H" if h else "T",n,tipo,serie)
print("estabilidad",stats)
for s in ["-","--- Mensaje reenviado ---\n","De: Eva\n","--- Mensaje reenviado --\n","<p>--- Forwarded messag</p>\n", "Asunto: Mensaje reenviado\n"]:
    c=(s*(1+100000//len(s)))[:100000]
    t0=time.perf_counter();t1=time.process_time()
    th.cmd_sanitizar(c)
    print("reloj/CPU",repr(s),round(time.perf_counter()-t0,4),round(time.process_time()-t1,4))
