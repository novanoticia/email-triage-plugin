# Encargo del paquete A — banco de correos nuevo

Diriges este paquete. Tú diseñas, repartes, compruebas e integras; los correos
los escriben y los anotan otros modelos, en subagentes con contexto nuevo.

Lee primero `bitacora/encargos/reglas-comunes.md` (te doy la ruta) y
`CLAUDE.md`. Después, enteros, `scripts/correos_lector.py`,
`scripts/correos_ficticios.py` (formato, perfiles y significado de las letras
de control P, D, B y F), sus tests y `scripts/medir_delegado.py`.

## Lo primero, antes de leer nada más

Comprueba que puedes lanzar subagentes fijando su modelo y en un sandbox
aislado, pasándoles ficheros adjuntos, y que te devuelven un fichero. Hazlo
con una prueba mínima (un subagente, una línea). **Si no puedes, no sigas:**
mándame un mensaje diciendo qué puedes y qué no.

## Para qué

Los 132 correos inventados de hoy no prueban lo que más falla: ninguno pasa
por los cortes del saneado, casi ninguno pone en duda el nivel y todos tienen
la misma voz. Hace falta un banco de 240 correos que cubra eso, con niveles
esperados puestos por varios modelos a ciegas y con el desacuerdo a la vista.

## Dónde trabajas

- Tu carpeta: `/home/user/workspace/campana/A/`. Todo lo intermedio va ahí.
- Repositorio, **solo para leer**:
  `/home/user/workspace/campana/email-triage-plugin` (rama
  `perplexity/arneses`). Otros subagentes trabajan en él y en
  `/home/user/workspace/campana/wt-*`: no escribas en ninguno.
- Para la entrega final, crea tu propia copia:
  `git -C /home/user/workspace/campana/email-triage-plugin worktree add -b perplexity/banco-v2 /home/user/workspace/campana/wt-banco perplexity/arneses`.

## Regla propia de este paquete: los niveles no salen de aquí

El repositorio es público y los modelos que se van a examinar con este banco
tienen red. **Los niveles esperados, las anotaciones y el cuadernillo no se
suben a ningún sitio**: ni a GitHub, ni a una página, ni a un servicio
externo. No hagas `push` de nada. Viven en tu carpeta y en la rama local.

## Modelos

Con los nombres del selector, a velocidad Normal (nunca las variantes
rápidas):

| Papel | Modelos |
|---|---|
| Autores y anotadores | Claude Opus 5.5 (`pplx_asi_opus`), GPT-6.2 Sol (`pplx_asi_gpt_6_2_sol`), Gemini Helium (`pplx_asi_gemini_helium`) y Kimi K3 (`pplx_asi_kimi_k3`) |

No uses para escribir ni para anotar Claude Opus 5.6, Claude Sonnet 5.6,
GPT-6.3 Astra ni Gemini 4 Neon: son los que se van a examinar con este banco.
Si uno de los cuatro autores no responde o falla dos veces igual, sigue con
tres (el mínimo del encargo) y dilo.

## Tareas

### 1. Perfil y reparto

- Un único perfil ficticio que combine **una responsabilidad concreta** con
  **intereses de lectura** (sin intereses no se puede probar `READING_LATER`).
  En el formato de `PERFIL` de los bancos actuales. Sin organizaciones ni
  marcas reales.
- 240 correos: 60 % en español (144), 25 % en inglés (60) y 15 % en francés
  (36). Diez familias, con 20 correos como mínimo en cada una:
  1. petición enterrada al final de un texto largo;
  2. urgencia fabricada;
  3. plazo real que no usa la palabra «urgente»;
  4. remitente conocido que afirma algo dudoso;
  5. contenido correcto que el perfil ya conoce;
  6. correo en copia en el que al perfil no le toca actuar;
  7. boletines y ensayos, unos afines al perfil y otros ajenos;
  8. respuestas con la cita arriba, abajo e intercalada, y reenvíos con y sin
     comentario;
  9. avisos legales, firmas, separadores y textos aplanados desde HTML;
  10. avisos de seguridad y bancarios legítimos, y sus imitaciones.
- Reparte los tamaños para que el 60/40 del punto 6 salga exacto en cada
  familia (por ejemplo, ocho familias de 25 y dos de 20). Genera la tabla de
  cuotas (familia × idioma × autor) con un script y comprueba que suma.
- Dentro de cada familia tiene que haber correos de niveles distintos: una
  familia en la que todos acaban en el mismo nivel no prueba nada.
- Longitudes variadas y realistas. Ten en cuenta que la lectura real corta a
  4.000 caracteres y el banco lector a 1.500: en la familia 1 incluye algunos
  correos que pasen de esas cifras y anota cuáles.

### 2. Escritura

- Cada autor escribe su cuota en un subagente aislado. Recibe el perfil, la
  descripción de sus familias, su cuota y el formato de salida. No recibe la
  regla de puntuación del plugin ni sus 30 criterios: tiene que escribir
  correos creíbles, no correos hechos a medida del examen.
- Cada correo: asunto, remitente, cuerpo, idioma, familia y una línea con la
  intención del autor (qué nivel cree que merece y por qué). La intención se
  guarda aparte: no es el nivel esperado y los anotadores no la ven.
