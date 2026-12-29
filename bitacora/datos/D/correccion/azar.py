"""Azar: ¿lo escrito tras una marca explícita se pierde frente a main o b870b50? Cada línea lleva un número único."""
import random,sys,os,subprocess,types
sys.path.insert(0,os.getcwd())
import tests, triage_helpers as th
def load(ref):
    m=types.ModuleType(ref);m.__file__=th.__file__
    exec(subprocess.check_output(["git","show",ref+":"+os.path.relpath(m.__file__)]),vars(m));return m
M=[load("main"),load("7379930"),load("b870b50"),th]
from collections import Counter
rng=random.Random(8);c=Counter();ej=[]
marcas=["---------- Forwarded message ---------","-------- Mensaje reenviado --------","-------- Message transféré --------","Inicio del mensaje reenviado:"]
campos=["De: Ana","Fecha: lunes","Enviado el: lunes","Para: Eva","Asunto: Sala","Cc: Luz","De : Ana","Date : lundi","Pour : Eva","Sujet : Salle"]
aux=["Responder a: x","Responder a:"," eva@example.invalid"," en la sede central","Organización: Taller","Nota: z",""]
for _ in range(15000):
    cab=rng.sample(campos,rng.randint(1,6))
    for _ in range(rng.randint(0,7)):cab.insert(rng.randint(0,len(cab)),rng.choice(aux))
    cita=rng.random()<.4
    cuerpo=["DATO uno del plazo.","Firmado el viernes."] if not cita else ["> DATO uno","> dos","> tres"]
    l=rng.choice(([],["FYI"],["Te paso la convocatoria completa de la junta."]))+[rng.choice(marcas)]+cab+rng.choice(([],[""]))+cuerpo
    f=rng.choice(("t","br","p","divbr"))
    e=lambda x:x.replace(">","&gt;")
    s={"t":"\n".join(l),"br":"<div>"+"<br>\n".join(map(e,l))+"</div>","p":"\n".join("<p>"+e(x)+"</p>" for x in l),"divbr":"\n".join("<div>"+e(x)+"<br></div>" for x in l)}[f]
    k="".join(str(int("DATO" in m.cmd_sanitizar(s,3000)["texto"])) for m in M)
    c[("citado " if cita else "llano ")+("html " if f!="t" else "texto ")+k]+=1
    if k[3]=="0":ej.append((k,s))
print("main/7379930/b870b50/prototipo");[print(*x) for x in sorted(c.items())]
for x in sorted(ej,key=lambda x:(x[0][0]=="0",len(x[1])))[:5]:print(x)
rs=0
T=["Texto propio.","Hola.","","De: Eva","Fecha: lunes","Para: Ana","Asunto: Sala","El 3 de mayo Eva escribió:","-----Mensaje original-----"]+marcas[1:2]+marcas[3:]+["_______","> a","Responder a: x","--","Eva"]
for _ in range(15000):
    l=rng.choices(T,k=rng.randint(2,14));s=rng.choice(("\n","\n\n","<br>\n")).join(l);b=th.cmd_sanitizar(s,3000)["texto"]
    rs+=bool(b) and th.cmd_sanitizar(b,3000)["texto"]!=b
print("cambian al resanear",rs)
