# Informe E1 · Mutación de lo que mueve y registra correo (v3.28.23)

Los tests nuevos suben los mutantes muertos de 1.103 a 1.343 de 1.425 (del 77,4 % al 94,2 %). Además hay 4 agotados
antes y los mismos 4 después; si se cuentan como detectados, son 1.107 y 1.347 (77,7 % y 94,5 %).
Quedan 78 supervivientes: 61 equivalentes por razonamiento y 17 sin cubrir, ninguno en cerrar, verificar,
deshacer, montar-mover ni escapado. Hay tres candidatos a fallo reproducidos; el 1 pierde registros.
El plugin no cambia. Nada probado en macOS ni con correo real.

- Rama `perplexity/tests-mutacion`, cinco commits locales sobre `843a57e`: `5aab90e`, `d5ab1e5`, `364d7d8`, `ed7c0ec` y, tras la revisión, `da8504b`.
- 83 tests en cuatro ficheros `tests/test_mutacion_{registro,mover,saneado,scoring}.py`. Revertir: `git revert 843a57e..da8504b`.

| Función (con sus privadas) | Mutantes | Antes: muertos / vivos / agotados | Después | Equivalentes | Sin cubrir |
|---|---|---|---|---|---|
| cmd_sanitizar | 390 | 301 / 85 / 4 (78,2 %) | 363 / 23 / 4 (94,1 %) | 14 | 9 |
| cmd_scoring | 408 | 336 / 72 / 0 (82,4 %) | 381 / 27 / 0 (93,4 %) | 26 | 1 |
| cmd_montar_mover | 143 | 108 / 35 / 0 (75,5 %) | 142 / 1 / 0 (99,3 %) | 1 | 0 |
| applescript_quote | 13 | 9 / 4 / 0 (69,2 %) | 10 / 3 / 0 (76,9 %) | 3 | 0 |
| cmd_registrar | 176 | 133 / 43 / 0 (75,6 %) | 166 / 10 / 0 (94,3 %) | 6 | 4 |
| cmd_cerrar_lote | 28 | 22 / 6 / 0 (78,6 %) | 28 / 0 / 0 (100 %) | 0 | 0 |
| cmd_verificar_sesion | 122 | 85 / 37 / 0 (69,7 %) | 117 / 5 / 0 (95,9 %) | 5 | 0 |
| cmd_cerrar_deshacer | 91 | 73 / 18 / 0 (80,2 %) | 90 / 1 / 0 (98,9 %) | 1 | 0 |
| cmd_limpiar_tmp | 54 | 36 / 18 / 0 (66,7 %) | 46 / 8 / 0 (85,2 %) | 5 | 3 |

El porcentaje de la tabla cuenta los agotados como detectados (solo afecta a sanitizar). Datos: `E/despues.txt`, `E/antes.txt`, `E/resultados.jsonl`.
Privadas incluidas: las que solo se llaman desde las nueve o entre sí (p. ej. `_reconciliar_cierre`, `_valida_movimiento`,
`_marcas`, `eco_coincide`); lista en `OBJ` y `due` de `E/mutantes.json`. Fuera, las compartidas (`_resultado_lote_mail`, `_valida_cierre`…).

## Candidatos a fallo (reproducidos, sin fijar en ningún test)
Órdenes desde `campana/`, con `EMAIL_TRIAGE_HOME=$(mktemp -d) venv/bin/python` delante.
1. **`registrar` da `ok: true` con una escritura a medias.** Ignora lo que devuelve `os.write`: con el disco lleno deja la línea
   cortada y la siguiente se le pega; `verificar-sesion` ve 1 de 3. Orden: `E/candidato1.py wt-mut`.
2. **Repetir `cerrar-lote` con la salida de texto antigua** escribe dos cierres y una sesión válida pasa a `descuadre`. Falla hacia
   el lado seguro y no afecta a los recibos JSON, que sí detectan la repetición. Orden: `E/candidato2.py wt-mut`.
3. **`registrar` acepta `score: NaN`** y escribe una línea que no es JSON estándar. Misma orden que el 2.

## Supervivientes
- **Equivalentes (61):** motivos en `E/equivalentes.json`. Grupos: comparación que otra ya decide (12 en `eco_coincide`), índices
  sobre listas de un elemento, valores por defecto que no se alcanzan, controles que `json.dumps` o el filtro posterior ya convierten y
  `flock` que suelta `os.close`. Los de sanitizar y scoring se contrastaron con 3.000 entradas al azar sin diferencias (`E/difer.txt`); eso apoya el razonamiento, no lo demuestra. Los demás son solo razonamiento.
- **Sin cubrir (17), por número en `E/supervivientes.txt`:** borrado de tmp/ con fecha justo en el corte o carpeta ilegible (37, 40, 52); límites de
  citas: tres blancos seguidos, 600 caracteres, raya de guiones bajos, marca dentro de otra (100, 101, 131, 182, 199, 200, 206);
  número de pasadas (521, 522); texto de un motivo (730); número de intentos de `registrar` (997, 998), que no es contrato.
  995 (ruta relativa: cambia los permisos de la carpeta actual) y 1013 (rotación sin bloqueo: ok y fila perdida) van a la segunda parte.

## Cambio respecto al encargo
**No se ha corrido la suite entera contra cada superviviente**: eran varias horas de CPU. En su lugar, para cada uno: los tests que
ejecutan su línea y los módulos con `setUpClass`. Además, por función, un superviviente por línea aplicados juntos contra todos los tests ajenos
(`E/conjunta_1.txt`; el único que murió, en montar-mover, destapó lo de `setUpClass` y repetido no muere nada: `conjunta_mover.txt`, `conjunta.txt`) y la suite entera contra 8 al azar (sobreviven los 8). Queda fuera `test_i18n_baseline…conserva_sus_lineas`, que compara el texto del script y mataría cualquier cambio.
- 14 mutantes solo morían en un test de tiempo. A solas sobrevivieron 13: la tabla ya lo corrige. Los 4 agotados no se han repetido a solas. No se mutan las llamadas sueltas (`append`, `unlink`).
- El «antes» se midió con la suite original, pero la tabla se recompuso al final con esas dos correcciones; la primera, en `E/antes_sin_corregir.txt`.

## Ronda tras la revisión (`informes/revision-mut.md`)
Procedían todos los retoques. `E/sabotajes.py wt-mut [ed7c0ec]` reproduce los reparos con los tests viejos y da todo bien con los nuevos
(`E/sabotajes.txt`). Ningún test fija 995 ni 1013: pasan con el fallo y con los arreglos posibles probados ahí. Se repitieron los 318
supervivientes de «antes» contra los 83 tests: mueren 216 y 271 y reviven 997 y 998. Para 216 uso una frase claramente propia; la del revisor podría ser una cita real.

## Comprobado y cómo repetirlo
- Suite completa sobre `da8504b`: 1.847 tests, bien, 3 omitidos: 74 s en 3.13 (65 s de CPU, 64 antes de E1) y 91 s en 3.9 (`E/suite_ronda2.txt`). `scripts/i18n_validar.py`: catálogos válidos.
- Mutación, desde `E/`: `../venv/bin/python mutar.py lista`, `traza`, `correr cubre`, `correr clase`, `correr nuevos`, `resumen`
  (`MUT_PROC=4`; con `resultados.jsonl` presente reanuda). Después, `conjunta.py 8`. Los de tiempo: `MUT_PROC=1 … correr cubre --solo tiempo.txt`.
