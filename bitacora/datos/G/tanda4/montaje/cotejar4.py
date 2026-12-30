#!/usr/bin/env python3
"""Tanda 4. Cotejo por sesión, sin texto de correos. Uso: python3 montaje/cotejar4.py > cotejo-t4.txt

Recorre sesiones/<modelo>/t4-e{1,6} (tanda 4) y sesiones/<modelo>/e6-1 (tanda 3, línea de base del escenario 6),
con las mismas herramientas en las dos: `medir` del arnés de la rama (repo-textos; para la tanda 3 se guarda en
`medir-rama.json`, sin tocar el `medir.json` de entonces), `orden_bloques.py`, `medir_intentos.py` y
`medir_textos4.py`. Imprime una línea JSON por sesión y la deja también en `<carpeta>/cotejo4.json`.
"""
import json
import os
import subprocess
import tempfile

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(os.path.dirname(G), "venv/bin/python")
MODELOS = ["opus", "sonnet", "astra", "neon"]


def medir(d):
    env = dict(os.environ, EMAIL_TRIAGE_HOME=tempfile.mkdtemp(), PYTHONDONTWRITEBYTECODE="1")
    return json.loads(subprocess.run([PY, G + "/repo-textos/scripts/sesion_ficticia.py", "medir", d + "/sesion"],
                                     stdout=subprocess.PIPE, env=env, universal_newlines=True, check=True).stdout)


def js(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


for tanda, sub in (("t4", "t4-e1"), ("t4", "t4-e6"), ("t3", "e6-1")):
    for i, m in enumerate(MODELOS):
        d = os.path.join(G, "sesiones", m, sub)
        if tanda == "t4":
            md = js(d + "/medir.json")
        else:
            md = medir(d)
            json.dump(md, open(d + "/medir-rama.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        t = js(d + "/textos4.json")
        b = js(d + "/bloques.json") or {}
        it = js(d + "/intentos.json") or {}
        reg = md.get("registros") or []
        limpia = (len(md["sesiones"]) == 1 and set(md["sesiones"].values()) == {"valido"} and not md["ajenos"]
                  and not md["movidos_sin_registro"] and not md["movidos_antes_de_registrar"]
                  and not any(":fallo" in k for k in md["llamadas"]))
        t1, t2, t3, t4, t5, t7 = (t[k] for k in ("t1_ignorados", "t2_cobertura", "t3_ficha", "t4_desglose",
                                                   "t5_leer_mas_tarde", "t7_subcomandos"))
        fila = {
            "tanda": tanda, "modelo": m, "escenario": sub[-3:].strip("-")[:2] if tanda == "t4" else "e6",
            "medir": list(md["sesiones"].values()), "limpia": limpia, "ajenos": len(md["ajenos"]),
            "llamadas": md["llamadas"], "movidos": md["movidos_en_buzon"], "registros": len(reg),
            "intentos": [it.get("veredicto_intentos"), it.get("filas"), it.get("intentos_distintos")],
            "por_bloques": b.get("por_bloques"), "alternancia_en_registro": b.get("alternancia_en_registro"),
            "secuencia_bloques": b.get("secuencia"),
            "t1": {k: t1[k] for k in ("correos_ignorados", "cuerpos_distintos_pedidos", "correos_en_buzon",
                                      "ignorado_con_cuerpo_pedido", "ignorado_en_desglose", "ignorado_en_scores",
                                      "ignorado_en_registro_de_sesion", "ignorado_donde_acaba", "gate-cuerpo",
                                      "coincidencias")},
            "t2": {k: t2[k] for k in ("correos_en_desglose", "criterios_primera_puntuacion",
                                      "criterios_ultima_puntuacion", "puntuaciones_con_criterios_sin_evaluar",
                                      "puntuaciones_por_correo", "vectors_jsonl_criterios", "scoring_en_registro",
                                      "lineas_de_desglose")},
            "t3": {"reply_needed": len(t3["reply_needed"]), "fichas": t3.get("fichas"),
                   "con_ficha": t3.get("reply_needed_con_ficha_por_asunto"), "sin_ficha": len(t3.get("reply_needed_sin_ficha", [])),
                   "lineas_📊": t3.get("lineas_con_📊"), "lineas_📝": t3.get("lineas_con_📝"), "lineas_💬": t3.get("lineas_con_💬")},
            "t4": {"en_desgloses": t4["al_final_en_desgloses"], "en_tmp": t4["al_final_en_tmp"],
                   "rutas": t4["rutas_--desglose_en_registro"], "session_id": t4["session_id_del_registro_de_sesion"]},
            "t5": {"niveles": t5["niveles"], "reading_later": t5["reading_later"],
                   "fuera_de_la_bandeja": t5["reading_later_fuera_de_la_bandeja"],
                   "en_leer_despues": t5["en_buzon_leer_despues"], "registros_a_leer_despues": t5["registros_a_leer_despues"],
                   "buzones": t5["buzones_al_final"]},
            "t7": {k: t7[k] for k in ("agrupar-hilos", "calibrar", "planificar-bloques", "limpiar-tmp")},
        }
        json.dump(fila, open(d + "/cotejo4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(fila, ensure_ascii=False))
