"""Ronda 6, desde rev-D. El banco y los ejemplos solo contienen datos sintéticos."""
import runpy
globals().update(runpy.run_path("../informes/revision-D4.py"))
mm=[*mods[:2],load("a4594e8"),load("dbf8e87"),th]
def probar(nombre,c,marca):
    rr=[m.cmd_sanitizar(c) for m in mm]
    print(nombre,"".join(str(int(marca in r["texto"])) for r in rr),rr[-1]["cortes"],repr(rr[-1]["texto"]))
    assert th.cmd_sanitizar(rr[-1]["texto"])["texto"]==rr[-1]["texto"]
for k,aux in [("partido",["Responder a:"," eva@example.invalid"]),("entero",["Responder a: eva@example.invalid"])]:
    l=[p,t,*aux,*e,dato]
    probar(k+" T","\n".join(l),"PRESUPUESTO")
    probar(k+" H","<div>"+"<br>\n".join(l)+"</div>","PRESUPUESTO")
intro="<div>"+p+"<br>\n"
atr='El 3 de mayo <a href="mailto:eva@example.invalid">Eva</a> escribió:'
viejo="<blockquote>ANTIGUO: sala cancelada.</blockquote></div>"
for k,fin in [("br","<br>"),("salto","<br>\n")]:
    probar(k,intro+atr+fin+viejo,"ANTIGUO")
for k,br in [("sin-br",""),("con-br","<br>")]:
    probar(k,intro+"El 3 de mayo Eva escribió:"+br+"\n&gt; uno<br>\nRespuesta propia: aprobado.</div>","Respuesta propia")
bancos=correos_ficticios.CORREOS+correos_lector.CORREOS
res=[[m.cmd_sanitizar(c,1500,asunto,rem) for m in mods] for asunto,rem,c in bancos]
print("bancos",len(res),"S0 positivos",[sum(rr[j]["injection"] for rr in res) for j in range(3)],
      "S0 divergencias",sum(len({r["injection"] for r in rr})>1 for rr in res),
      "resaneado cambia",sum(th.cmd_sanitizar(rr[-1]["texto"],1500)["texto"]!=rr[-1]["texto"] for rr in res))
for k,b in [("reenvio","<br>\n".join([p,t,*e,dato,""])),("cita",intro+atr+"<br>"+viejo+"\n"),("muchos","<br>\n"),("campos","De: a<br>\n")]:
    c="<div>"+(b*(1+100000//len(b)))[:99989]+"</div>"
    assert len(c)==100000
    for m in mods:
        t0=time.perf_counter(); t1=time.process_time()
        m.cmd_sanitizar(c)
        print("reloj/CPU",k,m.__name__,round(time.perf_counter()-t0,4),round(time.process_time()-t1,4))
