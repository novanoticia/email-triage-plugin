"""Revisión offline del cambio de PR 244. Ejecutar desde rev-D; solo datos ficticios."""
import ast, collections, html, json, os, subprocess, sys, time, types
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "scripts")]
from tests import test_saneado_cortes as tests
from tests.test_triage_helpers import TestS0Ataques
import correos_ficticios, correos_lector, triage_helpers as th

def git(ref, path):
    return subprocess.check_output(["git","show",ref+":"+os.path.relpath(path)])

def load(ref):
    m=types.ModuleType(ref); m.__file__=th.__file__
    exec(git(ref,th.__file__),vars(m))
    return m

mods=load("main"),load("7379930"),th
p="Te traslado la convocatoria para revisar el calendario."
dato="Hay que enviar el PRESUPUESTO el viernes a las doce."
cab={
    "ES":["De: Eva","Enviado el: lunes","Para: Ana","Asunto: Sala"],
    "EN":["From: Eva","Sent: Monday","To: Ana","Subject: Room"],
    "FR":["De : Eva","Envoyé : lundi","À : Ana","Objet : Salle"],
    "DE":["Von: Eva","Gesendet: Montag","An: Ana","Betreff: Raum"],
    "IT":["Da: Eva","Inviato: lunedì","A: Ana","Oggetto: Sala"]}
e=cab["ES"]
g="---------- Forwarded message ---------"
t="-------- Mensaje reenviado --------"
f="-------- Message transféré --------"
a="Inicio del mensaje reenviado:"
clients={"G":[g,*e],"TES":[t,"Asunto: Sala","Fecha: lunes","De: Eva","Para: Ana"],
         "TFR":[f,"Sujet : Salle","Date : lundi","De : Eva","Pour : Ana"],
         "AM":[a,*e],**{"O"+k:v for k,v in cab.items()}}
for k,v in cab.items():
    clients["Fda"+k]=[v[0],v[1],v[3]]
    clients["Fpa"+k]=[v[0],v[2],v[3]]
    clients["F4"+k]=v
clients.update({"Gextra":[g,"Responder a: eva@example.invalid",*e],
                "TESextra":[t,"Responder a: eva@example.invalid",*e],
                "TFRextra":[f,"Répondre à : eva@example.invalid",*cab["FR"]],
                "AMextra":[a,"Responder a: eva@example.invalid",*e],
                "AMraya":[a,"________",*e],
                "TESparte":[t,"Asunto: convocatoria para el lunes"," en la sede central",*e[:3]],
                "AMparte":[a,"Asunto: reunión"," en la sede central",*e],
                "OENmail":["From: Eva <eva@example.invalid>",*cab["EN"][1:]]})
asuntos=[s+": Sala" for s in ("RV","RE","Fwd","TR","WG")]
tipos={"cita_marcada","cita_sin_marcar","firma","firma_movil","aviso_legal"}
stats=collections.Counter()
def check(c):
    rr=[m.cmd_sanitizar(c) for m in mods]
    r=rr[-1]
    d=r["cortes"]; z=d["tipos"]
    assert set(d)=={"caracteres","tipos"} and type(d["caracteres"]) is int and set(z)<=tipos
    assert all(type(v) is int and v>0 for v in z.values()) and sum(z.values())==d["caracteres"]
    json.dumps(r)
    stats["casos"]+=1
    for k,comp in [("resaneado",th.cmd_sanitizar(r["texto"],2000))]+[(s,th.cmd_sanitizar(c,asunto=s)) for s in asuntos]:
        if r["texto"]!=comp["texto"]:
            stats[k]+=1
            if stats[k]<3: print("DIFIERE",k,repr(c),repr(r["texto"]),repr(comp["texto"]))
    return rr

