<!-- i18n:inicio -->
<!-- Referencia del bloque «IDIOMA DE SALIDA» del SKILL.md. El SKILL.md conserva la regla
única, el atajo sin script, la orden, lo que no se traduce, el alcance y el límite de
seguridad. Aquí va, tal cual, lo que solo hace falta si se ejecuta el script o el idioma
no es `es`. -->

## Idioma de salida: salida del script, persistencia, aviso de IA y fallo seguro

Devuelve `idioma`, `origen`, `avisos` y `disponibles`; el código se normaliza
(`EN`, `en-US`, `fr_FR.UTF-8` → `en`, `en`, `fr`). Si `avisos` trae `entrada_invalida`,
descarta el resultado y aplica la regla a mano. Si el código está vacío, mal formado o
sin catálogo, se opera en `es` y se muestra el aviso (`aviso.idioma_desconocido` más la
lista de `disponibles`) **antes de la primera sección**, no como comentario final. Si
trae `repetida`, se usa la primera marca y se dice en una línea (texto libre).

**Persistencia.** Cada invocación de `/triage` decide su idioma por esta regla y no
hereda el de una anterior. Un mensaje de seguimiento de la misma conversación **sin**
`/triage` ni marca conserva el idioma de la última invocación (con su `aviso.ia`); una
marca nueva en ese mensaje lo cambia.

**Aviso de IA.** Con `en` o `fr`, la **primera línea de toda salida traducida**
—resumen, preguntas de parada, errores y aviso de idioma— es `aviso.ia`, antes de
cualquier otra línea (también del anuncio de modo simulación o rutina y de las marcas
de hora); en `es` no se muestra ningún aviso.

**Fallo seguro.** Si no puedes cargar el catálogo, opera en `es` y escribe: "Se
continúa en español (no se pudieron cargar los catálogos de idioma). / Continuing
in Spanish (language catalogs could not be loaded). / On continue en espagnol
(catalogues de langue introuvables)." Como nada sale traducido no hace falta
`aviso.ia`; si aun así escribes algo en `en` o `fr` sin catálogo, antepón el aviso de IA
en ese idioma: «AI-generated translation, not reviewed by a human.» / «Traduction
générée par une IA, non relue par un humain.»
<!-- i18n:fin -->
