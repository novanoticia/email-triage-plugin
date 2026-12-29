#!/bin/sh
# Tras lanzar2: compañeros de setUpClass, tests nuevos otra vez y comprobación conjunta sin esos módulos
cd "$(dirname "$0")" && P=../venv/bin/python
until grep -q HECHO progreso.txt; do sleep 2; done
MUT_PROC=4 $P mutar.py correr clase; cp progreso.txt clase.txt
MUT_PROC=4 $P mutar.py correr nuevos
cp conjunta.txt conjunta_1.txt; SOLO="$(grep -v "'mata': None" conjunta_1.txt | cut -d: -f1 | tr '\n' ' ')"
[ -n "$SOLO" ] && SOLO="$SOLO" $P conjunta.py 8
$P mutar.py resumen > despues.txt; echo TODO >> progreso.txt
