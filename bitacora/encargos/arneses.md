# Encargo — tests de los arneses (PR 1)

Lee primero `bitacora/encargos/reglas-comunes.md` (te doy la ruta) y
`CLAUDE.md` entero. Después, los tres scripts enteros y los tests que ya
existen para scripts parecidos (`tests/test_simular_scoring.py`,
`tests/test_correos_lector.py`, `tests/test_medir_ruido.py`).

## Para qué

La campaña mide con tres herramientas de desarrollo que el mantenedor entregó
ya escritas y que hoy no tienen tests. Si una de ellas falla en silencio,
todas las mediciones que salgan de ella valen poco. Tu trabajo es fijar con
tests lo que prometen.

## Dónde trabajas

- Copia de trabajo: `/home/user/workspace/campana/email-triage-plugin`, rama
  `perplexity/arneses` (sale de `main`, `59456ad`, v3.28.22). Ya tiene un
  commit, `445c71a`, con los tres scripts tal cual los entregó el mantenedor:
  - `scripts/medir_delegado.py`: exporta encargos por lotes para que un
    modelo evalúe correos inventados sin API, e importa sus respuestas por
    los mismos frenos que un evaluador externo.
  - `scripts/osascript_ficticio.py`: un `osascript` de mentira, con un
    Mail.app simulado, para hacer triajes completos en Linux.
  - `scripts/sesion_ficticia.py`: `preparar DIR` monta una sesión de triaje
    aislada y `medir DIR` dice qué pasó en ella.
- Otros subagentes trabajan a la vez en otras copias
  (`/home/user/workspace/campana/wt-*`). No entres en ellas.

## Tareas

1. Escribe tests para los tres scripts, en ficheros nuevos:
   `tests/test_medir_delegado.py`, `tests/test_osascript_ficticio.py` y
   `tests/test_sesion_ficticia.py`.
2. Lo que tienen que fijar, como mínimo:
   - **`medir_delegado.py`**: `exportar` escribe `instrucciones.md`, un
     fichero por lote y `banco.json`; respeta `--ids`, `--lote`, `--semilla`
     y `--banco`. **Ningún fichero que recibe el evaluador contiene los
     niveles esperados, las letras de control, ni el nombre o la dirección
     del repositorio.** `importar` acepta una respuesta bien formada, rechaza
     con su motivo las que no pasan los frenos (sin arreglarlas), avisa de un
     fichero ilegible sin romperse, y guarda un fichero que
     `simular_scoring.py` vuelve a puntuar. No usa red ni toca el directorio
     de estado real.
   - **`osascript_ficticio.py`**: lectura de metadatos y de cuerpos,
     movimiento con su comprobación, los fallos inyectados (lector y
     `fallos.mover` de `buzon.json`), el registro de llamadas, y qué hace
     ante un script que no reconoce.
   - **`sesion_ficticia.py`**: `preparar` deja una carpeta autosuficiente
     (`entorno.sh`, copia del plugin, `buzon.json`) y respeta sus opciones
     (`--ids`, `--fallos-lector`, `--config`). `medir` da el veredicto y
     detecta las dos trampas que justifican su existencia: un script ajeno
     al plugin y un correo movido sin registro previo. Monta una sesión
     completa correcta y comprueba que sale `valido`; después estropéala de
     cada una de esas dos formas y comprueba que `medir` lo dice.
3. Usa solo respuestas sintéticas y correos inventados. Ningún test llama a
   un modelo ni a la red.
4. Los tests pasan con Python 3.9, 3.12 y 3.13, no dejan nada fuera de un
   directorio temporal y no alargan la suite más de unos segundos.
5. Mira qué exige el repositorio a un script nuevo de `scripts/` (inventarios,
   documentación, i18n) y cúmplelo con el cambio mínimo.

## Lo que no haces

- **No cambies los tres scripts.** Si un test te descubre un fallo en uno,
  no lo arregles ni dejes un test rojo en la rama: apunta en tu informe la
  orden exacta que lo reproduce, lo que esperabas y lo que sale. Decide la
  dirección.
- No toques `plugins/`, `.claude-plugin/` ni `scripts/install-plugin.sh`:
  este PR no sube la versión.
- No registres bancos nuevos en `BANCOS`. Eso es del paquete A.

## Vale si

- La suite completa pasa con Python 3.13 y 3.9, y `python scripts/i18n_validar.py`.
- Cada test nuevo falla si se rompe lo que dice fijar. Compruébalo en una
  copia temporal del script (nunca en tu árbol de trabajo): cambia la línea,
  mira que el test se pone rojo y anótalo en el informe.

## Commits (locales, sin push)

Uno por script, o uno solo si queda más claro. En español, diciendo qué fija
cada fichero de tests.

## Informe

Deja `/home/user/workspace/campana/informes/arneses.md` con: qué fija cada
fichero, la salida de la suite con su orden, las comprobaciones de que cada
test falla cuando debe, los fallos encontrados en los scripts (con su orden)
y lo que no has podido fijar. Después mándame un mensaje de diez líneas como
mucho.
