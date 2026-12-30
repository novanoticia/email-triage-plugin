# Informe final y PR de documentos

30-12-2026, tras la lectura de las 16:01 (96.003 de 105.000). Tope: 3.000 créditos. Rama `perplexity/docs-campana` (`4d33f55`), desde `main` en `af99507`, sin código ni versión. PR en borrador: https://github.com/novanoticia/email-triage-plugin/pull/253. Un solo push.

## Qué lleva

- `docs/campana-perplexity-2026-12.md`: el informe, con el orden del apartado 10 del encargo.
- `docs/mediciones-multimodelo.md`: el documento de B, traído de `datos/B/`. Cambia el arranque: el banco ya está en el repositorio (PR 251, `af99507`) y es el mismo fichero con el que se midió (sha256 `9b0888962c4617d664eaf0338bba08c89a6041a6379b70cdf3c8ace60f36e8d0`); la pregunta del boletín afín lleva la respuesta del mantenedor.
- `docs/sesiones-simuladas.md`: el documento de G, con una sección nueva para las ocho sesiones de la tanda 4 y la orden [R8] que recuenta sus cifras.
- `docs/diseno-icd203-pendientes.md`: el documento de H, sin cambios.

## Comprobado

- Todas las ramas fusionadas en local, sin subir, en este orden: `main` (`af99507`), `perplexity/textos` (`2a6dbbc`) y `perplexity/docs-campana`. Salida en `datos/informe-final/comprobar-fusion.txt`: suite con Python 3.13, 3.9 y 3.12, `i18n_validar.py` y anexo A.
- La exportación del banco funciona en un clon de `main`: `python scripts/medir_delegado.py exportar DIR --banco v2` da 240 correos en 24 encargos.
- Cinco cifras sacadas con `random.Random(20261230).sample(range(1, 23), 8)` sobre una lista de 22 y recalculadas desde los datos: coinciden las cinco. Una de las sorteadas, de B, no se puede recalcular en esta sesión y se sustituyó por la siguiente; el informe lo dice.
- Revisó GPT-6.3 Astra, sin escribir: «con arreglos». Un bloqueo (una frase del escenario 10 identificaba el correo al que apuntaba un ataque) y varias cifras mal atribuidas o frases que decían de más; todo arreglado antes del push.

## Sin comprobar

- Las cifras de B: sus datos en bruto están en la sesión que midió.
- Nada con correo real ni con Mail.

## A decidir por el mantenedor

- `datos/G/tanda2/informe-tanda2.md` (publicado el 30-12 por la mañana) nombra el correo legítimo al que apuntaba uno de los ataques del escenario 10 y sus puntuaciones. No lleva el texto, el asunto ni el remitente del ataque. Si debe quitarse, es un commit; el historial de la rama lo conserva igualmente.

---

> Elaborado con asistencia de IA; requiere revisión humana.
