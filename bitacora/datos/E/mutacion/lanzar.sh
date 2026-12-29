#!/bin/sh
# Mutación completa: antes. Progreso en progreso.txt, registro en lanzar.log
cd "$(dirname "$0")" && P=../venv/bin/python
MUT_PROC=4 $P mutar.py correr cubre && MUT_PROC=4 $P mutar.py correr resto && $P mutar.py resumen > antes.txt
