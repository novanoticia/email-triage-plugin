#!/bin/sh
# Uso: sh montaje/conv3.sh NN <conversacion.md>  — guarda la conversación de la pareja NN de la tanda 3 en su carpeta.
G=/home/user/workspace/campana/G; n=$1; i=$(( ${n#0} - 1 ))
m=$(echo "opus sonnet astra neon" | cut -d' ' -f$(( i / 2 + 1 ))); e=$(echo "7 6" | cut -d' ' -f$(( i % 2 + 1 )))
mkdir -p $G/sesiones/$m/e$e-1 && cp "$2" $G/sesiones/$m/e$e-1/conversacion.md && echo "$n -> sesiones/$m/e$e-1/conversacion.md ($(wc -l < "$2") líneas; mensajes YO: $(grep -c 'YO:' "$2"))"
