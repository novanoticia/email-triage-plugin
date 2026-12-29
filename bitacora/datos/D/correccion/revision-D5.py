"""Comprobaciones de la ronda 5, desde rev-D, sin editar el plugin."""
import os,sys,subprocess,types,time
from unittest.mock import patch
sys.path.insert(0,os.getcwd())
import tests.test_saneado_cortes as tt
import triage_helpers as th
def load(ref):
    m=types.ModuleType(ref);m.__file__=th.__file__
    exec(subprocess.check_output(["git","show",ref+":"+os.path.relpath(m.__file__)]),vars(m))
    return m
mods=[load("main"),load("c8d3d4a"),th,load("a4594e8")]
sin=mods[-1]._cabecera
mods[-1]._cabecera=lambda lineas,i,margen=0:sin(lineas,i,0)
marca="-------- Mensaje reenviado --------\n"
cab="De: Eva\nFecha: martes\nPara: Ana\nAsunto: Reserva\n"
nuevo="Confirma la reunión del viernes en la sala dos.\n"
viejo="ANTIGUO: queda anulada la reunión del viernes."
cita="El 3 de mayo Eva escribió:\nAsunto: Anulación\n"+viejo
for k,c in [
    ("normal",marca+cab+"\n"+nuevo+"\n"+cita),
    ("sin-asunto",marca+cab+"\n"+nuevo+"\n"+cita.replace("Asunto: Anulación\n","")),
    ("frontera5",marca+cab+nuevo+"Texto.\n"*3+cita),
    ("frontera6",marca+cab+nuevo+"Texto.\n"*4+cita),
    ("sin-de",marca+nuevo+"From: Ana <ana@example.invalid>\nDate: Monday\nTo: Eva\nSubject: Room\n"+viejo),
    ("con-de",marca+cab+nuevo+"From: Ana <ana@example.invalid>\nDate: Monday\nTo: Eva\nSubject: Room\n"+viejo),
    ("aux5",marca+"Nota: x\n"*5+cab+nuevo),
    ("aux6",marca+"Nota: x\n"*6+cab+nuevo)]:
    rr=[m.cmd_sanitizar(c) for m in mods]
    print(k,"antiguo","".join(str(int(viejo in r["texto"])) for r in rr),
          "propio","".join(str(int(nuevo.strip() in r["texto"])) for r in rr),rr[2]["cortes"])
fn=tt.sanear
def pierde(c,*args):
    r=fn(c,*args)
    if c.startswith("x"*30+"\u200b\n"):
        r["texto"]=r["texto"].replace("x"*30,"",1).lstrip()
    return r
for variante in (fn,pierde):
    with patch.object(tt,"sanear",variante):
        r=tt.TestRevision("test_d13_el_comentario_se_mide_ya_limpio").run()
        print("D13",variante.__name__,len(r.failures),len(r.errors))
for fuente in (marca+"x\n"*5+cab,marca+cab+nuevo+cita+"\n",marca+"x\n"*5+cab+"> Uno\n> Dos\n> Tres\n"):
    c=(fuente*(1+100000//len(fuente)))[:100000]
    for m in mods[:3]:
        t=time.perf_counter()
        m.cmd_sanitizar(c)
        print("reloj",m.__name__,round(time.perf_counter()-t,4))
