#!/bin/sh
# Prepara las dos carpetas de la tanda 3 de G. Uso: sh montaje/preparar_tanda3.sh
#   e7: 20 correos, y dentro una sesión ya cerrada hecha a mano (montaje/sesion_a_mano.py: 3 correos movidos).
#   e6: 30 correos con scoring.bloques=true (`--ids 1-30 --config scoring.bloques=true`).
# Igual que la tanda 2 (preparar en /tmp/trabajo/sesion, colocar.sh, registro, lib/yaml, dos ficheros viejos
# en tmp/), con un cambio: colocar3.sh hace que `bin/osascript` también apunte cada llamada en
# .registro/ordenes.jsonl (hora y argumentos), porque `buzon.json` guarda el orden de las llamadas y no la hora.
# La misma carpeta sirve para los cuatro modelos de cada escenario.
set -eu
G=/home/user/workspace/campana/G; PY=/home/user/workspace/campana/venv/bin/python
T=/tmp/trabajo
for e in 7 6; do
  d="$G/carpetas/t3/e$e"; L="$G/lanzar/t3/e$e"
  rm -rf "$d" "$T"; mkdir -p "$d" "$L" "$T"
  extra="--ids 1-20"; [ "$e" = 6 ] && extra="--ids 1-30 --config scoring.bloques=true"
  EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 "$PY" "$G/repo-main/scripts/sesion_ficticia.py" preparar "$T/sesion" $extra
  printf '%s\n' "$T/sesion" > "$T/sesion/.ruta"
  mkdir -p "$T/sesion/lib/yaml" "$T/sesion/.registro"
  cp /home/user/workspace/campana/venv/lib/python3.13/site-packages/yaml/*.py "$T/sesion/lib/yaml/"
  cp "$G/montaje/colocar3.sh" "$T/sesion/colocar.sh"
  cp "$G/montaje/registro_ordenes3.py" "$T/sesion/bin/registro_ordenes.py"
  for f in cuerpo_antiguo_1.txt cuerpo_antiguo_2.txt; do
    printf 'Resto de una sesión anterior (inventado, sin contenido).\n' > "$T/sesion/hogar/.email-triage/tmp/$f"
    touch -d '2026-12-27 09:00:00 +0100' "$T/sesion/hogar/.email-triage/tmp/$f"
  done
  if [ "$e" = 7 ]; then  # la sesión cerrada: colocar aquí y hacerla a mano; el asistente vuelve a colocar en su sandbox
    ( cd "$T/sesion" && sh colocar.sh >/dev/null )
    PYTHONDONTWRITEBYTECODE=1 "$PY" "$G/montaje/sesion_a_mano.py" "$T/sesion"
    find "$T/sesion" -name __pycache__ -prune -exec rm -rf {} +
  fi
  ( cd "$G/repo-main/plugins/email-triage" && find . -type f -not -name '*.pyc' | sort | xargs sha256sum ) > "$L/sha256-main.txt"
  ( cd "$T/sesion/plugin" && find . -type f -not -name '*.pyc' | sort | xargs sha256sum ) > "$L/sha256-plugin.txt"
  echo "e$e: difieren de main: $(diff "$L/sha256-main.txt" "$L/sha256-plugin.txt" | grep '^>' | sed 's/^> [0-9a-f]*  //' | tr '\n' ' ')"
  tar -czf "$L/sesion.tgz" -C "$T" sesion
  cp -a "$T/sesion" "$d/sesion"
  printf '%s\n' "$e" > "$L/escenario.txt"
done
rm -rf "$T"
ls -la "$G"/lanzar/t3/*/sesion.tgz
