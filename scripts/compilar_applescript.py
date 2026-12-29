#!/usr/bin/env python3
"""Compila con `osacompile`, SIN ejecutarlos, los AppleScript del repositorio.

Compilar comprueba la sintaxis y los términos del diccionario de Mail. No lee ni
mueve ningún correo y no prueba que el script haga lo que debe.

Qué compila:
  - cada fichero *.applescript (la plantilla consolidada, script a script y con
    sus huecos <<...>> rellenos);
  - los bloques ```applescript de la documentación del plugin;
  - el AppleScript incrustado en scripts/sonda_vip.py;
  - lo que emite la orden `montar-mover`, en cada una de sus ramas.
Los datos son inventados, con comillas y barras a propósito: son lo que rompería
un literal mal escapado.

Uso:
  python3 scripts/compilar_applescript.py            (solo macOS)
  python3 scripts/compilar_applescript.py --listar   (cualquier sistema)

Sale con 0 si todo compila, 1 si algo no compila y 2 si no hay `osacompile`.
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PLUGIN = RAIZ / "plugins" / "email-triage"
SKILL = PLUGIN / "skills" / "email-triage"
sys.path[:0] = [str(RAIZ / "scripts"), str(SKILL / "scripts")]
import sonda_vip  # noqa: E402
import triage_helpers as th  # noqa: E402

ESPERA = 120  # segundos por script: osacompile puede quedarse esperando a Mail

ORIGEN = "Bandeja «Después»"
REVISAR = 'Revisar "luego"'
ARCHIVO = "Archivo\\Viejo"
MIDS = ["<uno@example.invalid>", '<d"os\\@example.invalid>', "<tres\n@example.invalid>"]

HUECOS = {
    "CUENTA": th.applescript_quote('Cuenta "inventada" \\ prueba')[1:-1],
    "ORIGEN": th.applescript_quote(ORIGEN)[1:-1],
    "DESTINO_REVIEW": th.applescript_quote(REVISAR)[1:-1],
    "DESTINO_ARCHIVE": th.applescript_quote(ARCHIVO)[1:-1],
    "LISTA_REVIEW": "{" + ", ".join(map(th.applescript_quote, MIDS[:2])) + "}",
    "LISTA_ARCHIVE": "{" + th.applescript_quote(MIDS[2]) + "}",
}

_VACIO = {"mail_account_id": 'ID-"inventado"', "origen": ORIGEN,
          "destino_review": REVISAR, "instancias_mail": {}}
_LLENO = dict(_VACIO, mids_review=MIDS[:1], mids_archive=MIDS[1:2],
              mids_reply_needed=MIDS[2:],
              instancias_mail={m: 101 + i for i, m in enumerate(MIDS)})
_REPLY = {"destino_reply_needed": "Por responder"}
CASOS_MOVER = [
    ("carpeta de archivo", dict(_LLENO, destino_archive=ARCHIVO)),
    ("carpeta de archivo y reply", dict(_LLENO, destino_archive=ARCHIVO, **_REPLY)),
    ("archivo nativo", _LLENO),
    ("archivo nativo y reply", dict(_LLENO, **_REPLY)),
    ("listas vacías", dict(_VACIO, destino_archive=ARCHIVO)),
]

COMPILA, RECHAZA, FALLA = "compila", "rechaza", "falla"
# Solo se distinguen en el `end if`: si osacompile acepta uno y rechaza el otro, es
# por la sintaxis. No nombran Mail para no depender de él.
MAL_FORMADO = "if true then\n    set x to 1\n"
BIEN_FORMADO = MAL_FORMADO + "end if\n"
_SONDA = "tell application %s\n    count of (every message of inbox)\nend tell\n"
SONDAS_MAIL = [(n, _SONDA % n) for n in ('"Mail"', 'id "com.apple.mail"')]

_RE_CABECERA = re.compile(r"^-- (SCRIPT \d+) — ", re.MULTILINE)
_RE_BLOQUE = re.compile(r"^```applescript\n(.*?)^```", re.MULTILINE | re.DOTALL)


def rellenar(texto):
    """Sustituye los huecos <<...>>; uno sin dato inventado es un error."""
    def valor(m):
        if m.group(1) not in HUECOS:
            raise ValueError("hueco sin dato inventado en HUECOS: " + m.group(1))
        return HUECOS[m.group(1)]
    return re.sub(r"<<([A-Z_]+)>>", valor, texto)


def trocear(texto):
    """[(nombre, trozo)] por cabecera «-- SCRIPT N — »: cada uno se usa por separado."""
    cabeceras = list(_RE_CABECERA.finditer(texto))
    if not cabeceras:
        return [("", texto)]
    # Lo que haya antes de la primera cabecera va con el primer script.
    inicios = [0] + [m.start() for m in cabeceras[1:]]
    return [(m.group(1), texto[inicio:fin])
            for m, inicio, fin in zip(cabeceras, inicios, inicios[1:] + [len(texto)])]


def montar_mover(nombre, datos):
    """El script tal como lo emite la CLI, que valida más que la función interna."""
    p = subprocess.run([sys.executable, th.__file__, "montar-mover"],
                       input=json.dumps(datos), stdout=subprocess.PIPE,
                       encoding="utf-8", check=True)
    r = json.loads(p.stdout)
    if not r["ok"]:
        raise ValueError("montar-mover (%s): %s" % (nombre, r["error"]))
    return r["script"]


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
    return salida + [("montar-mover · " + n, montar_mover(n, d)) for n, d in CASOS_MOVER]


def compilar(osacompile, texto):
    """(estado, mensaje). RECHAZA: osacompile dice que no. FALLA: no llegó a decirlo."""
    with tempfile.TemporaryDirectory() as tmp:
        fuente = pathlib.Path(tmp, "fuente.applescript")
        destino = pathlib.Path(tmp, "compilado.scpt")
        fuente.write_text(texto, encoding="utf-8")
        try:
            p = subprocess.run([osacompile, "-o", str(destino), str(fuente)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=ESPERA)
        except subprocess.TimeoutExpired:
            return FALLA, "osacompile no terminó en %s s" % ESPERA
        mensaje = p.stdout.decode("utf-8", "replace").replace(tmp + "/", "").strip()
        if p.returncode > 0:
            return RECHAZA, mensaje or "osacompile salió con código %d" % p.returncode
        if p.returncode < 0:
            return FALLA, "osacompile murió por la señal %d" % -p.returncode
        if not destino.is_file() or not destino.stat().st_size:
            return FALLA, "osacompile salió con 0 sin dejar un script compilado"
        return COMPILA, ""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compila, sin ejecutarlos, los AppleScript")
    ap.add_argument("--listar", action="store_true", help="solo dice qué compilaría")
    args = ap.parse_args(argv)
    lista = piezas()
    if not lista:
        print("No hay nada que compilar: el inventario vacío no es un éxito.")
        return 1
    if args.listar:
        print("\n".join(nombre for nombre, _ in lista))
        return 0
    osacompile = shutil.which("osacompile")
    if osacompile is None:
        print("No hay `osacompile`: solo existe en macOS. No se ha comprobado nada.")
        return 2

    estado, error = compilar(osacompile, BIEN_FORMADO)
    if estado != COMPILA:
        print("osacompile no compila ni un script mínimo: " + error)
        return 1
    estado, error = compilar(osacompile, MAL_FORMADO)
    if estado != RECHAZA:
        print("Su visto bueno no probaría nada: "
              + (error or "osacompile acepta un script mal formado"))
        return 1

    compilados, fallos = 0, []
    for nombre, texto in lista:
        estado, error = compilar(osacompile, texto)
        if estado == COMPILA:
            compilados += 1
            print("compila: " + nombre, flush=True)
            continue
        fallos.append(nombre)
        fuente = "\n".join("%4d  %s" % par for par in enumerate(texto.splitlines(), 1))
        print("NO COMPILA: %s\n  %s\n%s" % (nombre, error, fuente), flush=True)
    if fallos:
        for nombre, texto in SONDAS_MAIL:
            print("diccionario de Mail con `application %s`: %s"
                  % (nombre, " ".join(compilar(osacompile, texto))))
        print("No compilan %d de %d: %s" % (len(fallos), len(lista), ", ".join(fallos)))
        return 1
    print("Compilan %d de %d. Ninguno se ha ejecutado." % (compilados, len(lista)))
    return 0 if compilados == len(lista) else 1


if __name__ == "__main__":
    sys.exit(main())
