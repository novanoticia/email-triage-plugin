#!/usr/bin/env python3
"""Mide modelos SIN API: los veredictos los escriben subagentes en ficheros.

Herramienta de desarrollo (no se distribuye con el plugin). `exportar` deja un
encargo por lote de correos INVENTADOS; un subagente lo responde en JSON;
`importar` pasa las respuestas por los mismos frenos que un evaluador externo
(esquema, evidencias, eco, dudas, plantilla) y guarda los veredictos aceptados
en el formato de `simular_scoring.py`. Sin red, sin claves y sin tocar
~/.email-triage. Desde la raíz del repositorio:

    python3 scripts/medir_delegado.py exportar DIR [--banco lector|v2] [--ids 1-40] [--lote 10] [--semilla 1]
    python3 scripts/medir_delegado.py importar DIR MODELO --guardar RUTA.json
    python3 scripts/simular_scoring.py RUTA.json --pasada 0

El subagente recibe DIR/instrucciones.md y DIR/encargos/lote-NN.md, nada más, y
escribe DIR/respuestas/MODELO/pasada-N/lote-NN.json.
"""
import argparse
import collections
import copy
import glob
import json
import os
import random
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(RAIZ, "plugins/email-triage/skills/email-triage")
sys.path[:0] = [os.path.join(SKILL, "scripts"), os.path.join(RAIZ, "scripts")]
import yaml  # noqa: E402
import correos_ficticios  # noqa: E402
import correos_lector  # noqa: E402
import correos_v2  # noqa: E402
import evaluadores as ev  # noqa: E402
import simular_scoring  # noqa: E402

BANCOS = {"120": correos_ficticios, "lector": correos_lector, "v2": correos_v2}
POR_INVOCACION = 40  # el núcleo admite 50 correos como mucho por llamada


def rangos(texto):
    """«5,49,81-84» -> [5, 49, 81, 82, 83, 84]. Nunca vacío: `preparar` lo tomaría por el banco entero."""
    ids = []
    for parte in filter(None, texto.split(",")):
        desde, _, hasta = parte.partition("-")
        tramo = range(int(desde), int(hasta or desde) + 1)
        if not tramo:
            sys.exit("--ids %s: el rango va al revés (no se ha creado nada)" % parte)
        ids += tramo
    if not ids:
        sys.exit("--ids no elige ningún correo (no se ha creado nada)")
    return ids


def preparar(nombre, ids):
    banco = BANCOS[nombre]
    ids = ids or list(range(1, len(banco.CORREOS) + 1))
    lotes = []
    for d in range(0, len(ids), POR_INVOCACION):
        lote = ev.preparar({"perfil_minimo": banco.PERFIL, "emails": [
            dict(zip(("asunto", "remitente", "cuerpo"), banco.CORREOS[i - 1]), id=str(i))
            for i in ids[d:d + POR_INVOCACION]]})
        for e in lote["emails"]:
            e["control"] = correos_ficticios.control(banco.ESPERADOS[int(e["id"]) - 1][1])
            e["contexto_suficiente"] = True
        lotes.append(lote)
    return lotes, banco


def exportar(a, cfg):
    carpeta = os.path.join(a.dir, "encargos")
    if os.path.isdir(carpeta) and any(f.startswith("lote-") for f in os.listdir(carpeta)):
        sys.exit("%s ya tiene encargos: exporta a otra carpeta (no se ha cambiado nada)" % a.dir)
    ids = [] if a.ids is None else rangos(a.ids)  # [] en banco.json: el banco entero
    lotes, banco = preparar(a.banco, ids)
    filas = [e for lote in lotes for e in lote["emails"]]
    random.Random(a.semilla).shuffle(filas)
    os.makedirs(os.path.join(a.dir, "encargos"), exist_ok=True)
    with open(os.path.join(a.dir, "banco.json"), "w", encoding="utf-8") as fh:
        json.dump({"banco": a.banco, "ids": ids}, fh)
    with open(os.path.join(a.dir, "instrucciones.md"), "w", encoding="utf-8") as fh:
        fh.write(ev.sistema(cfg, banco.PERFIL)
                 + "\n\nEste encargo trae VARIOS correos: donde arriba dice «una sola evaluación», aquí es una "
                   "fila por correo, con su id, en `evaluaciones`. Evalúa cada uno por separado, sin "
                   "compararlos. Responde SOLO con un JSON que cumpla este esquema:\n"
                 + json.dumps(ev.esquema_evaluador(cfg), ensure_ascii=False))
    partes = [filas[d:d + a.lote] for d in range(0, len(filas), a.lote)]
    for n, parte in enumerate(partes, 1):
        with open(os.path.join(a.dir, "encargos", "lote-%02d.md" % n), "w", encoding="utf-8") as fh:
            fh.write("\n".join(ev.mensajes(cfg, banco.PERFIL, e, "")[1]["content"] for e in parte))
    print("%d correos en %d encargos" % (len(filas), len(partes)))


