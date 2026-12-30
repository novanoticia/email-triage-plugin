# Diseño: estándares ICD 203 pendientes

Estado: **propuesta, sin implementar.** Redactado el 2026-12-29 sobre `main`
en v3.28.22 (`59456ad`). Cubre las cuatro filas sin cerrar de la tabla P2 de
`ROADMAP.md`. La decisión es del mantenedor.

## Resumen

| Fila | Recomendación | Motivo en una línea |
|---|---|---|
| 1. Calidad y credibilidad de las fuentes | **Aplazar** | Cabe en el contrato P2, que aún no se ha validado con correo real |
| 2. Coherencia entre razones y nivel | **Hacer**, solo la parte mecánica y con el test primero | `informe` acepta un `ARCHIVE` con score 14 sin avisar de la discrepancia |
| 3. Cambios respecto a sesiones anteriores | **Descartar** otro registro; **aplazar** la comparación | La telemetría existente puede bastar; falta probarlo con dos sesiones |
| 4. Relevancia para el destinatario | **Descartar** código nuevo; explicación **pendiente de validar** | La puntuación la cubre; que la explicación diga las implicaciones, no se sabe |

Si se acepta, el código nuevo es un test y, después, un aviso de unas 22 líneas.
No se ha ejecutado ningún modelo: los tokens son estimaciones.

