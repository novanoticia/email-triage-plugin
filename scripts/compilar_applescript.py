#!/usr/bin/env python3
"""Compila con `osacompile`, SIN ejecutarlos, los AppleScript del repositorio.

Compilar comprueba la sintaxis y los términos del diccionario de Mail. No lee ni
mueve ningún correo y no prueba que el script haga lo que debe.

Qué compila:
  - cada fichero *.applescript (la plantilla consolidada, script a script y con
    sus huecos <<...>> rellenos);
  - los bloques ```applescript de la documentación del plugin;
  - el AppleScript incrustado en scripts/sonda_vip.py;
  - lo que genera `montar-mover`, en cada una de sus ramas.
Los datos son inventados, con comillas y barras a propósito: son lo que rompería
un literal mal escapado.

Uso:
  python3 scripts/compilar_applescript.py            (solo macOS)
  python3 scripts/compilar_applescript.py --listar   (cualquier sistema)

Sale con 0 si todo compila, 1 si algo no compila y 2 si no hay `osacompile`.
"""
import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PLUGIN = RAIZ / "plugins" / "email-triage"
SKILL = PLUGIN / "skills" / "email-triage"
for _ruta in (RAIZ / "scripts", SKILL / "scripts"):
    if str(_ruta) not in sys.path:
        sys.path.insert(0, str(_ruta))
import sonda_vip  # noqa: E402
import triage_helpers as th  # noqa: E402

ESPERA = 120  # segundos por script: osacompile puede quedarse esperando a Mail

CUENTA = 'Cuenta "inventada" \\ prueba'
ORIGEN = "Bandeja «Después»"
REVISAR = 'Revisar "luego"'
ARCHIVO = "Archivo\\Viejo"
RESPONDER = "Por responder"
MIDS = ["<uno@example.invalid>", '<d"os\\@example.invalid>', "<tres\n@example.invalid>"]

HUECOS = {
    "CUENTA": th.applescript_quote(CUENTA)[1:-1],
    "ORIGEN": th.applescript_quote(ORIGEN)[1:-1],
    "DESTINO_REVIEW": th.applescript_quote(REVISAR)[1:-1],
    "DESTINO_ARCHIVE": th.applescript_quote(ARCHIVO)[1:-1],
    "LISTA_REVIEW": "{" + ", ".join(map(th.applescript_quote, MIDS[:2])) + "}",
    "LISTA_ARCHIVE": "{" + th.applescript_quote(MIDS[2]) + "}",
}

_POR_NOMBRE = {"cuenta": CUENTA, "origen": ORIGEN, "destino_review": REVISAR}
_POR_ID = {"mail_account_id": 'ID-"inventado"', "origen": ORIGEN,
           "destino_review": REVISAR,
           "instancias_mail": {m: 101 + i for i, m in enumerate(MIDS)}}
_LISTAS = {"mids_review": MIDS[:1], "mids_archive": MIDS[1:2],
           "mids_reply_needed": MIDS[2:]}
CASOS_MOVER = [
    ("por nombre, carpeta de archivo", dict(_POR_NOMBRE, destino_archive=ARCHIVO, **_LISTAS)),
    ("por nombre, archivo nativo y reply",
     dict(_POR_NOMBRE, destino_reply_needed=RESPONDER, **_LISTAS)),
    ("por nombre, listas vacías", dict(_POR_NOMBRE, destino_archive=ARCHIVO)),
    ("por id con recibos, carpeta de archivo y reply",
     dict(_POR_ID, destino_archive=ARCHIVO, destino_reply_needed=RESPONDER, **_LISTAS)),
    ("por id con recibos, archivo nativo", dict(_POR_ID, **_LISTAS)),
]

# Tiene que fallar: si compila, osacompile no está comprobando nada.
CONTROL = 'tell application "Mail"\n    set x to 1\n'
# Si fallan estas, el problema es el diccionario de Mail y no los scripts.
SONDAS_MAIL = [
    ('tell application "Mail"',
     'tell application "Mail"\n    count of (every message of inbox)\nend tell\n'),
    ('tell application id "com.apple.mail"',
     'tell application id "com.apple.mail"\n    count of (every message of inbox)\nend tell\n'),
]

_RE_HUECO = re.compile(r"<<([A-Z_]+)>>")
_RE_CABECERA = re.compile(r"^-- (SCRIPT \d+) — ", re.MULTILINE)
_RE_BLOQUE = re.compile(r"^```applescript\n(.*?)^```", re.MULTILINE | re.DOTALL)