def matriz():
    for nombre,campos in clients.items():
        res=[]
        for formato in ("T","H","U"):
            bits=[]
            for n in (0,29,30,300):
                frase=("Para revisar el calendario de la sala. "*10)[:n-1]+"." if n else ""
                assert len(frase.strip())==n
                lineas=([frase] if n else [])+campos+[dato]
                c="\n".join(lineas) if formato=="T" else ("\n" if formato=="H" else "").join("<p>"+html.escape(x)+"</p>" for x in lineas)
                rr=check(c)
                bits.append("".join(str(int("PRESUPUESTO" in r["texto"])) for r in rr))
            res.append(formato+":"+"/".join(bits))
        print(nombre,*res)
    print("matriz",dict(stats))

def ejemplos():
    ex={
        "acta":[p,"De: Ana","Para: Eva","Asunto: Taller",dato],
        "formulario-fr":[p,"De : Ana","Date : lundi","Pour : Eva","Sujet : Salle",dato],
        "formulario-fr-2":[p,"De : Ana","Pour : Eva","Sujet : Salle",dato],
        "formulario-fr-2-cifra":[p,"De : Ana","Pour : Eva","Sujet : Salle","> 500 euros: PRESUPUESTO necesario.",p],
        "reenvio-fr-extra":[f,"Répondre à : eva@example.invalid","De : Ana","Date : lundi","Pour : Eva","Sujet : Salle",dato],
        "reenvio-fr-control":[f,"De : Ana","Date : lundi","Pour : Eva","Sujet : Salle",dato],
        "reenvio-comentario":[p,t,"Responder a: eva@example.invalid",*e,dato],
        "instrucciones":["Rellena la ficha con el siguiente modelo:","De: tu nombre","Fecha: hoy","Para: tu equipo","Asunto: solicitud",dato],
        "formulario-cifra":[p,"De: Ana","Para: Eva","Asunto: Presupuesto","> 500 euros: PRESUPUESTO necesario.",p],
        "formulario-vacios":[p,"De: Ana","Para:","Asunto:","Fecha:",dato],
        "cita-antigua":[p,"De: Eva","Enviado: lunes","Asunto: Sala",dato],
        "cita-ingles":[p,"From: Ana <ana@example.invalid>","Date: Monday","Subject: Room",dato],
        "cita-nav":[p,"______","De: Eva","Enviado: lunes","Asunto: Sala",dato],
        "cita-marcada":[p,"De: Eva","Fecha: ayer","Asunto: Sala","> "+dato,p],
        "cita-anterior":[p,"> "+dato,"> Fecha antigua","> Obsoleto",t,*e,"> Reenvío","> Hola","> Cierre"],
        "envio-con-acta":[p,t,*e,"Rellena la ficha con el siguiente modelo:",*e,dato],
        "envio-todo-citado":[p,t,*e,"> "+dato,"> Envíalo pronto","> Saludos"],
        "envio-con-pie":[p,t,*e,"> "+dato,"> Envíalo pronto","> Saludos","Fin del mensaje reenviado."],
        "envio-con-pd":[p,t,*e,"> "+dato,"> Envíalo pronto","> Saludos","Adjunto el documento."],
        "envio-con-cita":[p,t,*e,dato,"El 3 de mayo Eva escribió:","> ANTIGUO",p],
        "envio-con-firma":[p,t,*e,dato,"--","Firma Antiguo"],
        "envio-con-aviso":[p,t,*e,dato,"Este mensaje es confidencial."],
        "envio-con-separador":[p,t,*e,"Resumen de los acuerdos","--","PRESUPUESTO","Entrega mañana"],
        "envio-intermedio":[p,"El 3 de mayo Eva escribió:","> ANTIGUO",t,*e,"> "+dato,"> Debe ir firmado","> Saludos"],
        "envio-cabecera-extra":[p,t,"Responder a: eva@example.invalid",*e,dato],
        "envio-cabecera-doblada":[p,t,"Asunto: convocatoria para el lunes"," en la sede central",*e,dato],
        "dos-campos-fecha":[p,"De: Eva","Para: Ana","Asunto: Sala","Fecha: pendiente de confirmar",dato]
    }
    for nombre,lineas in ex.items():
        rr=check("\n".join(lineas))
        print(nombre,"".join(str(int("PRESUPUESTO" in r["texto"])) for r in rr),
              rr[2]["cortes"]["tipos"],repr(rr[2]["texto"].replace(p,"INTRO").replace(dato,"DATO")))
    print("ejemplos",dict(stats))

