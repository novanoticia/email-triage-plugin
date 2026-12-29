# Encargo de revisión — romper una rama antes de que se publique

Lee primero `bitacora/encargos/reglas-comunes.md` (te doy la ruta) y
`CLAUDE.md`. Tú no has escrito este código. Tu trabajo es **romperlo**: buscar
el caso en que hace daño, miente o se queda corto. No es un repaso de estilo.

## Cómo trabajas

- La rama la escribió otro modelo. **No la cambies**: ni commits, ni
  ediciones en su copia. Trabaja en una copia tuya:
  `git -C /home/user/workspace/campana/email-triage-plugin worktree add --detach /home/user/workspace/campana/rev-ETIQUETA RAMA`
  (ETIQUETA y RAMA te las doy en el mensaje).
- Lee el encargo original del paquete y el informe de quien lo escribió
  (rutas en el mensaje), y el diff entero: `git diff main...RAMA`.
- **Un hallazgo existe cuando una orden o un test lo demuestra.** Para cada
  uno, deja en tu informe la orden exacta (probada tal cual con `bash`, desde
  la raíz de tu copia), lo que sale y lo que debería salir. Lo que solo te
  parece un fallo va aparte, como sospecha, y no cuenta.
- Intenta refutar tus propios hallazgos antes de apuntarlos. Cuenta también
  las falsas alarmas que descartes: son parte del informe.
- No abras `/home/user/workspace/campana/reproducir.py`. Fabrica tus propias
  entradas, siempre inventadas y con direcciones `@example.invalid`.
- No hagas `push` ni escribas en GitHub. No lances subagentes.

## Qué miras siempre

1. **Daño:** contenido legítimo que se pierde sin aviso, texto que entra y no
   debería, un correo movido o registrado mal.
2. **Seguridad:** que nada de lo que protegía antes proteja menos ahora
   (saneado, detección S0, escapado de AppleScript, límite a `REVIEW`,
   registro previo, recibo). Compara `main` y la rama con las mismas entradas.
3. **Contrato:** mismas claves y mismos formatos; lo nuevo, añadido e
   informativo. Que ninguna función que no podía lanzar lance ahora.
4. **Tiempo:** entradas hostiles de 100.000 caracteres contra cada patrón
   nuevo o cambiado. Menos de un segundo.
5. **Portabilidad:** Python 3.9, macOS y Linux.
6. **Tests:** que cada test nuevo falle si se quita el arreglo que dice
   fijar (compruébalo en tu copia) y que ningún test existente se haya
   debilitado, borrado o saltado.
7. **Lo que sobra:** código que no hace falta para cumplir el encargo.
8. **Lo que afirma el informe:** repite sus cifras. Di cuáles no salen.

## Informe

En el fichero que te diga el mensaje, en este orden:

1. Veredicto en una línea: se puede publicar, se puede publicar con
   arreglos, o no.
2. Hallazgos confirmados, del más grave al menos, cada uno con su orden, su
   salida y el arreglo mínimo que propones (sin hacerlo).
3. Sospechas sin demostrar.
4. Falsas alarmas descartadas y por qué.
5. Cifras del informe original que has repetido y si salen.

Después, un mensaje de diez líneas como mucho a `/root`.
