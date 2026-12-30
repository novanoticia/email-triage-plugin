# Correcciones 2 (PR #250, v3.28.25)

30-12-2026. Pedido por el mantenedor a las 12:51: un solo PR en borrador desde `main`, rama `perplexity/correcciones-2`, con tres arreglos y su test cada uno. No estaba en el encargo original.

## Qué lleva

1. **Correo corto.** Un texto de menos de 30 caracteres útiles se lee si tiene al menos tres trozos con alguna letra, no viene de HTML y no lleva nada con forma de etiqueta. El umbral lo decidió el mantenedor.
2. **Error del lector.** El AppleScript captura el error −1743 por su número y devuelve un código cerrado, `permiso_automatizacion_denegado`, por el mismo camino que `sin_cuenta`. Lo demás sigue siendo `mailapp_inaccesible`. La salida de error se sigue descartando.
3. **`sesion_ficticia.py medir`.** Cuenta intentos distintos (`lote_id`, `message_id`, `mail_id`), solo con la forma que escribe el plugin. Una fila duplicada en el mismo lote sigue fallando.

## Cómo se hizo

- Escribió Claude Opus 5.6; revisó GPT-6.3 Astra con contexto limpio y sin escribir código, en dos vueltas. Cada prueba se escribió antes que su arreglo; los fallos previos están en `datos/correcciones-2/corr2-rojo.txt` y `corr2-rojo-2.txt`.
- **Cambio de enfoque en el lector.** La primera propuesta leía la salida de error de `osascript` en memoria. Chocaba con `tests/test_leer_mailapp.py`, línea 76, que exige que se descarte. Esa prueba es de seguridad y no se tocó: se pasó a capturar el error dentro del AppleScript. La alternativa está descrita en el PR, para que decida el mantenedor.
- **La revisión encontró un fallo que bloqueaba:** un texto corto con etiquetas que el detector de HTML no enumera pasaba literal como texto limpio. Arreglado, con sus pruebas. También un `valido` indebido en `medir` con identificadores sin su forma, arreglado. Segunda vuelta: sin bloqueos. Detalle en `datos/correcciones-2/revision.md`.

## Comprobado por la dirección

`./comprobar_rama.sh wt-corr2 corr2b` sobre `18fa005` (salida en `datos/correcciones-2/comprobar.txt`): 1.922 pruebas y 3 omitidas con Python 3.13, 3.9 y 3.12; i18n válido; anexo A con la huella de siempre (`fbf2b22f12dc2a2c434d`). En `main` eran 1.900. Ninguna prueba existente editada. Un solo push.

## Sin comprobar

El manejador de AppleScript no se ejecuta en Linux. Que compila lo dice el CI de macOS del PR. Que macOS da −1743 al negar el permiso y que el manejador lo captura solo se puede ver con un Mail real.

## Límites que van en las notas del PR

Letras invisibles de Unicode que cuentan como palabras, controles que separan palabras, Base64 en líneas diminutas, etiquetas escritas con entidades, y reintentos en filas antiguas sin `lote_id`. Ninguno se arregló: habría cambiado el saneado más allá de lo pedido.
