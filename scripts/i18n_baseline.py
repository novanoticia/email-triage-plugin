#!/usr/bin/env python3
"""Línea base del idioma por defecto: hash por línea de los ficheros originales.

Se genera en el commit base y se compara tras cada tarea. La base solo se mueve
cuando el original en español cambia A PROPÓSITO (v3.15.0: interfaz de revisión;
antes 2c98507), en un commit propio que lo explique:
quitando los bloques `<!-- i18n:inicio -->`..`<!-- i18n:fin -->` (más la línea en
blanco que los sigue), cada fichero original debe tener las mismas líneas.
Los tokens de versión se normalizan: el bump de versión es la única excepción.
"""
import fnmatch
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = "plugins/email-triage/skills/email-triage"
RUTA_BASE = os.path.join(RAIZ, "tests", "i18n", "linea_base.json")
INI = "<!-- i18n:inicio -->"
FIN = "<!-- i18n:fin -->"
COMMIT_BASE = "65d4e12"   # textos caducados y nombre rellenado (v3.28.28); antes 1537de7, 6fdbad7, 3172f07, deceddc, da3e9f5, 081efcf, 2f5571e, 0de22b0, 3f110cb, 31b3973, aadb2bb, 9090c2f, a593b65, a5f6cb3, 88b5074, 95ef72a, 6bf3083, d2f9821, d11784f, 175b19d, bbb10fc, 180a3e1, e50e02f, ad700b9, c508d68, 9dfc560, 88f5863, ffeeefe, 1c950ff, bb1b797, 3b67e96, 667d49b, 56e0ae1, 07390e4, c3fc708, 1359f01, 388de94, 53df623, 0b287b5, 739a9fc, 2c860dd, 6a08a5a, 59fe468, af30744, 0b05b66, 14280b0, 1ca2c2e, 8b8581f, ba852be, 33100ee, 3e26fa9, 6ccbb76, e095cfc, c7b99d9, 3bdcd4b, 99b875d, bf46582, 9453331, b622be4, d5f7c34, f8b9794, 6fc3a30, b688dc1, aa16202, 0d5ff3c, f6e5f94, fa3ce89, a45b185, a924df1, d866900, 5d375ab, 0d4cfd4, 30a8fd0, c9ab926, e755380, 23ee319, 52fc6f7, 678d0d1, 7db4cc0, 51c9cbc, ee67ffa, 9d1f8ec, cdb41e4, f896bbd, 562524e, 5a8f456, ed9d5cc, 4d7b1e0, bf6f8e0, 9091acc, 4f0cf59, 09633bb, 5c94ebd, b406427, 7bc8efb, 680215c, a001836, 6506820, c21f9ab, a3f01b7, a43dbdb, 1c79db1, 910c8bd, 0079f0a, e5c27e6, 55fdf44, 93da4e7, c552949, f384851, 89112cc, f8f19cf, a799da8, f861ab0, 34a86e6, 3a16e06, 8dab63f, 078a1de, de73dbe, 2db78b4, 3a2827b, 852907a, 3c6d451, ba54fde, 4323ac3, 7fb4742, 7661973, 3916df3, e95ac7b, b8e2a73, cb5ecad, 045b6c8, 05c9ac6, 3dd4e3f, bbe076d, 6cf9b8a, 971fb8c, fd0a9da, b166c93, fb9e1aa, fba1149, 06696e6, caf7ae6, 86966cd, fec6bd2, 62d5565, 9705f20, fd037bc, 55c5df3, 119247d, 5b2e619, 66592e4, 91d8893, 85c7aa0, 7233e8a, 059a169, c081ba1, a40f4b7, 4a9bebc, ff69610, 9110876, 350ab1f, 15bcbae, 0cce6ef, 44e7ae1, 0612492, ab67be2, 0c37cba, 3be8426, a311ff7, da82e9f, c9fc0f0
# Lookarounds en vez de \b: «v3.13» no tiene límite de palabra entre «v» y «3».
# Cualquier parche (3.14.N) se normaliza: enumerar parches ([05], [015]…) rompía la
# línea base en cada bump. El menor se acota a dos cifras, 3.10–3.99, a propósito:
# así un «3.5» del texto no se toma por versión. Hasta v3.19.1 se acotaba a 3.1x,
# y el primer bump a 3.20 habría roto la línea base en todos los ficheros.
_RE_VERSION = re.compile(r"(?<![\d.])3\.[1-9]\d(?:\.\d+)?(?!\d)")
PATRONES = [f"{SKILL}/SKILL.md", f"{SKILL}/config.yaml", f"{SKILL}/config-veloz.yaml",
            "plugins/email-triage/commands/triage.md",
            f"{SKILL}/references/*", f"{SKILL}/scripts/*.py"]


def _git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, check=True, capture_output=True).stdout


def listar_ficheros(commit=None):
    """Ficheros del original que se vigilan: en el árbol de trabajo o en un commit."""
    if commit is None:
        salida = []
        for p in PATRONES:
            salida += sorted(os.path.relpath(f, RAIZ) for f in glob.glob(os.path.join(RAIZ, p)))
        return salida
    nombres = _git("ls-tree", "-r", "--name-only", commit).decode("utf-8").splitlines()
    return sorted(n for n in nombres if any(fnmatch.fnmatchcase(n, p) for p in PATRONES))


FICHEROS = listar_ficheros()


def quitar_bloques(lineas):
    """Quita cada bloque i18n y UNA línea en blanco posterior. Falla si está desbalanceado."""
    salida, i = [], 0
    while i < len(lineas):
        if lineas[i].strip() == INI:
            j = i + 1
            while j < len(lineas) and lineas[j].strip() != FIN:
                if lineas[j].strip() == INI:
                    raise ValueError("bloque i18n anidado")
                j += 1
            if j >= len(lineas):
                raise ValueError("bloque i18n sin cerrar")
            i = j + 1
            if i < len(lineas) and lineas[i].strip() == "":
                i += 1
            continue
        if lineas[i].strip() == FIN:
            raise ValueError("marcador de fin sin inicio")
        salida.append(lineas[i])
        i += 1
    return salida


def hash_linea(linea):
    return hashlib.sha1(_RE_VERSION.sub("<V>", linea).encode("utf-8")).hexdigest()


def hashes_de_texto(texto):
    return [hash_linea(l) for l in quitar_bloques(texto.split("\n"))]


def hashes_de(ruta):
    with open(ruta, encoding="utf-8") as f:
        return hashes_de_texto(f.read())


def calcular(commit=None):
    """Hashes por línea del árbol de trabajo o, con `commit`, del original en ese commit."""
    base = {"commit_base": commit or COMMIT_BASE, "ficheros": {}}
    for rel in listar_ficheros(commit):
        if commit is None:
            base["ficheros"][rel] = hashes_de(os.path.join(RAIZ, rel))
        else:
            base["ficheros"][rel] = hashes_de_texto(_git("show", f"{commit}:{rel}").decode("utf-8"))
    return base


def generar():
    """La línea base sale SIEMPRE del commit base (git), no del árbol de trabajo."""
    base = calcular(commit=COMMIT_BASE)
    os.makedirs(os.path.dirname(RUTA_BASE), exist_ok=True)
    with open(RUTA_BASE, "w", encoding="utf-8") as f:
        json.dump(base, f, indent=0)
    print(f"OK: línea base de {len(base['ficheros'])} ficheros (commit {COMMIT_BASE}) -> {RUTA_BASE}")


if __name__ == "__main__":
    if sys.argv[1:] == ["generar"]:
        generar()
    else:
        print("uso: i18n_baseline.py generar")
        sys.exit(2)
