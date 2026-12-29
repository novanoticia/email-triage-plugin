#!/bin/sh
cd "$(dirname "$0")" && P=../venv/bin/python
MUT_PROC=4 $P mutar.py correr nuevos; SOLO=cmd_sanitizar $P conjunta.py 8
$P mutar.py resumen > despues.txt; echo FIN5 > fin5.txt
