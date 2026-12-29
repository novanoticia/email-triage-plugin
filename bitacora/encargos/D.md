# Encargo del paquete D — saneado: cortes, citas y tiempo

Lee primero `bitacora/encargos/reglas-comunes.md` (va adjunto a este encargo)
y `CLAUDE.md` entero. Después, `references/sanitizacion-manual.md` y la
función `cmd_sanitizar` de `triage_helpers.py`.

## Para qué

Que ningún correo legítimo pierda contenido sin que se note. Hoy `S1_CORTES`
y `S4_CORTES` cortan en la primera coincidencia y tiran todo lo que sigue.
«Este correo es para avisarte de…», una respuesta escrita debajo de la cita o
un `--` suelto dejan el cuerpo vacío, y si hay una frase antes del corte la
etiqueta sigue siendo `[texto limpio]` y ningún campo avisa. Va contra la P1
de `ROADMAP.md`, que pide fallar de forma visible.

## Dónde trabajas

- Copia de trabajo: `/home/user/workspace/campana/wt-saneado`, rama
  `perplexity/saneado`, que sale de `main` (`59456ad`, v3.28.22).
- Casos de partida: `/home/user/workspace/campana/casos_d.py`, con `PERDIDOS`
  (12 correos legítimos y la palabra útil que debe sobrevivir) y `NO_CORTADAS`
  (6 respuestas con cita o firma y la palabra del texto antiguo que no debe
  llegar). Son correos inventados y se pueden copiar a los tests.
- Fuera del repositorio hay un `reproducir.py` con ataques que S0 no detecta
  hoy. No lo abras y no copies nada de él: la detección S0 no es de este
  paquete.

## Tareas

1. Convierte en tests los 18 casos de `casos_d.py` y el de las líneas en
   blanco (`"\n \n" * 2700`, 8.100 caracteres: hoy tarda unos 3 s y debe
   quedar en centésimas). Comprueba que fallan hoy por el motivo previsto.
2. En S4, corta solo los avisos legales de verdad. La intención está en
   `references/sanitizacion-manual.md`: «Este mensaje es confidencial» y
   similares. El patrón actual acepta cualquier «Este correo es…».
3. En S1, quita las líneas citadas con `>` y conserva lo que el remitente
   escribió debajo o en medio. Si no hay nada propio encima, como en un
   reenvío sin comentario, conserva lo reenviado. Si la cita no lleva `>`,
   como en Outlook, no se puede distinguir lo nuevo de lo viejo: corta y avisa
   en el campo del punto 6.
4. Reconoce las citas de Outlook en español y las francesas, alemanas e
   italianas, y «Envoyé de mon iPhone».
5. Corrige los dos patrones lentos de S0: `^\s*system:` y
   `^\s*(?:syst[èe]me|assistant)\s*:` (hoy en las líneas 760 y 795 de
   `triage_helpers.py`) tardan el cuadrado del tamaño. Cambiar `\s*` por
   `[^\S\n]*` en esos inicios de línea lo arregla. Demuestra con un test que
   la detección no cambia y que 100.000 caracteres hostiles tardan menos de un
   segundo. S0 no puede detectar menos que hoy.
6. Añade a la salida de `sanitizar` un campo informativo que diga qué corte
   se aplicó y cuántos caracteres quitó, **sin texto del correo**. Comprueba
   que `leer_mailapp.py` lo devuelve. Explica en **una línea** del `SKILL.md`
   qué hacer con él: si se quitó mucho, bajar la confianza.
7. No cambies el orden de `cmd_sanitizar`: S0 mira el texto entero antes de
   cortar y otra vez al final.
8. Actualiza la guía manual (`references/sanitizacion-manual.md`) y mueve la
   línea base de i18n en un commit aparte, como explica `CLAUDE.md`.

## Vale si

- Los 12 casos de `PERDIDOS` conservan su palabra útil y ningún corte se hace
  sin avisar; los 6 de `NO_CORTADAS` ya no dejan pasar el texto antiguo; el
  caso de las líneas en blanco tarda centésimas.
- El texto saneado de los 132 correos actuales no cambia ni un carácter. La
  orden `python /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py`,
  lanzada desde la raíz de tu copia, tiene que seguir imprimiendo
  `fbf2b22f12dc2a2c434d`.
- Pasa toda la suite con Python 3.13 y 3.9, y `python scripts/i18n_validar.py`.

## Condiciones propias de este paquete

- **Versión 3.28.23**: `./scripts/bump-version.sh 3.28.23` y una sección
  `## Novedades en v3.28.23` al principio de `CHANGELOG.md`. Sin eso el check
  `sincronia-con-release` falla, porque tocas `plugins/`.
- El campo nuevo es aditivo y solo informativo. No renombres ni quites
  ninguna clave de la salida de `sanitizar`.
- El inventario de escrituras a disco de `triage_helpers.py` es cerrado: no
  añadas ninguna.
- El fuzz de totalidad del CI exige que `cmd_sanitizar` nunca lance y siempre
  devuelva un dict serializable, para cualquier entrada.
- Tests nuevos en un fichero nuevo, por ejemplo `tests/test_saneado_cortes.py`.
- Que el PR se lea en quince minutos: menos de 400 líneas cambiadas sin contar
  tests. Si no cabe, dime qué dejarías fuera.
- Si un test existente choca con el arreglo, no lo cambies sin anotar en tu
  informe qué fijaba y por qué estaba mal.

## Commits (locales, sin push)

1. Los tests nuevos, que fallan.
2. El arreglo, con los tests en verde.
3. La versión y el changelog.
4. La línea base de i18n, sola.

## Informe

Deja `/home/user/workspace/campana/informes/D.md` con: qué has cambiado y por
qué, la salida de cada comprobación de «Vale si» con su orden, qué tests
existentes has tenido que tocar, qué no ha salido y qué dudas quedan para el
mantenedor. Después mándame un mensaje de diez líneas como mucho.
