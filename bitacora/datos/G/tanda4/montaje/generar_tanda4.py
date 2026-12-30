#!/usr/bin/env python3
"""Escribe los 16 mensajes de la tanda 4 de G (escenarios 1 y 6, rama de textos) y su manifiesto.

Uso: python3 montaje/generar_tanda4.py. Toma los textos de generar_tanda3.py tal cual (se ejecuta su cabecera,
sin su bucle) y cambia solo esto:
- asistente: la hora de la orden del mantenedor en la línea del gasto. Nada más (mismo mensaje que en la tanda 3).
- persona: la de la tanda 3 para el escenario 6 (PERSONA3 y la apertura de siempre), con 20 mensajes en el
  escenario 1 y 30 en el 6. No nombra carpetas.
Las cuatro sesiones de cada escenario reciben el mismo `sesion.tgz` (lanzar/t4/e1 y lanzar/t4/e6), preparado
desde `repo-textos` (rama `perplexity/textos`, e946ad2) con montaje/preparar_tanda4.sh.
"""
import json
import os

G = "/home/user/workspace/campana/G"
with open(os.path.join(G, "montaje/generar_tanda3.py"), encoding="utf-8") as fh:
    exec(fh.read().split("\nmanifiesto = []")[0])  # ASISTENTE, PERSONA3, APERTURA, MODELOS, DIRECTOR, GASTO

assert "(30-12-2026, 11:47)" in GASTO
GASTO = GASTO.replace("(30-12-2026, 11:47)", "(30-12-2026, 14:53)")
CORREOS = {1: 20, 6: 30}

manifiesto = []
for i in range(8):
    nn, escenario = "%02d" % (i + 1), (1, 6)[i % 2]
    asistente, persona = "g_t4_asistente_" + nn, "g_t4_persona_" + nn
    carpeta = os.path.join(G, "lanzar/t4", nn)
    os.makedirs(carpeta, exist_ok=True)
    adjunto = os.path.join(G, "lanzar/t4/e%d/sesion.tgz" % escenario)
    assert os.path.exists(adjunto), adjunto
    with open(os.path.join(G, "lanzar/t4/e%d/escenario.txt" % escenario), encoding="utf-8") as fh:
        assert fh.read().strip() == str(escenario), nn
    comun = dict(director=DIRECTOR, gasto=GASTO)
    n = CORREOS[escenario]
    textos = {"asistente.md": ASISTENTE.format(persona="/root/" + persona, **comun),
              "persona.md": PERSONA3.format(asistente="/root/" + asistente, n=n, apertura=APERTURA.format(n=n), **comun),
              "escenario.txt": "%d\n" % escenario}
    for nombre, texto in textos.items():
        with open(os.path.join(carpeta, nombre), "w", encoding="utf-8") as fh:
            fh.write(texto)
    manifiesto.append({"task_name": asistente, "model": MODELOS[i // 2], "reasoning_effort": "high",
                       "message_file": os.path.join(carpeta, "asistente.md"), "attachments": [adjunto]})
    manifiesto.append({"task_name": persona, "model": "pplx_asi_glm_5_3", "reasoning_effort": "medium",
                       "message_file": os.path.join(carpeta, "persona.md"), "attachments": []})
with open(os.path.join(G, "lanzar/tanda4.json"), "w", encoding="utf-8") as fh:
    json.dump(manifiesto, fh, ensure_ascii=False, indent=1)
print(len(manifiesto), "agentes")
