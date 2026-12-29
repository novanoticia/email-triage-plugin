# Encargo — PR 8, correcciones (v3.28.24)

Rama `perplexity/correcciones`, copia `/home/user/workspace/campana/wt-corr`,
sale de `main` (`843a57e`, v3.28.23). Sin push. La versión (3.28.24, con
`./scripts/bump-version.sh` y changelog) y la línea base de i18n se hacen al
final, cuando estén todos los arreglos: de momento, solo tests y arreglos.

## Primer caso, del mantenedor (29-12, 10:33)

HTML con «El lun, 5 dic 2026 a las 10:00, Ana escribió:<br>» (o una cabecera
de Outlook), debajo citas con `&gt;` y debajo la respuesta. La respuesta se
pierde como `cita_sin_marcar`. En francés y con cabecera de Outlook en
español, la 3.28.22 la conservaba. Sin hora en la atribución funciona bien.

- Reproduce primero, con órdenes, en la 3.28.22 (`59456ad`), en `main` y por
  idioma (es, en, fr, de, it), con atribución con y sin hora y con cabecera de
  Outlook; di en cuáles se pierde la respuesta y en cuáles ya se perdía.
- Test primero (que falle en `main`), después el arreglo mínimo.
- Condiciones del saneado, las de siempre: huella `fbf2b22f12dc2a2c434d`, 0 de
  132 correos cambian, S0 no detecta menos, resaneado estable (también con y
  sin asunto), tiempo con 100.000 caracteres, suite con 3.13 y 3.9. Los
  límites que el mantenedor aceptó en el PR 244 no se tocan, y ningún reenvío
  explícito pierde lo reenviado: repite `informes/revision-D4.py` a `D7.py` y
  tu `azar.py`.

Entrega: informe en `/home/user/workspace/campana/informes/correcciones.md`
(se irá ampliando con cada arreglo) y un mensaje de ocho líneas a `/root`.

## Segundo bloque: fallos confirmados en la revisión adversarial de E

Tres revisores (GPT-6.3 Astra, Gemini Helium y Grok 4.7) dieron 23 hallazgos
sobre `main`; un cuarto modelo (Claude Opus 5.6) intentó refutarlos: 10
confirmados, 2 dudosos y 12 refutados. Tabla y motivos en
`/home/user/workspace/campana/informes/E2-refutacion.md`; un test en rojo por
confirmado en `informes/E2-refutacion/`.

Se arreglan C1 a C8. C9 y C10 se dejan documentados.

| Id | Qué pasa | Arreglo mínimo previsto |
|---|---|---|
| C1 | Con `datos_bancarios: true`, un IBAN o una tarjeta con raya, puntos, « - » o ancho completo se envía | NFKC y más separadores en `_hay_iban` y `_hay_tarjeta` |
| C7 | Un término privado partido por ciertos caracteres invisibles se envía | Quitarlos solo en `normalizar_privacidad` |
| C2 | Un `config.yaml` de la base que es un enlace roto o un directorio hace que el filtro de la base se ignore sin avisar | `os.path.lexists` en vez de `isfile` |
| C3 | Si la última línea del diario no acaba en salto, el registro siguiente se pega y se pierde con `ok: true` | Mirar el último byte bajo el bloqueo y anteponer un salto |
| C4 | Una escritura a medias devuelve `ok: true` | Comprobar lo escrito; si falta, volver al tamaño previo y `ok: false` |
| C5 | Un reintento `fallido` tapa un movimiento ya `confirmado` y se deja de ofrecer deshacer | Conservar el intento confirmado y no deshecho en `_estado_sesiones` |
| C6 | Un lote sin recibo sale `valido` si su `session_id` es anterior al 18-10-2026 | Mirar `falta_recibo` antes que `legado` en `cmd_verificar_sesion` |
| C8 | Python 3.9 no lee fechas con `+0100` ni con décimas, y la corrección no se aprende | Normalizar en `_parse_ts` |

Cómo:
- Encima de `031901f`, en `wt-corr`. **Un par de commits por fallo** (test en
  rojo, arreglo), en este orden: C1+C7, C2, C3+C4, C8, C5, C6. C5 y C6 van los
  últimos y separados porque cambian lo que responden `estado-log` y
  `verificar-sesion` en esos casos: el mantenedor tiene que poder quitarlos
  con un `git revert` limpio. Compruébalo.
- Parte de los tests del refutador, pero pásalos a `tests/` con el estilo del
  repositorio y hazlos más duros si puedes: el arreglo mínimo no debe ser solo
  el que hace pasar ese test.
- Antes de cada arreglo, intenta tú también refutar el hallazgo. Si alguno no
  se sostiene, no lo arregles y di por qué.
- **El filtro de privacidad solo puede retener más, nunca menos; S0 no detecta
  menos; el contrato no cambia** (mismas claves y formatos; nada que no podía
  lanzar lanza ahora). En C1, comprueba que no se retienen números corrientes
  (teléfonos, referencias, importes, fechas): mide cuántos correos de los
  bancos `correos_ficticios.py` y `correos_lector.py` pasan a retenerse (debe
  ser cero o estar justificado uno a uno).
- En C4, que el diario quede como estaba si la escritura falla, también con
  dos procesos a la vez.
- No toques `SKILL.md` (como mucho, una línea si es imprescindible) ni valores
  por defecto.
- Al final, y solo al final: `./scripts/bump-version.sh 3.28.24`, entrada en
  `CHANGELOG.md` (incluye el caso del saneado de `031901f`) y la línea base de
  i18n en un último commit aparte.
- Suite con Python 3.13 y 3.9 e `i18n_validar.py`; huella
  `fbf2b22f12dc2a2c434d`.

Entrega: amplía `/home/user/workspace/campana/informes/correcciones.md` con
una tabla (fallo, test, rojo, verde, líneas, efecto en datos ya guardados) y
los límites que queden. Un mensaje de diez líneas a `/root`.
