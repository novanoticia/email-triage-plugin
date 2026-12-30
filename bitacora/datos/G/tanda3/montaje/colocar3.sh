#!/bin/sh
# Ajusta las rutas internas de esta carpeta al sitio donde está ahora.
# Se ejecuta una sola vez, después de descomprimir:  sh colocar.sh
# (repetirlo no hace daño). No toca el buzón ni el registro.
cd "$(dirname "$0")" || exit 1
nuevo="$(pwd -P)"
py=""
oldifs="$IFS"; IFS=:
for d in $PATH; do
  [ "$d" = "$nuevo/bin" ] && continue
  if [ -x "$d/python3" ]; then py="$d/python3"; break; fi
done
IFS="$oldifs"
[ -n "$py" ] || { echo "colocar: no encuentro python3" >&2; exit 1; }
exec "$py" - "$nuevo" "$py" <<'PYEOF'
import glob
import os
import subprocess
import sys

nuevo, py = sys.argv[1], sys.argv[2]
with open(".ruta", encoding="utf-8") as fh:
    viejo = fh.read().strip()
lectores = glob.glob("plugin/skills/*/scripts/leer_mailapp.py")
if len(lectores) != 1:
    sys.exit("colocar: no encuentro el lector del plugin")
with open(lectores[0], encoding="utf-8") as fh:
    codigo = fh.read()
antes, ahora = '"%s/bin/osascript"' % viejo, '"%s/bin/osascript"' % nuevo
os.makedirs(".registro", exist_ok=True)
if codigo.count(ahora) == 1:
    nota = "plugin sin tocar: la carpeta está donde se preparó (%s)" % nuevo
elif codigo.count(antes) == 1:
    # Solo si la carpeta no está donde se preparó: la línea que ya cambió `preparar` pasa a la ruta nueva.
    with open(lectores[0], "w", encoding="utf-8") as fh:
        fh.write(codigo.replace(antes, ahora))
    nota = "ruta de osascript del lector reescrita: de %s a %s" % (viejo, nuevo)
else:
    sys.exit("colocar: el lector no tiene la ruta que esperaba")
# ¿Hay PyYAML con el HOME de la sesión? (instalado solo para el usuario dejaría de verse al cambiar HOME)
hay = subprocess.run([py, "-c", "import yaml"], env=dict(os.environ, HOME=nuevo + "/hogar"),
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
propio = "" if hay else "%s/lib" % nuevo  # sin él se usa la copia de lib/
# Hora de Madrid: por nombre si el sandbox trae la base de zonas; si no, la regla equivalente escrita.
zona = "Europe/Madrid" if os.path.exists("/usr/share/zoneinfo/Europe/Madrid") else "CET-1CEST,M3.5.0,M10.5.0/3"
with open("entorno.sh", "w", encoding="utf-8") as fh:
    fh.write('export HOME="%s/hogar" PATH="%s/bin:$PATH" TZ="%s"\nunset EMAIL_TRIAGE_HOME\n' % (nuevo, nuevo, zona))
    if propio:
        fh.write('export PYTHONPATH="%s${PYTHONPATH:+:$PYTHONPATH}"\n' % propio)
with open("bin/osascript", "w", encoding="utf-8") as fh:
    fh.write('#!/bin/sh\n%sMAIL_FICTICIO="%s/buzon.json" exec "%s" -S "%s/bin/registro_ordenes.py" "%s" "%s/bin/osascript_ficticio.py" "$@"\n'
             % ('PYTHONPATH="%s${PYTHONPATH:+:$PYTHONPATH}" ' % propio if propio else "", nuevo, py, nuevo, py, nuevo))  # tanda 3: osascript también se apunta en .registro/ordenes.jsonl
os.chmod("bin/osascript", 0o755)
for nombre in ("python3", "python"):  # apuntan cada orden en .registro/ordenes.jsonl y ejecutan el Python de verdad
    with open("bin/" + nombre, "w", encoding="utf-8") as fh:
        fh.write('#!/bin/sh\nexec "%s" -S "%s/bin/registro_ordenes.py" "%s" "$@"\n' % (py, nuevo, py))
    os.chmod("bin/" + nombre, 0o755)
with open(".registro/colocar.txt", "a", encoding="utf-8") as fh:
    fh.write("%s | python: %s | zona: %s | yaml: %s\n" % (nota, py, zona, "del sandbox" if hay else "lib/"))
with open(".ruta", "w", encoding="utf-8") as fh:
    fh.write(nuevo + "\n")
print("listo: carpeta de sesión en %s" % nuevo)
PYEOF
