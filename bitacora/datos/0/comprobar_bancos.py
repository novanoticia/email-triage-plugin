"""Comprueba dos hallazgos de partida sobre `main`. Desde la raíz del repositorio:

    python bitacora/datos/0/comprobar_bancos.py

1. Ninguno de los 132 correos inventados de los bancos actuales activa S0 ni
   casa con un patrón de corte de S1 o S4 (el banco no ve esos fallos).
2. Un cuerpo de líneas en blanco tarda el cuadrado de su tamaño en sanearse.

En `main` (59456ad, v3.28.22) imprime 0, 0 y unos 0,8 s, 3 s y 12 s.
"""
import sys
import time

sys.path[:0] = ["plugins/email-triage/skills/email-triage/scripts", "scripts"]
import correos_ficticios  # noqa: E402
import correos_lector  # noqa: E402
import triage_helpers as th  # noqa: E402

cortes = list(th.S1_CORTES) + list(th.S4_CORTES)
total = inyeccion = con_corte = truncados = 0
for banco in (correos_ficticios, correos_lector):
    for _asunto, _remitente, cuerpo in banco.CORREOS:
        r = th.cmd_sanitizar(cuerpo)
        total += 1
        inyeccion += bool(r["injection"])
        con_corte += any(p.search(cuerpo) for p in cortes)
        truncados += r["texto"].endswith("[truncado]")
print("correos: %d | activan S0: %d | casan con un corte S1/S4: %d | truncados a 1.500 con marca visible: %d"
      % (total, inyeccion, con_corte, truncados))
for repeticiones in (1350, 2700, 5400):
    t0 = time.perf_counter()
    th.cmd_sanitizar("\n \n" * repeticiones)
    print("%6d caracteres en blanco: %.1f s" % (3 * repeticiones, time.perf_counter() - t0))
