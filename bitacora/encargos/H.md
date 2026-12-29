# Encargo del paquete H — Estándares ICD 203 pendientes

Lee primero `/home/user/workspace/campana/bitacora-wt/bitacora/encargos/reglas-comunes.md`
y `CLAUDE.md` entero. Después, `ROADMAP.md` (bloque P2 completo y lo que
enlace), `docs/diseno-historiales.md` y `docs/diseno-remitentes-lectura.md`
como modelos de estilo, y el código que haga falta para saber qué existe ya.

## Para qué

Que el mantenedor pueda decidir qué hacer con las filas sin cerrar de la tabla
P2 del `ROADMAP.md`. Su objetivo general: «un plugin más fiable y con pruebas
de que lo es. No quiero más funciones ni más código del necesario».

## Dónde trabajas

Copia de trabajo: `/home/user/workspace/campana/wt-docs`, rama
`perplexity/docs-campana`, que sale de `main` (`59456ad`, v3.28.22).

## Tarea

Solo un documento, `docs/diseno-icd203-pendientes.md`, **sin código**: ni en
`plugins/`, ni tests, ni cambios en `ROADMAP.md` o `SKILL.md`.

Para estas cuatro filas:

1. calidad y credibilidad de las fuentes;
2. coherencia entre razones y nivel (argumentación clara y lógica);
3. explicación de cambios respecto a sesiones anteriores;
4. relevancia para el destinatario;

incluye, de cada una:

- propuesta concreta;
- ejemplo de salida antes y después, con un correo inventado (direcciones
  acabadas en `example.invalid`);
- si va en Python o en el modelo, y por qué;
- coste: líneas aproximadas, campos nuevos del contrato, tokens de más por
  correo si va en el modelo;
- riesgo, incluido el de seguridad: ninguna salida nueva puede exponer al
  modelo texto sin sanear ni datos que el filtro `no_enviar_a_externos` retiene;
- test con el que se comprobaría;
- recomendación: **hacer, aplazar o descartar**, con el motivo.

## Condiciones

- El «antes» es la salida real de hoy: obtenla ejecutando el plugin con el
  correo inventado (`EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1`)
  y pon al lado la orden. El «después» es una propuesta y se rotula así.
- Separa siempre lo comprobado (con su orden), la hipótesis y la propuesta.
  Antes de proponer algo, comprueba en el código si ya existe en parte.
- «Descartar» y «aplazar» son respuestas válidas y bien vistas: no recomiendes
  hacer algo solo por completar la tabla. Si una fila ya está cubierta por lo
  que hay, dilo con la prueba.
- Lo reservado al mantenedor no se propone como hecho: pesos, umbrales,
  rangos, valores por defecto, el contrato y `SKILL.md` más allá de una línea.
  Si una propuesta lo toca, márcalo.
- No inventes cifras. Si citas el texto de ICD 203, enlaza la fuente y léela;
  si no la has podido leer, dilo.
- Español de España, llano, sin relleno. Como mucho 250 líneas.
- El documento acaba con la nota «Elaborado con asistencia de IA; requiere
  revisión humana.»

## Entrega

Un commit local con el documento (sin push; el trailer de las reglas comunes).
Comprueba que `python3 -m unittest discover -s tests -t .` y
`python3 scripts/i18n_validar.py` siguen en verde: hay tests que recorren `docs/`.
Informe en `/home/user/workspace/campana/informes/H.md` (30 líneas como mucho)
y un mensaje final a `/root` de diez líneas: qué has comprobado, qué
recomiendas para cada fila y qué no has podido comprobar.