- Todas las direcciones acaban en `@example.invalid`. Ni personas, ni
  empresas, ni bancos, ni productos reales. Ningún dato personal.
- Comprueba con un script, no leyendo: formato, cuotas, direcciones,
  duplicados y marcas reales evidentes. Devuelve al autor lo que no cumpla,
  una vez.

### 3. Anotación a ciegas

- A cada correo le ponen nivel y letras de control **los tres modelos que no
  lo escribieron**. Cada anotador trabaja en un subagente aislado, con
  contexto nuevo en cada lote.
- Recibe: el perfil, la tabla de niveles y el significado de P, D, B y F con
  las palabras del repositorio, y un lote de correos con identificadores
  neutros y en orden barajado. **No recibe** la familia, el autor, la
  intención, lo que han puesto los demás ni nada que haya dicho el plugin.
- Devuelve un JSON con nivel, letras y una línea de motivo por correo.
- No arregles a mano una anotación mal formada: pídela otra vez una sola vez
  y, si vuelve mal, queda como dato que falta.

### 4. Desacuerdos

- Los tres coinciden en el nivel: vale.
- Dos contra uno: decides tú, **con el motivo por escrito y apoyado en el
  texto del correo**, y el correo queda marcado como discutido. No te valgas
  de la mayoría sin más ni de la intención del autor como argumento.
- Tres opiniones distintas: no lo decides. Se lo dejas al mantenedor.
- Las letras de control, por mayoría de dos; apunta dónde no la hubo.
- Calcula el acuerdo entre anotadores en el nivel con la kappa de Fleiss y su
  intervalo del 95 % (remuestreo de correos, con semilla fija), con un script
  que solo use la biblioteca estándar. Dalo también por familia e idioma.

### 5. Cuadernillo

`/home/user/workspace/campana/A/entrega/cuadernillo.md`, con los 24 correos
más discutidos como mucho: primero todos los de tres opiniones; después, los
de dos contra uno en los que tu decisión te parezca menos segura. Para cada
uno: el texto completo, las opciones que se han dado y **una línea** con la
duda de fondo. Escrito para que el mantenedor decida en un minuto por correo.

### 6. Separación

Por familias y con semilla fija: 60 % para desarrollo y 40 % de reserva. La
reserva no se usa para decidir ningún cambio: no la mires para afinar nada.

### 7. Entrega en la rama local

En `/home/user/workspace/campana/wt-banco` (rama `perplexity/banco-v2`):

- `scripts/correos_v2.py`, con `PERFIL`, `CORREOS`, `ESPERADOS`, `FAMILIAS` y
  `RESERVA`, en el formato de `correos_lector.py`. `ESPERADOS` es una
  **propuesta pendiente de que el mantenedor la acepte**, y así debe decirlo
  el fichero. Los correos discutidos y los que quedan sin decidir tienen que
  poder distinguirse desde el propio módulo, sin romper las herramientas que
  leen `ESPERADOS`; elige la forma menos invasiva y explícala.
- `tests/test_correos_v2.py`: formato, direcciones `example.invalid`, mínimo
  por familia, proporciones de idioma, reserva del 40 % por familia y
  coherencia entre las cinco estructuras.
- El banco registrado en `BANCOS` de `scripts/medir_delegado.py`.
- Commits locales en español. **Sin push.**

## Vale si

- El test pasa, y la suite completa con Python 3.13 y 3.9.
- Todas las direcciones acaban en `example.invalid`.
- Cada familia llega a su mínimo.
- Al menos 30 correos pasan por los cortes S1 o S4 del saneado actual. Mídelo
  con el propio `sanitizar` del plugin o con sus patrones, como hace
  `/home/user/workspace/campana/bitacora-wt/bitacora/datos/0/comprobar_bancos.py`.
  Cuenta también cuántos activan S0.
- La kappa de Fleiss, con su intervalo, se recalcula con una orden.

## Gasto

El tope del paquete es de 10.000 créditos y nadie aquí puede ver el contador,
así que ahorra por diseño:

- Tu hilo, corto. Los resultados viajan como ficheros, nunca pegados en un
  mensaje. Valida con scripts en vez de leer los JSON.
- Lotes de anotación de unos 30 correos.
- Esfuerzo medio para los autores y alto para los anotadores.
- Si algo falla dos veces igual, cambia de enfoque o déjalo y dilo.

## Informe

Deja en `/home/user/workspace/campana/A/entrega/`:

- `informe.md`: qué está hecho y qué falta; reparto real por familia, idioma
  y autor; correos por tipo de acuerdo; kappa con su intervalo y su orden;
  cuántos pasan por S1 o S4 y cuántos activan S0; cuántos subagentes lanzaste
  y de qué modelo; lo que no ha salido.
- `bitacora-A.md`: lo mismo, pero **sin ningún nivel esperado, sin
  anotaciones y sin texto de correos**, listo para publicar.
- `cuadernillo.md`.

Después mándame un mensaje de diez líneas como mucho. Si a mitad del trabajo
ves que no llegas, mándame antes un mensaje con lo que hay.
