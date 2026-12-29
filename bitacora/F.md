# Paquete F · CI en macOS y Python 3.9

## Hecho

- Rama `perplexity/ci-macos-39` (commits `4aef04d` y `491470d`, sobre `main` `59456ad`), subida en un solo push.
- PR 2 en borrador: https://github.com/novanoticia/email-triage-plugin/pull/246
- Cambios: `unittest` suma Python 3.9 (en `ubuntu-24.04`), `fail-fast: false`, `permissions: contents: read` en la raíz de `tests.yml` (cambio 6 de `cambios.md`), `macos.yml` nuevo en fichero aparte y `scripts/compilar_applescript.py` (197 líneas), con 30 tests nuevos. No toca `plugins/` ni la versión.
- Escribió Claude Opus 5.6. Revisó GPT-6.3 Astra, ejecutando el código en una copia aparte: tres hallazgos (F1 a F3), los tres corregidos en `491470d` con su test. Informe en `datos/F/informe.md`, revisión en `datos/F/revision.md`.

## Cifras

| Qué | Resultado | Dato y orden |
|---|---|---|
| Suite en Linux, Python 3.13, 3.12 y 3.9 (sandbox) | 1.615 tests, 3 omitidos, OK | `python3 -m unittest discover -s tests -t .` en `491470d` |
| i18n | catálogos válidos | `python3 scripts/i18n_validar.py` |
| Check `macos` del PR (primera ejecución real en macOS) | 1.615 tests, 3 omitidos, OK; «Compilan 14 de 14. Ninguno se ha ejecutado.» Imagen `macos-26-arm64` | `datos/F/pr246-macos-resumen.txt`; `gh run view 52472431292 --log` |
| Check `unittest (3.9)` del PR | CPython 3.9.25 en `ubuntu-24.04`; 1.615 tests, 4 omitidos, OK | `gh run view 52472431088 --log` |
| Resto de checks del PR | en verde los nueve, a la primera | `gh pr checks 246` |

Los omitidos no son los mismos en cada sitio. En los tres se saltan `test_validador_externo_si_esta_instalado` (falta `jsonschema`, opcional) y `test_palabras_comunes`. En el CI se salta además `test_la_base_coincide_con_el_commit_base_si_esta_disponible`, porque el clon es superficial. `test_elimina_acl_del_directorio_de_estado` («ACL de macOS») se salta en Linux y se ejecuta en macOS.

## Comprobado y sin comprobar

- **Comprobado:** que la suite pasa en macOS y que los 14 scripts compilan con `osacompile` por nombre (`application "Mail"`) en el runner. El riesgo previsto, que el runner no encontrase el diccionario de Mail, no se ha dado.
- **Sin comprobar:** que los scripts hagan lo que deben (compilar solo revisa sintaxis y términos), macOS con Python 3.9, y el cierre de los dos avisos de CodeQL, que solo se verá con el cambio en `main`.
- `ubuntu-latest` apunta a Ubuntu 26.04 y `setup-python` no ofrece Python 3.9 para ella (manifiesto de `actions/python-versions`, leído el 29-12: 3.9.25 solo para 22.04 y 24.04).

## Falta

Nada por parte de la campaña. Queda la revisión del mantenedor. Propuestas fuera del encargo, en `datos/F/informe.md`.

## Créditos

Sin lectura propia del paquete; ver `creditos.md`.

---

> Elaborado con asistencia de IA; requiere revisión humana.
