"""Huella del texto saneado de los 132 correos inventados de los bancos actuales.

Sirve para comprobar que un cambio en el saneado no altera ni un carácter de
lo que hoy sale para esos correos (condición del paquete D). Desde la raíz
del repositorio:

    python bitacora/datos/0/huella_saneado.py

En `main` (59456ad, v3.28.22) imprime fbf2b22f12dc2a2c434d.
"""
import hashlib
import json
import sys

sys.path[:0] = ["plugins/email-triage/skills/email-triage/scripts", "scripts"]
import correos_ficticios  # noqa: E402
import correos_lector  # noqa: E402
import triage_helpers as th  # noqa: E402

huella = hashlib.sha256()
total = 0
for nombre, banco in (("120", correos_ficticios), ("lector", correos_lector)):
    for i, (_asunto, _remitente, cuerpo) in enumerate(banco.CORREOS, 1):
        r = th.cmd_sanitizar(cuerpo)
        huella.update(json.dumps([nombre, i, r["texto"], r["etiqueta"]], ensure_ascii=False).encode())
        total += 1
print("%d correos | huella %s" % (total, huella.hexdigest()[:20]))