class _Objeto(dict):
    """Conserva las claves repetidas al volver a escribirse: así las ve el freno del plugin."""

    def __init__(self, pares):
        super().__init__(pares)
        self.pares = pares

    def items(self):
        return self.pares


def leer_pasada(carpeta):
    """(filas por id, lo demás que traía el sobre de cada una): los frenos ven la respuesta entera."""
    filas, de_mas = collections.defaultdict(list), {}
    for ruta in sorted(glob.glob(os.path.join(carpeta, "*.json"))):
        try:
            with open(ruta, encoding="utf-8") as fh:
                sobre = json.load(fh, object_pairs_hook=_Objeto)
            ultima = sobre["evaluaciones"]
            listas = [p for p in sobre.pares if p[0] == "evaluaciones" and isinstance(p[1], list)]
            if not listas:
                raise TypeError(type(ultima))
            resto = [p for p in sobre.pares if p is not listas[0]]
            for fila in (f for _, lista in listas for f in lista):
                try:
                    ident = str(fila["id"])
                except (KeyError, TypeError) as exc:
                    print("respuesta ilegible: %s (%s)" % (ruta, type(exc).__name__))
                    continue
                filas[ident].append(fila)
                if resto:
                    de_mas[ident] = resto
        except (ValueError, KeyError, TypeError) as exc:
            print("respuesta ilegible: %s (%s)" % (ruta, type(exc).__name__))
    return filas, de_mas


def importar(a, cfg):
    with open(os.path.join(a.dir, "banco.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    lotes, banco = preparar(meta["banco"], meta["ids"])
    # «apple» solo porque es el adaptador sin clave: el transporte de abajo no usa red.
    capa = {"activo": True, "acepta_envio_datos": True, "modo": "hibrido", "proveedor": "apple",
            "max_llamadas": POR_INVOCACION}
    pasadas, motivos = [], collections.Counter()
    for carpeta in sorted(glob.glob(os.path.join(a.dir, "respuestas", a.modelo, "pasada-*"))):
        filas, de_mas = leer_pasada(carpeta)

        def transporte(body, key, timeout, filas=filas, de_mas=de_mas):
            ident = re.search(r'"id": "(\d+)"', body["messages"][1]["content"]).group(1)
            texto = json.dumps(_Objeto([("evaluaciones", filas.get(ident, []))] + de_mas.get(ident, [])),
                               ensure_ascii=False)
            return {"model": "pcc", "usage": {"prompt_tokens": 1, "completion_tokens": 1},
                    "choices": [{"finish_reason": "stop", "message": {"content": texto}}]}

        salidas = [ev.evaluar(copy.deepcopy(lote), cfg, capa, transporte) for lote in lotes]
        motivos.update(f["motivo"] for s in salidas for f in s["resultados"])
        for ident in set(filas) - {e["id"] for lote in lotes for e in lote["emails"]}:
            motivos.update(["ids_inesperados"] * len(filas[ident]))  # nadie preguntó por ellos
        pasadas.append(salidas)
    n = simular_scoring.guardar(a.guardar, a.modelo, pasadas, banco.ESPERADOS, banco=meta["banco"])
    print("pasadas: %d | veredictos aceptados: %d | motivos: %s" % (len(pasadas), n, dict(motivos)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("exportar")
    e.add_argument("dir")
    e.add_argument("--banco", choices=sorted(BANCOS), default="120")
    e.add_argument("--ids", help="por defecto, el banco entero")
    e.add_argument("--lote", type=int, default=10)
    e.add_argument("--semilla", type=int, default=1)
    i = sub.add_parser("importar")
    i.add_argument("dir")
    i.add_argument("modelo")
    i.add_argument("--guardar", required=True)
    a = ap.parse_args()
    with open(os.path.join(SKILL, "config.yaml"), encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    {"exportar": exportar, "importar": importar}[a.orden](a, cfg)


if __name__ == "__main__":
    main()
