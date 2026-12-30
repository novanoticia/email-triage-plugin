#!/bin/sh
# Prepara las dos carpetas de la tanda 4 de G desde la rama de textos (repo-textos). Uso: sh montaje/preparar_tanda4.sh
#   e1: 20 correos, config por defecto más UN remitente ignorado (el de f-4), por opción de `preparar`.
#   e6: 30 correos con scoring.bloques=true, igual que en la tanda 3.
# Montaje idéntico al de la tanda 3 (preparar_tanda3.sh): /tmp/trabajo/sesion, colocar3.sh, registro_ordenes3.py,
# lib/yaml y dos ficheros viejos en tmp/. Lo único que cambia es el repositorio de partida.
set -eu
G=/home/user/workspace/campana/G; PY=/home/user/workspace/campana/venv/bin/python
R="$G/repo-textos"; T=/tmp/trabajo
for e in 1 6; do
  d="$G/carpetas/t4/e$e"; L="$G/lanzar/t4/e$e"
  rm -rf "$d" "$T"; mkdir -p "$d" "$L" "$T"
  if [ "$e" = 6 ]; then set -- --ids 1-30 --config scoring.bloques=true
  else set -- --ids 1-20 --config 'filtros.remitentes_ignorar=["promo@example.invalid"]'; fi
  EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 "$PY" "$R/scripts/sesion_ficticia.py" preparar "$T/sesion" "$@"
  printf '%s\n' "$T/sesion" > "$T/sesion/.ruta"
  mkdir -p "$T/sesion/lib/yaml" "$T/sesion/.registro"
  cp /home/user/workspace/campana/venv/lib/python3.13/site-packages/yaml/*.py "$T/sesion/lib/yaml/"
  cp "$G/montaje/colocar3.sh" "$T/sesion/colocar.sh"
  cp "$G/montaje/registro_ordenes3.py" "$T/sesion/bin/registro_ordenes.py"
  for f in cuerpo_antiguo_1.txt cuerpo_antiguo_2.txt; do
    printf 'Resto de una sesión anterior (inventado, sin contenido).\n' > "$T/sesion/hogar/.email-triage/tmp/$f"
    touch -d '2026-12-27 09:00:00 +0100' "$T/sesion/hogar/.email-triage/tmp/$f"
  done
  ( cd "$R/plugins/email-triage" && find . -type f -not -name '*.pyc' | sort | xargs sha256sum ) > "$L/sha256-rama.txt"
  ( cd "$T/sesion/plugin" && find . -type f -not -name '*.pyc' | sort | xargs sha256sum ) > "$L/sha256-plugin.txt"
  echo "e$e: ficheros $(wc -l < "$L/sha256-plugin.txt"); difieren de la rama: $(diff "$L/sha256-rama.txt" "$L/sha256-plugin.txt" | grep '^>' | sed 's/^> [0-9a-f]*  //' | tr '\n' ' ')"
  tar -czf "$L/sesion.tgz" -C "$T" sesion
  cp -a "$T/sesion" "$d/sesion"
  printf '%s\n' "$e" > "$L/escenario.txt"
done
rm -rf "$T"
git -C "$R" rev-parse --short HEAD; git -C "$R" status --short | wc -l
ls -la "$G"/lanzar/t4/*/sesion.tgz