def rellenar(texto):
    """Sustituye los huecos <<...>>; uno sin dato inventado es un error."""
    faltan = sorted(set(_RE_HUECO.findall(texto)) - set(HUECOS))
    if faltan:
        raise ValueError("huecos sin dato inventado en HUECOS: " + ", ".join(faltan))
    return _RE_HUECO.sub(lambda m: HUECOS[m.group(1)], texto)


def trocear(texto):
    """[(nombre, trozo)] por cabecera «-- SCRIPT N — »: cada uno se usa por separado."""
    cabeceras = list(_RE_CABECERA.finditer(texto))
    if not cabeceras:
        return [("", texto)]
    # Lo que haya antes de la primera cabecera va con el primer script.
    inicios = [0] + [m.start() for m in cabeceras[1:]]
    finales = inicios[1:] + [len(texto)]
    return [(m.group(1), texto[inicio:fin])
            for m, inicio, fin in zip(cabeceras, inicios, finales)]


def piezas():
    """[(nombre, texto)] de todo lo que hay que compilar."""
    salida = []
    for ruta in sorted(RAIZ.rglob("*.applescript")):
        rel = ruta.relative_to(RAIZ).as_posix()
        for nombre, trozo in trocear(ruta.read_text(encoding="utf-8")):
            salida.append((rel + (" · " + nombre if nombre else ""), rellenar(trozo)))
    for ruta in sorted(PLUGIN.rglob("*.md")):
        texto = ruta.read_text(encoding="utf-8")
        for m in _RE_BLOQUE.finditer(texto):
            linea = texto.count("\n", 0, m.start()) + 1
            salida.append(("%s:%d" % (ruta.relative_to(RAIZ).as_posix(), linea),
                           rellenar(m.group(1))))
    salida.append(("scripts/sonda_vip.py · APPLESCRIPT_BUZONES", sonda_vip.APPLESCRIPT_BUZONES))
    for nombre, datos in CASOS_MOVER:
        r = th.cmd_montar_mover(datos)
        if not r.get("ok"):
            raise ValueError("montar-mover (%s): %s" % (nombre, r.get("error")))
        salida.append(("montar-mover · " + nombre, r["script"]))
    return salida


def compilar(osacompile, texto):
    """None si compila; si no, el mensaje de osacompile."""
    with tempfile.TemporaryDirectory() as tmp:
        fuente = os.path.join(tmp, "fuente.applescript")
        destino = os.path.join(tmp, "compilado.scpt")
        with open(fuente, "w", encoding="utf-8") as f:
            f.write(texto)
        try:
            p = subprocess.run([osacompile, "-o", destino, fuente],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=ESPERA)
        except subprocess.TimeoutExpired:
            return "osacompile no terminó en %s s" % ESPERA
        mensaje = p.stdout.decode("utf-8", "replace").replace(tmp + os.sep, "").strip()
        if p.returncode != 0:
            return mensaje or "osacompile salió con código %d" % p.returncode
        if not os.path.exists(destino):
            return "osacompile salió con 0 pero no dejó el script compilado"
        return None


def _numerado(texto):
    return "\n".join("%4d  %s" % par for par in enumerate(texto.splitlines(), 1))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compila, sin ejecutarlos, los AppleScript")
    ap.add_argument("--listar", action="store_true", help="solo dice qué compilaría")
    args = ap.parse_args(argv)
    lista = piezas()
    if args.listar:
        print("\n".join(nombre for nombre, _ in lista))
        return 0
    osacompile = shutil.which("osacompile")
    if osacompile is None:
        print("No hay `osacompile`: solo existe en macOS. No se ha comprobado nada.")
        return 2

    if compilar(osacompile, CONTROL) is None:
        print("osacompile acepta un script mal formado: su visto bueno no probaría nada.")
        return 1
    for nombre, texto in SONDAS_MAIL:
        error = compilar(osacompile, texto)
        if error:
            print("AVISO: con %s no se resuelve el diccionario de Mail: %s\n"
                  "  Si abajo fallan los scripts que nombran Mail, empieza por aquí."
                  % (nombre, error))

    fallos = []
    for nombre, texto in lista:
        error = compilar(osacompile, texto)
        if error is None:
            print("compila: " + nombre)
            continue
        fallos.append(nombre)
        print("NO COMPILA: %s\n  %s\n%s" % (nombre, error, _numerado(texto)))
    if fallos:
        print("No compilan %d de %d: %s" % (len(fallos), len(lista), ", ".join(fallos)))
        return 1
    print("Compilan %d de %d. Ninguno se ha ejecutado." % (len(lista), len(lista)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
