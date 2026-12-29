"""Sabotea o retoca un clon y corre los tests de mutación. sabotajes.py REPO [REV_DE_TESTS]
FALLA: el cambio rompe algo y algún test debe caer. PASA: es inocuo o un arreglo posible y no debe caer ninguno."""
import os, re, subprocess, sys, tempfile, shutil
repo=os.path.abspath(sys.argv[1]); rev=sys.argv[2] if len(sys.argv)>2 else None
REL="plugins/email-triage/skills/email-triage/scripts/triage_helpers.py"
FIN="\n\n"
def alfinal(x): return lambda s: s.replace('\nif __name__ == "__main__":', FIN+x+'\n\nif __name__ == "__main__":',1)
def cambia(a,b):
    def f(s): assert a in s,a; return s.replace(a,b)
    return f
SAN='_o=cmd_sanitizar\ndef cmd_sanitizar(t,*a,**k):\n    r=_o(t,*a,**k)\n    if "\\n--\\n" in t: r["texto"]=%s\n    return r'
C=[("FALLA","recibo devuelto vacío",cambia('(resultados as text)','\\"\\"') ),
("PASA","espacio doble en el script",cambia('set resultados to {}','set  resultados to {}')),
("FALLA","cerrar-lote dice ok sin escribir",alfinal('_c=cmd_cerrar_lote\ndef cmd_cerrar_lote(r,d):\n    import json\n    s=open(r).read() if os.path.exists(r) else ""\n    return {"ok":True} if "telemetr" in s else _c(r,d)')),
("FALLA","al conservar la firma solo queda la última línea",alfinal(SAN%'r["texto"] if "firma" in r["cortes"]["tipos"] else t.split("\\n")[-1]')),
("FALLA","al cortar la firma se pierde el cuerpo",alfinal(SAN%'"" if "firma" in r["cortes"]["tipos"] else r["texto"]')),
("PASA","ignorados en otro orden",alfinal('_s=cmd_scoring\ndef cmd_scoring(*a,**k):\n    r=_s(*a,**k)\n    if isinstance(r.get("ignorados"),list): r["ignorados"]=r["ignorados"][::-1]\n    return r')),
("PASA","siete intentos en vez de cinco",cambia("for _ in range(5):\n        try:\n            acceso","for _ in range(7):\n        try:\n            acceso")),
("PASA","#1013: mirar el inodo aunque no haya bloqueo",cambia("if lock is not None and not _fd_apunta_a","if not _fd_apunta_a")),
("PASA","#1013: negarse a registrar sin bloqueo",cambia("            if cierre:\n                if lock is None:","            if lock is None:\n                return {\"ok\": False, \"error\": \"sin bloqueo\"}\n            if cierre:\n                if lock is None:")),
("PASA","#995: no tocar los permisos de la carpeta actual",cambia('        _asegurar_dir_privado(directorio)\n    except OSError as e:\n        return {"ok": False, "error": "no se pudo preparar %s: %s" % (ruta, e)}\n    # Reabrir','        if directorio != ".":\n            _asegurar_dir_privado(directorio)\n    except OSError as e:\n        return {"ok": False, "error": "no se pudo preparar %s: %s" % (ruta, e)}\n    # Reabrir'))]
with tempfile.TemporaryDirectory() as d:
    c=d+"/r"; subprocess.run(["git","clone","-q",repo,c],check=True)
    if rev: subprocess.run(["git","-C",c,"checkout","-q",rev,"--","tests"],check=True)
    else:
        for t in os.listdir(repo+"/tests"):
            if t.startswith("test_mutacion"): shutil.copy(repo+"/tests/"+t,c+"/tests/"+t)
    src=open(c+"/"+REL,encoding="utf-8").read()
    for q,n,f in [("PASA","sin cambios",lambda s:s)]+C:
        try: nuevo=f(src)
        except AssertionError as e: print("NO APLICA",n,e); continue
        open(c+"/"+REL,"w",encoding="utf-8").write(nuevo)
        env={**os.environ,"EMAIL_TRIAGE_HOME":tempfile.mkdtemp(dir=d),"PYTHONDONTWRITEBYTECODE":"1"}
        p=subprocess.run([sys.executable,"-m","unittest"]+["tests.test_mutacion_"+x for x in("mover","registro","saneado","scoring")],cwd=c,env=env,capture_output=True,text=True)
        r="PASA" if p.returncode==0 else "FALLA"
        caen=sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)",p.stderr,re.M)))
        print("bien" if r==q else "MAL ","· esperado",q,"·",n,"·",", ".join(caen)[:150],flush=True)
