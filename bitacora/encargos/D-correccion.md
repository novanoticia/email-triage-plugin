# Encargo — corrección del PR 6 (saneado) pedida por el mantenedor, 29-12, 09:07

El mantenedor ha revisado el PR 244 (`perplexity/saneado`, punta `7379930`,
v3.28.23) y ha encontrado dos regresiones frente a `main`. Sigue siendo la
3.28.23: no se sube versión.

## Regresiones que ha visto

a) **Formularios web.** Una frase de introducción y después De/Fecha/Asunto o
   De/Para/Asunto (también From/Date/Subject, y en HTML). Se corta como
   `cita_sin_marcar` y se pierde el mensaje.
b) **Reenvíos con comentario de 30 caracteres o más:** «Mensaje reenviado» y
   «Message transféré» de Thunderbird, y Outlook en español sin línea de
   guiones bajos. `main` los conserva y el PR los corta.

## Qué quiere (sus palabras)

1. Un reenvío no se corta nunca, tenga o no comentario, tampoco el de Gmail.
   Cambia los tres tests que fijan lo contrario, la guía manual y la
   descripción del PR.
2. Una cabecera De/... sin marcas solo corta si trae fecha, destinatario y
   asunto. Bastan dos si va precedida de una línea de guiones bajos o seguida
   de líneas con «>».
3. Reenvío de Outlook: mira si el asunto (RV:, RE:, Fwd:, TR:, WG:) permite
   distinguirlo de una respuesta sin que el resaneado dé otro texto. Si no es
   seguro, déjalo como límite conocido.
4. Tests nuevos para a) y b), que fallen con el código actual del PR.
5. Las otras decisiones del PR (líneas sueltas con «>», comentario corto y sin
   umbral para «buena parte») las acepta como están: no las toques.

## Cómo

- Copia de trabajo: `/home/user/workspace/campana/wt-saneado`, rama
  `perplexity/saneado`. Commits nuevos encima de `7379930`; no reescribas los
  publicados. Sin push.
- **El test va primero.** Un commit con los tests nuevos de a) y b) y con los
  tres tests cambiados, que falla con `7379930`; guarda la salida en rojo.
  Después el arreglo. Los tres tests se cambian porque lo ordena el
  mantenedor: di en el informe cuáles son, qué fijaban y qué fijan ahora. No
  cambies ningún otro test; si otro se pone en rojo, para y dímelo.
- Cubre en los tests: formulario con De/Fecha/Asunto, con De/Para/Asunto y con
  From/Date/Subject, en texto y en HTML; los tres reenvíos de b) con
  comentario de 30 caracteres o más; el de Gmail y el de Apple Mail con
  comentario largo; y la regla del punto 2 por los dos lados (corta con los
  tres campos; con dos, solo si hay guiones bajos antes o líneas con «>»
  después; con dos y sin nada de eso, no corta).
- Punto 3: el resaneado tiene que dar el mismo texto (sanear lo ya saneado,
  y sanear con y sin asunto si `cmd_sanitizar` lo recibe). Si usar el asunto
  rompe eso o exige adivinar, no lo hagas: un test que documente el límite y
  una línea en la guía.
- Lo que arrastre un reenvío (citas viejas dentro de él) es una duda abierta:
  «no se corta nunca» manda. Si hoy hay tests que cortan lo citado dentro de
  un reenvío y no están entre los tres, no los cambies y dime cuáles son y qué
  harías; lo decide el mantenedor.
- Siguen valiendo las condiciones del paquete: anexo A (los tests que ya lo
  cubren) en 0 de 12 y 0 de 6, tiempos de centésimas, el texto saneado de los
  132 correos actuales no cambia ni un carácter (huella
  `fbf2b22f12dc2a2c434d`), S0 no detecta menos, el contrato no cambia y pasa
  toda la suite con Python 3.13 y 3.9. El campo informativo de cortes sigue
  sin llevar texto del correo.
- Actualiza `references/sanitizacion-manual.md` y el changelog de la 3.28.23
  (misma versión). Si cambia texto traducible, mueve la línea base de i18n en
  un último commit aparte.
- Mide también cuántos de los correos de `scripts/correos_ficticios.py` y
  `scripts/correos_lector.py` cambian de texto saneado entre `main`,
  `7379930` y tu punta (deberían ser cero).

## Entrega

Informe en `/home/user/workspace/campana/informes/D-correccion.md` (40 líneas
como mucho): los tests cambiados y los nuevos, el rojo y el verde, qué has
decidido en el punto 3 y por qué, qué queda como límite conocido y el texto
que hay que cambiar en la descripción del PR. Un mensaje final a `/root` de
diez líneas.
