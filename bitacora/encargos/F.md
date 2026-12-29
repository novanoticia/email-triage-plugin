# Encargo del paquete F — CI en macOS y Python 3.9

Lee primero `bitacora/encargos/reglas-comunes.md` (va adjunto a este encargo)
y `CLAUDE.md` entero. Después, `.github/workflows/tests.yml` completo y
`scripts/i18n_mutar.py`.

## Para qué

Probar lo que el plugin promete. Declara macOS y Python 3.9 o superior, pero
el CI solo prueba Ubuntu con 3.12 y 3.13, y nada compila los AppleScript.

## Dónde trabajas

Copia de trabajo: `/home/user/workspace/campana/wt-ci`, rama
`perplexity/ci-macos-39`, que sale de `main` (`59456ad`, v3.28.22).

## Tareas

1. Añade Python 3.9 a la matriz del trabajo `unittest`.
2. Añade un trabajo en macOS que pase la suite y compile con `osacompile`,
   **sin ejecutarlos**, los AppleScript del repositorio y los que genera
   `montar-mover` (móntalos con datos inventados).
3. No cambies el nombre de los trabajos que ya existen. Los checks
   obligatorios de `main` son `unittest (3.12)`, `unittest (3.13)`, `i18n` y
   `sincronia-con-release`, y dependen de esos nombres. `scripts/i18n_mutar.py`
   depende además del texto del fichero: comprueba qué líneas busca antes de
   mover nada.
4. No hagas obligatorios los checks nuevos. Eso lo decide el mantenedor.
5. (Añadido el 29-12, 06:29.) En la raíz de `tests.yml`, justo antes de
   `jobs:`, añade `permissions:` con `contents: read`. Cierra dos avisos de
   CodeQL (`actions/missing-workflow-permissions`) de `unittest` y
   `sincronia-con-release`, y cubre los trabajos nuevos. No toques el bloque
   de permisos que ya tiene `i18n`: hay un test que lo comprueba.

## Vale si

- En local: la suite completa pasa con Python 3.9, 3.12 y 3.13, y los tests
  que leen `tests.yml` o usan `i18n_mutar.py` siguen en verde.
- El YAML del workflow es válido y los cuatro trabajos obligatorios conservan
  su nombre exacto.
- En el PR (lo abre la dirección, tú no): los checks nuevos pasan. Si algo
  falla en macOS, es un hallazgo: se investiga, no se esconde.

## Condiciones propias de este paquete

- Solo tocas `.github/` y, si hace falta, un script nuevo en `scripts/` (no
  `scripts/install-plugin.sh`) o un test nuevo en `tests/`. Así no hace falta
  subir la versión. No toques `plugins/` ni `.claude-plugin/`.
- En el sandbox no hay macOS ni `osacompile`: no puedes probar ese trabajo en
  local. Escríbelo para que falle de forma clara y con el nombre del script
  que no compila, y deja anotado en tu informe qué queda sin probar hasta que
  corra en el PR.
- Ten presente que `osacompile` necesita el diccionario de la aplicación a la
  que se dirige el script. Si un script nombra una aplicación, deja previsto
  en el informe qué harías si el runner no la encuentra; no lo des por
  resuelto.
- Un solo commit bien explicado es suficiente.

## Informe

Deja `/home/user/workspace/campana/informes/F.md` con: qué has cambiado, la
salida de las comprobaciones locales con su orden, la lista exacta de checks
que aparecerán en el PR y cuáles son nuevos, y lo que queda sin probar.
Después mándame un mensaje de diez líneas como mucho.
