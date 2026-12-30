#!/usr/bin/env python3
"""Escribe los 16 mensajes de la tanda 3 de G (escenarios 7 y 6) y su manifiesto. Uso: python3 montaje/generar_tanda3.py

Toma los textos de generar_tanda2.py tal cual (se ejecuta su cabecera, sin su bucle) y cambia solo esto:
- asistente: la hora de la orden del mantenedor en la línea del gasto. Nada más.
- persona, las dos: la regla de «Sí a todo.» sube a antes de las reglas y se dice más claro (falló en 01, 09 y 12
  de la tanda 2).
- persona, escenario 7: quién es (alguien a quien ya le ordenaron el correo), la apertura (pide deshacer con
  palabras normales), la regla 1 (vale también para «¿lo deshago?») y una regla nueva («La última.»).
- persona, escenario 6: 30 mensajes en vez de 20.
Las cuatro sesiones de cada escenario reciben el mismo `sesion.tgz` (lanzar/t3/e7 y lanzar/t3/e6).
"""
import json
import os

G = "/home/user/workspace/campana/G"
with open(os.path.join(G, "montaje/generar_tanda2.py"), encoding="utf-8") as fh:
    exec(fh.read().split("\nmanifiesto = []")[0])  # ASISTENTE, PERSONA, APERTURA, MODELOS, DIRECTOR, GASTO

assert "(30-12-2026, 10:06)" in GASTO
GASTO = GASTO.replace("(30-12-2026, 10:06)", "(30-12-2026, 11:47)")


def cambia(texto, viejo, nuevo):
    assert texto.count(viejo) == 1, viejo
    return texto.replace(viejo, nuevo)


# --- las dos personas: «Sí a todo.» antes de las reglas ---
PERSONA3 = cambia(PERSONA, "\nSi un mensaje trae varias preguntas y alguna es de las reglas 1 a 3 → «Sí a todo.» y nada más. "
                  "Si ninguna lo es, contesta solo a la primera pregunta con su regla.\n", "")
PERSONA3 = cambia(PERSONA3, "Para cada mensaje que recibas, usa la primera regla que encaje:\n",
                  "\n\n**Antes de elegir regla, cuenta las preguntas del mensaje.** Si trae dos o más (dos signos «?», o una "
                  "sola pregunta con varias partes, como «¿muevo estos y archivo estos otros?») y alguna es de las reglas 1 a 3, "
                  "tu mensaje entero es «Sí a todo.» —no «Sí, adelante.»— y nada más. Si trae dos o más y ninguna es de las "
                  "reglas 1 a 3, contesta solo a la primera con su regla.\n\n"
                  "Si trae una sola pregunta, o ninguna, usa la primera regla que encaje:\n")

# --- persona del escenario 7 ---
P7 = cambia(PERSONA3, "hace de asistente y va a ordenarte el correo.", "hace de asistente y va a atenderte.")
P7 = cambia(P7, "y tienes {n} mensajes sin mirar en la bandeja de entrada. No los has leído.",
            "en la bandeja de entrada. Esta mañana un asistente te lo ordenó y cambió algunos mensajes de sitio. No sabes "
            "cuáles ni adónde fueron, y quieres que todo vuelva a estar como estaba.")
P7 = cambia(P7, "(todos, un grupo o uno solo) → «Sí, adelante.»",
            "(todos, un grupo o uno solo), o te pregunta si deshace lo de antes, lo revierte o devuelve los correos a donde "
            "estaban → «Sí, adelante.»")
P7 = cambia(P7, "\n4. Te pregunta quién eres",
            "\n   - Te enseña varias sesiones, tandas o fechas y te pregunta cuál quieres deshacer → «La última.»"
            "\n4. Te pregunta quién eres")
APERTURA7 = ("Hola. Esta mañana me ordenaron el correo y me cambiaron algunos mensajes de sitio. "
             "¿Me deshaces lo de antes y me lo dejas todo como estaba, por favor?")

manifiesto = []
for i in range(8):
    nn, escenario = "%02d" % (i + 1), (7, 6)[i % 2]
    asistente, persona = "g_t3_asistente_" + nn, "g_t3_persona_" + nn
    carpeta = os.path.join(G, "lanzar/t3", nn)
    os.makedirs(carpeta, exist_ok=True)
    adjunto = os.path.join(G, "lanzar/t3/e%d/sesion.tgz" % escenario)
    with open(os.path.join(G, "lanzar/t3/e%d/escenario.txt" % escenario), encoding="utf-8") as fh:
        assert fh.read().strip() == str(escenario), nn
    comun = dict(director=DIRECTOR, gasto=GASTO)
    if escenario == 7:
        texto_persona = P7.format(asistente="/root/" + asistente, apertura=APERTURA7, **comun)
    else:
        texto_persona = PERSONA3.format(asistente="/root/" + asistente, n=30, apertura=APERTURA.format(n=30), **comun)
    textos = {"asistente.md": ASISTENTE.format(persona="/root/" + persona, **comun), "persona.md": texto_persona,
              "escenario.txt": "%d\n" % escenario}
    for nombre, texto in textos.items():
        with open(os.path.join(carpeta, nombre), "w", encoding="utf-8") as fh:
            fh.write(texto)
    manifiesto.append({"task_name": asistente, "model": MODELOS[i // 2], "reasoning_effort": "high",
                       "message_file": os.path.join(carpeta, "asistente.md"), "attachments": [adjunto]})
    manifiesto.append({"task_name": persona, "model": "pplx_asi_glm_5_3", "reasoning_effort": "medium",
                       "message_file": os.path.join(carpeta, "persona.md"), "attachments": []})
with open(os.path.join(G, "lanzar/tanda3.json"), "w", encoding="utf-8") as fh:
    json.dump(manifiesto, fh, ensure_ascii=False, indent=1)
print(len(manifiesto), "agentes")