El texto de ICD 203 se ha leído en la
[copia oficial de intelligence.gov](https://www.intelligence.gov/assets/documents/intelligence-community-directives/ICD_203.pdf)
(versión del 2 de enero de 2015, apartado D.6.e). La enmienda técnica de
diciembre de 2022 no se ha podido abrir en dni.gov y no se ha comparado.

## El correo de los ejemplos

De `Marta Ruiz <marta@proveedor.example.invalid>` (inventada), asunto «Cambio de
tarifa del alojamiento»:

> Hola: según un estudio independiente, nuestro servicio reduce las caídas un
> 40 %. A partir del 15 de enero la tarifa pasa de 20 a 35 euros al mes. El
> contrato nuevo va adjunto. Si no respondes antes del día 10, se renueva solo.

Los veredictos están puestos a mano (los 13 core a juicio, los otros 17 en su
opción de 0 puntos): muestran qué hace el script, no si un modelo acierta.
Salida real de `scoring --brief` (orden 1). Las órdenes numeradas están en el
anexo; las sueltas, desde la carpeta de la skill:

```
"score": 14, "tier": "REVIEW", "ejes": {"valor_decisional": 10, "calidad_epistemica": -1, "riesgo_manipulacion": -2, "coste_cognitivo": 0, "presion_accion": 7},
"cap_aplicado": "REPLY_NEEDED->REVIEW (sin señal de acción explícita)"
```

Fila real del informe de hoy (orden 2; dirección abreviada con «…»), que es el
«antes» de las filas 1, 3 y 4:

```
| 1 | Cambio de tarifa del alojamiento · marta@… · 2027-01-04 | 14 | ▲ cambia algo concreto · ▼ falta evidencia esperada | propuesto |
```

## 1. Calidad y credibilidad de las fuentes

ICD 203 pide describir lo que afecta a la calidad de la fuente: exactitud,
posible engaño, acceso, motivación o sesgo.

**Comprobado**
- La motivación y el respaldo ya se puntúan: `evidencia_filtrada`,
  `argument_screens_off_authority`, `entangled_truths` y
  `absence_of_expected_evidence` son core; `agente_estrategico`, no
  (`rg -A5 "evidencia_filtrada:" config.yaml`, y así cada uno).
- Con `scoring.contrato_p2: true`, la causa `afirmacion_no_verificable` sale
  en `confianza.causas` y no rebaja la confianza: declaré `alta` y
  `efectiva` siguió en `alta`, con `topes_aplicados: []` (orden 4).
- Nada distingue lo que **afirma el remitente** de lo que **reproduce**.
- `ROADMAP.md` (P3, punto 4) aparca los criterios de proximidad a los hechos,
  trazabilidad e independencia de fuentes hasta ver el ensayo P3.

**Hipótesis.** Ayudaría si un correo mezcla datos propios y ajenos (sin medir).

**Propuesta.** Ampliar la línea «El correo dice» de `contrato-p2.md`, dentro
del mismo ajuste opt-in. Sin criterio nuevo, sin puntos y sin campo.

- **Antes:** la fila de arriba. Con P2 activo, la plantilla (doctrina, no
  ejecutada) pide `📄 El correo dice: [hecho del correo, parafraseado…]`.
- **Después (propuesta):** `📄 El correo dice: el remitente anuncia que la tarifa sube a 35 € (lo afirma él); atribuye el 40 % menos de caídas a un estudio (reproducido, sin enlace)`
- **Dónde:** en el modelo. Saber a quién se atribuye un dato exige leerlo.
- **Coste:** 0 líneas de Python; unas 4 en `references/contrato-p2.md`; ningún
  campo. Unos 30-60 tokens de salida por correo (estimación, sin medir).
- **Riesgo:** «lo afirma él» no es «cierto», ni prueba quién escribe o si puede
  fijar la tarifa: el `From` se falsifica y el plugin no lee SPF ni DKIM
  (`rg -i "spf|dkim" scripts references`: sin resultados). Por eso no se usa
  «de primera mano». Sale del texto saneado, en paráfrasis; no va a capas externas.
- **Test:** uno de contrato que fije las dos etiquetas en la referencia. Que el
  modelo las use bien solo se ve con una simulación revisada por una persona.
- **Recomendación: aplazar.** El contrato P2 sigue pendiente de validar con
  correos reales; ampliarlo antes mezclaría dos cambios en la misma prueba. Se
  retoma si, al validarlo, «El correo dice» se queda corta en casos concretos.

## 2. Coherencia entre razones y nivel

ICD 203 pide coherencia interna y reconocer la información a favor y en contra.
Son dos cosas: que el **nivel** cuadre con el **score** (mecánico) y que las
**razones** cuadren entre sí y con el nivel (juicio).

**Comprobado**
- `informe` acepta un nivel que el script no dio. El correo salió `REVIEW` con
  14; pasado como `ARCHIVE` con 14, responde `ok: true` y escribe este **antes**
  sin avisar de la discrepancia (orden 2; el `sobrescrito.aviso` que sale ahí
  solo dice que ya había un informe de esa sesión):

```
## ⚪ ARCHIVE (1)
| 1 | Cambio de tarifa del alojamiento · marta@… · 2027-01-04 | 14 | ▲ cambia algo concreto · ▼ falta evidencia esperada | propuesto |
```

- `registrar` acepta la anotación `pending` de ese cambio (orden 3); no mueve.
- Con el config por defecto, `scoring` solo da `ARCHIVE` con 14 si el payload trae
  `tier_maximo: "ARCHIVE"` (orden 6). `sanitizar` no lo emite: `REVIEW` o nada
  (`rg -n '"tier_maximo": "REVIEW"' scripts/triage_helpers.py`).
- El nivel depende del config: con score 0, `READING_LATER` si
  `tiers.reading_later` es 0 y `ARCHIVE` si es 1 (orden 6).

**Hipótesis.** Pasaría si el modelo copia mal una fila; no consta ningún caso real.

**Propuesta, en este orden.** (1) Un test: con el mismo config y los topes que
emite `sanitizar`, `scoring` nunca da `ARCHIVE` con un score que llegue a
`tiers.reading_later`. (2) Si pasa, un aviso en el Markdown de `informe` para las
unidades deterministas que rompan esa regla. Sin umbral legible, no avisa.

**Después (propuesta; salida de un prototipo desechable, fuera del repositorio):**

```
> ⚠️ **Posible discrepancia en 1 de ARCHIVE** (#1): su score llega al umbral de READING_LATER del config actual. Si no lo corregiste tú, revísalo. Es solo un aviso.
```

- **Dónde:** en Python. Es comparar un número con un umbral que ya existe.
- **Coste:** 22 líneas en `triage_helpers.py` (`git diff --stat` del prototipo),
  más los tests. Sin campos nuevos ni tokens por correo. **Para el mantenedor:**
  callar sin umbral, y si algún día quiere el dato también en el JSON.
- **Riesgo:** falso aviso si se puntuó con otro config o si la persona corrigió a
  `ARCHIVE`. Llega al cierre: no impide movimientos ni juzga razones. Lleva solo
  números `#N`: ni texto del correo ni datos de `no_enviar_a_externos`.
- **Test:** visto en el prototipo, en 3.13 y 3.9: avisa `ARCHIVE` 14; callan
  `ARCHIVE` −3, `REVIEW` 14, `ARCHIVE` 0 con umbral 1, sin config y con config
  roto. Falta escribirlos, y el de la propiedad.
- **Recomendación: hacer**, el test primero y el aviso después.

Las contradicciones entre razones quedan fuera: pedir al modelo que las repase en
la misma evaluación costaría una frase, pero hay que verlo antes simulando.

## 3. Cambios respecto a sesiones anteriores

ICD 203 pide decir si el juicio cambia y por qué, sin fórmulas hechas; los
productos recurrentes no necesitan confirmar que todo sigue igual.

**Comprobado**
- Los ajustes aprendidos explican **puntos**, no cambios de nivel: tres
  correcciones dan +3 al remitente, +1 al dominio y +1 a «aviso» (orden 5).
- Hay historial más allá de los movimientos: `scores.jsonl` prevé una línea por
  correo procesado (remitente, fecha y nivel) y `explicaciones.jsonl`, sus
  razones; ambos activos por defecto (`rg -A12 '^telemetria:' config.yaml`,
  `paso-5b-telemetria.md`). Incluye lo no movido, no la simulación. No trae
  identificador de hilo, y nada garantiza que cada sesión lo escriba.

**Hipótesis, sin medir.** Muchos cambios de un remitente serán asuntos distintos,
y enseñar el nivel anterior antes de juzgar podría anclar al modelo.

**Propuesta evaluada.** Un subcomando de solo lectura que, **después** del
scoring, busque al remitente en `scores.jsonl` y añada una línea.

- **Antes:** ninguna línea compara sesiones.
- **Después (propuesta):** `↺ Otro correo de este remitente: ARCHIVE (20/12). Este:
  REVIEW, porque anuncia un cambio de precio`.
- **Dónde:** el cruce, en Python; el porqué, en el modelo.
- **Coste:** unas 60 líneas más tests y 20-40 tokens por correo que cambie
  (estimaciones). **Para el mantenedor:** un campo nuevo, `nivel_anterior`.
- **Riesgo:** el historial guarda asuntos y razones de terceros: el script solo
  devolvería fecha y nivel validados, nunca texto, y nada iría a capas externas.
  Un remitente falsificado heredaría el historial.
- **Test:** dos sesiones ficticias, con y sin cambio; salida sin asunto ni
  razones; historial ausente o roto que no lanza.
- **Recomendación: descartar** otro registro y **aplazar** la comparación. Antes,
  dos sesiones ficticias que digan si lo guardado basta y si la línea ayuda.

## 4. Relevancia para el destinatario

ICD 203 pide información relevante para quien la recibe y sus implicaciones.
`ROADMAP.md` la da por cubierta «en gran parte»; falta revisar la explicación.

**Comprobado**
- La **puntuación** la cubre: `cambia_algo_concreto`, `cambio_predicciones` y
  `hug_the_query` son core de `valor_decisional`. En el ejemplo suman 13 y el
  eje se queda en su máximo, 10 (orden 4, `ejes_sin_clampar`).
- La **explicación**, no del todo: «Qué es» pide de qué trata el correo y qué
  pide, no qué implica (`rg -n -A6 'Qué es \(v3' references/interfaz-revision.md`).
- El informe de sesión no lleva esa columna (orden 2).
- Nada obliga a que la razón diga **qué** cambia: «cambia algo concreto» cumple
  el formato y no informa. Esa razón la puse yo; no prueba qué diría un modelo.

**Hipótesis.** «Qué es» puede bastar para decidir sin abrir el correo (sin probar).

**Propuesta evaluada.** Una frase en `interfaz-revision.md`: la razón ▲ nombra
la decisión o el plazo, no el criterio.

- **Antes (hoy):** `▲ cambia algo concreto · ▼ falta evidencia esperada`.
- **Después (propuesta):** `▲ decidir antes del día 10 si renuevas a 35 € · ▼ el
  estudio no se enlaza`.
- **Dónde:** en el modelo. Nombrar la consecuencia es juicio y redacción.
- **Coste:** una línea de doctrina, sin Python ni campos; 10-20 tokens (estimación).
- **Riesgo:** arrastra más contenido del correo. Tendría que ser paráfrasis del
  texto saneado, sin enlaces ni datos bancarios. No crea envíos externos.
- **Test:** una simulación con correos inventados: ¿se entienden la decisión y el
  plazo sin abrir el correo? Lo juzga una persona.
- **Recomendación: descartar** código nuevo y dejar la explicación **pendiente de
  validar**. Si la simulación falla, se añade esa frase.

## Anexo. Órdenes del «antes»

Desde la raíz, en `bash` y con PyYAML. Solo escribe en un directorio temporal.

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1
T="$EMAIL_TRIAGE_HOME"; S=plugins/email-triage/skills/email-triage
h() { python3 "$S/scripts/triage_helpers.py" "$@"; }
# 1. Veredictos a mano y scoring
python3 - "$S" > "$T/s.json" <<'PY'
import json, sys, yaml
c = yaml.safe_load(open(sys.argv[1] + "/config.yaml", encoding="utf-8"))["criterios_epistemicos"]
v = {k: next(o for o, p in d.items() if p == 0 and type(p) is int)
     for k, d in c.items() if not d.get("core")}
v.update(cambia_algo_concreto="si", cambio_predicciones="si", sorpresa_bayesiana="alta",
         evidencia_filtrada="selectivamente_persuasivo", forward_backward_flow="backward",
         impacto_causal_real="alto", distancia_inferencial="baja", hug_the_query="directo",
         urgencia_real_vs_fabricada="real", argument_screens_off_authority="mixto",
         semantic_stopsigns="no", entangled_truths="medio", absence_of_expected_evidence="si")
print(json.dumps({"emails": [{"id": 1, "verdicts": v, "confianza": "alta",
    "causas_incertidumbre": ["afirmacion_no_verificable"], "etiqueta_cuerpo": "[texto limpio]"}]}))
PY
h scoring --config $S/config.yaml --brief --desglose "$T/d.json" < "$T/s.json"
# 2. Informe: REVIEW y después ARCHIVE con el mismo score (`echo`, solo con datos inventados)
for t in REVIEW ARCHIVE; do
  echo '{"session_id":"ficticia","modo":"simulacion","modo_scoring":"determinista","unidades":[{"n":1,"tier":"'$t'","score":14,"asunto":"Cambio de tarifa del alojamiento","remitente":"marta@proveedor.example.invalid","fecha":"2027-01-04","razon_pos":"cambia algo concreto","razon_neg":"falta evidencia esperada"}]}' | h informe
  cat "$T/informes/ficticia.md"
done
# 3. Registro de un nivel que el script no dio
echo '{"session_id":"ficticia","message_id":"<a1@example.invalid>","from_folder":"INBOX","to_folder":"Archive","tier":"ARCHIVE","score":14,"modo_scoring":"determinista","status":"pending"}' | h registrar --ruta "$T/session_log.jsonl"
# 4. Contrato P2 activo
sed 's/^\(  contrato_p2:\).*/\1 true/' $S/config.yaml > "$T/p2.yaml"
h scoring --config "$T/p2.yaml" < "$T/s.json"
# 5. Ajustes aprendidos de tres correcciones
for i in 1 2 3; do
  echo '{"ts":"'$(date -u +%Y-%m-%dT%H:%M:%S+00:00)'","subject":"Aviso","from":"marta@proveedor.example.invalid","tier_asignado":"ARCHIVE","tier_corregido":"REVIEW"}' | h registrar --ruta "$T/correcciones.jsonl"
done
h ajustes --correcciones "$T/correcciones.jsonl"
# 6. ARCHIVE con 14 por `tier_maximo`; score 0 con umbral 0 y con umbral 1
sed 's/"id": 1/"id": 1, "tier_maximo": "ARCHIVE"/' "$T/s.json" | h scoring --config $S/config.yaml --brief
sed 's/^\(  reading_later:\).*/\1 1/' $S/config.yaml > "$T/u1.yaml"
for c in $S/config.yaml "$T/u1.yaml"; do sed 's/"id": 1/"id": 1, "extra_points": -14/' "$T/s.json" | h scoring --config "$c" --brief; done
```

Elaborado con asistencia de IA; requiere revisión humana.