def controles():
    total=0;sumas=collections.Counter()
    for k,campos in {"form2":clients["FdaES"],"form4":e,"cita":["El 3 de mayo Eva escribió:"],
                     "firma":["--","Eva"],"aviso":["Este mensaje es confidencial."],
                     **{n:clients[n] for n in ("G","TES","TFR","AM","OES","Gextra")}}.items():
        for dato in TestS0Ataques.CASOS_ATAQUE.values():
            c="\n".join([p,*campos,dato])
            rr=check(c)
            total+=1
            for i,r in enumerate(rr):
                if r["injection"]:
                    assert (r["tier_maximo"],r["texto"],r["ajuste_score"])==("REVIEW","",-3)
                    sumas["positivos"+str(i)] += 1
            for i in (0,1):
                if rr[i]["injection"] and not rr[2]["injection"]: sumas["perdidas"+str(i)] += 1
    print("S0",total,dict(sumas),dict(stats))
    for banco in [correos_ficticios.CORREOS,correos_lector.CORREOS]:
        dif=0
        for asunto,rem,c in banco:
            vals=[m.cmd_sanitizar(c,1500,asunto,rem)["texto"] for m in mods]
            dif+=len(set(vals))>1
        print("banco",len(banco),dif)
    print("anexo",sum(u not in tests.sanear(c)["texto"] for c,u in tests.PERDIDOS),sum(u in tests.sanear(c)["texto"] for c,u in tests.NO_CORTADAS))

def cambios():
    def metodos(ref):
        arbol=ast.parse(git(ref,tests.__file__))
        return {(cl.name,f.name):ast.dump(f) for cl in arbol.body if isinstance(cl,ast.ClassDef)
                for f in cl.body if isinstance(f,ast.FunctionDef) and f.name.startswith("test_")}
    x,y=metodos("7379930"),metodos("eb4150f")
    cambiados=sorted(k for k in x.keys()&y.keys() if x[k]!=y[k])
    print("modificados",cambiados,"borrados",x.keys()-y.keys())
    for v in mods[1:]:
        tests.th=v
        for cl,n in cambiados+sorted(y.keys()-x.keys()):
            r=getattr(tests,cl)(n).run()
            print(v.__name__,n,len(r.failures),len(r.errors))
    tests.th=th

def tiempos():
    for s in ["De: Ana\nPara: Eva\nAsunto: Sala\n","De: Ana\nFecha: lunes\nAsunto: Sala\n","_____\nDe: Eva\nPara: Ana\nAsunto: Sala\n",
              "De: Eva\nPour : Ana\nSujet : X\n", "Mittente: Ana\n", "From: a\nDate: x\nSubject: y\nTo: b\n", "De: Eva\nDa: Ana\nVon: Luz\n",
              "De: a\n", "----- Mensaje reenviado -----\n","--- Message transféré ---\n", "Inicio del mensaje reenviado:\n", "De: Eva\nPara: Ana\nAsunto: Sala\n> una\n"]:
        c=(s*(100000//len(s)+1))[:100000]
        t=time.perf_counter();u=time.process_time()
        th.cmd_sanitizar(c)
        print("reloj/CPU",round(time.perf_counter()-t,4),round(time.process_time()-u,4),repr(s))
    print("blancos",round(tests.segundos("\n \n"*2700),4))

print(sys.version.split()[0])
for opcion in sys.argv[1:]:
    {"matriz":matriz,"ejemplos":ejemplos,"controles":controles,"cambios":cambios,"tiempos":tiempos}[opcion]()
