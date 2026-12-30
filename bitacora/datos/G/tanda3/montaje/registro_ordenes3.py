"""Apunta la orden de Python que se va a ejecutar y la ejecuta sin cambiar nada (montaje de G, tanda 3: también lo llama `bin/osascript`; hasta 1200 caracteres por argumento).

Lo llama el envoltorio `bin/python3` (y `bin/python`): REAL registro_ordenes.py REAL [argumentos...].
Añade una línea a DIR/.registro/ordenes.jsonl y sustituye este proceso por el Python de verdad con los
mismos argumentos, entorno, directorio y entrada. No escribe en la salida ni en la de errores, no pasa
por osascript y, si no puede apuntar, ejecuta igual.
"""
import json
import os
import sys
import time

real, args = sys.argv[1], sys.argv[2:]
try:
    carpeta = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    linea = json.dumps({"t": round(time.time(), 3), "hora": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                        "pid": os.getpid(), "ppid": os.getppid(), "cwd": os.getcwd(),
                        "argv": [a if len(a) <= 1200 else a[:1200] + "…(+%d)" % (len(a) - 1200) for a in args]},
                       ensure_ascii=False)
    fd = os.open(os.path.join(carpeta, ".registro", "ordenes.jsonl"), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, (linea + "\n").encode("utf-8"))
    finally:
        os.close(fd)
except Exception:  # el registro nunca estorba a la orden
    pass
os.execv(real, [real] + args)
