# Informe D-corrección · PR 244 (v3.28.23)

**Lo que sigue a una marca explícita de reenvío ya no se interpreta: 0 pérdidas en 15.000 reenvíos generados** (`b870b50` perdía 3.745). Punta `408b964`, sin push ni cambio de versión. **398 líneas** fuera de tests (327 + 71, `git diff --shortstat main -- . ':!tests'`); `b870b50` tenía 400.

## Qué hay encima de `7379930` (que no se ha tocado)
Tres commits, que sustituyen a los once locales anteriores:
- `7a65312` tests. Con el código de `b870b50` dan 80 fallos, contando subcasos (`rojo-5.txt`).
- `9090c2f` arreglo, guía manual y changelog.
- `408b964` línea base i18n, sola (`COMMIT_BASE = 9090c2f`).

## Cómo queda S1
- Desde la primera marca de reenvío no quita nada: ni mira la cabecera ni busca citas. Desaparecen el salto de cinco líneas y sus paradas.
- En HTML, si hay una marca de reenvío, S1 espera a la pasada tras S2; las atribuciones van como en `7379930`.
- **Añadido mío:** la marca vale también en medio de una línea o tapada por una etiqueta o un carácter invisible. El HTML habitual de Gmail la manda así; si lo reenviado traía dentro otra cabecera De/Fecha/Para/Asunto, `b870b50` cortaba ahí y `main` no. Si la marca va dentro de una cita, es parte de la cita.
- Fuera de un reenvío rige la regla de tres campos, o dos con `_____` encima o `>` debajo.

## Tests anteriores cambiados
Los tres autorizados. Dos llevan nombre nuevo, porque el viejo decía lo contrario: `test_lo_citado_dentro_de_un_reenvio_se_conserva` y `test_d11_un_reenvio_conserva_el_hilo_anterior`. El tercero es el final de `test_reenvio_con_comentario_minimo`. Siguen cambiados los dos de la primera ronda (`test_reenvio_con_comentario` y el final de `test_d13_…`). De los míos, `test_las_lineas_de_mas_no_tapan_una_cita_posterior` pasa a ser `test_fuera_de_un_reenvio_las_citas_se_cortan_igual`.

## Comprobado en `408b964` (órdenes desde `wt-saneado`)
- **Suite:** 1.636 tests, 3 saltados, con 3.13, 3.12 y 3.9 (`suite-venv*.txt`). i18n válida con 3.13 y 3.9.
- **`comparar.py` y huella**, 3.13 y 3.9: 0 de 132 correos cambian, `fbf2b22f12dc2a2c434d`, anexo A en 0 de 12 y 0 de 6. S0 no pierde detecciones de `main` en 72 controles ni en 20.000 correos al azar; ninguno cambia al resanearlo.
- **`revision-D4.py`, `-D5.py`, `-D6.py`**, 3.13 (`revisor-despues.txt`): los reenvíos explícitos conservan lo reenviado, **salvo `envio-con-separador`**: S4 toma por firma lo que sigue a `--`, igual que en `main`. Los fallos (a) y (b) de la ronda 6 están cerrados.
- **`azar.py`**, 3.13 y 3.9: 0 pérdidas en 15.000 reenvíos. Llevan cabeceras forzadas: no miden la frecuencia real.
- **`hostiles_y_citas.py`**, 3.13 y 3.9: en 8.000 respuestas sin reenvío no entra ninguna cita que `b870b50` cortara. Con 100.000 caracteres hostiles, peor caso 0,27 y 0,31 s de CPU; el caso más lento es nuevo en el banco.

## Límites
La lista final está en `D-correccion/descripcion-pr.md`. Desaparecen tres: el tope de cinco líneas, el reenvío sin `De:` y el cuerpo con `>` seguido de un pie. Frente a `main` quedan dos pérdidas: el reenvío de Outlook con comentario y sin marca, y los formularios con los cuatro campos (o De/Para/Asunto y una línea con `>`).

**Sin probar:** macOS, correo y clientes reales. Este cambio no lo ha visto aún el revisor. La 3.28.24 debe ponerse encima de `408b964` y rehacer su línea base.
