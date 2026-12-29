# Diseño: estándares ICD 203 pendientes

Estado: **propuesta, sin implementar.** Redactado el 2026-12-29 sobre `main`
en v3.28.22 (`59456ad`). Cubre las cuatro filas sin cerrar de la tabla P2 de
`ROADMAP.md`. La decisión es del mantenedor.

## Resumen

| Fila | Recomendación | Motivo en una línea |
|---|---|---|
| 1. Calidad y credibilidad de las fuentes | **Aplazar** | Cabe en el contrato P2, que aún no se ha validado con correo real |
| 2. Coherencia entre razones y nivel | **Hacer**, solo la parte mecánica | Hoy un `ARCHIVE` con score 14 pasa por el informe sin aviso |
| 3. Cambios respecto a sesiones anteriores | **Descartar** | Lo explicable ya se explica; el resto no está en los datos |
| 4. Relevancia para el destinatario | **Descartar** como trabajo nuevo | Ya está en el scoring y en la tabla de revisión |

Si se acepta, el único código nuevo son unas 23 líneas de Python y su test. No se
ha ejecutado ningún modelo: los tokens son estimaciones.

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
Salida real de `scoring --brief` (anexo, orden 1):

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
  (`rg -A5 "evidencia_filtrada:" config.yaml`, y así cada uno, en la carpeta de
  la skill).
- Con `scoring.contrato_p2: true`, la causa `afirmacion_no_verificable` sale
  en `confianza.causas` y no rebaja la confianza: declaré `alta` y
  `efectiva` siguió en `alta`, con `topes_aplicados: []` (anexo, orden 4).
- Falta distinguir **primera mano** de **reproducido**: no hay campo ni línea.
- `ROADMAP.md` (P3, punto 4) aparca los criterios de proximidad a los hechos,
  trazabilidad e independencia de fuentes hasta ver el ensayo P3.

**Hipótesis.** Ayudaría si un correo mezcla datos propios y ajenos (sin medir).

**Propuesta.** Ampliar la línea «El correo dice» de `contrato-p2.md`, dentro
del mismo ajuste opt-in. Sin criterio nuevo, sin puntos y sin campo.

- **Antes:** la fila de arriba; con P2 activo, la plantilla pide `📄 El correo
  dice: [hecho del correo, parafraseado del texto sanitizado]`.
- **Después (propuesta):** `📄 El correo dice: la tarifa sube a 35 € (de primera mano: la fija quien escribe); un estudio da un 40 % menos de caídas (reproducido, sin enlace)`
- **Dónde:** en el modelo. Saber quién es el origen de un dato exige leerlo.
- **Coste:** 0 líneas de Python; unas 4 en `references/contrato-p2.md`; ningún
  campo. Unos 30-60 tokens de salida por correo (estimación, sin medir).
- **Riesgo:** «de primera mano» puede leerse como «cierto», y el `From` se
  puede falsificar: el plugin no lee SPF ni DKIM
  (`rg -i "spf|dkim" scripts references`: sin resultados). La línea no debe
  decir nunca que el remitente está verificado. Sale del texto ya saneado, en
  paráfrasis, y no va a capas externas.
- **Test:** uno de contrato que fije las dos etiquetas en la referencia. Que el
  modelo las use bien solo se ve con una simulación revisada por una persona.
- **Recomendación: aplazar.** El contrato P2 sigue pendiente de validar con
  correos reales; ampliarlo antes mezclaría dos cambios en la misma prueba. Se
  retoma si, al validarlo, «El correo dice» se queda corta en casos concretos.

## 2. Coherencia entre razones y nivel

ICD 203 pide coherencia interna y reconocer la información a favor y en contra.
Son dos cosas: que el **nivel** cuadre con el **score** (mecánico) y que las
**razones** cuadren entre sí (juicio).

**Comprobado**
- `informe` acepta un nivel que el script no dio. El correo salió `REVIEW` con
  14; pasado como `ARCHIVE` con 14, responde `ok: true` y escribe, sin ningún
  aviso, este **antes** (orden 2):

```
## ⚪ ARCHIVE (1)
| 1 | Cambio de tarifa del alojamiento · marta@… · 2027-01-04 | 14 | ▲ cambia algo concreto · ▼ falta evidencia esperada | propuesto |
```

- `registrar` también acepta ese movimiento a `Archive` (`ok: true`, orden 3).
- `scoring` no produce esa combinación (leído en `cmd_scoring`): sus topes y
  suelos nunca bajan a `ARCHIVE`, salvo con `tier_maximo: "ARCHIVE"` en el
  payload, y `sanitizar` solo emite `REVIEW` o nada.
- Las demás discrepancias pueden ser legítimas (`cap_aplicado`,
  `suelo_aplicado`, `lectura_aplicada`), y el informe no recibe esos campos.

**Hipótesis.** Pasaría si el modelo copia mal una fila; no consta ningún caso real.

**Propuesta.** Un aviso en `informe` cuando una unidad con scoring determinista
sale `ARCHIVE` con un score igual o mayor que `tiers.reading_later` (del config
de la persona; 0 si no se puede leer). No cambia el nivel ni bloquea.

**Después (propuesta; salida de un prototipo desechable, fuera del repositorio):**

```
> ⚠️ **ARCHIVE con un score que no es de ARCHIVE en 1 correos** (#1): el script no da ese tier con ese score. Si no lo corregiste tú, revísalos. Es solo un aviso.
```

- **Dónde:** en Python. Es comparar un número con un umbral que ya existe.
- **Coste:** 23 líneas en `triage_helpers.py` (medido en el prototipo con
  `git diff --stat`), más el test y una línea en `paso-5r-informe.md`. Sin
  tokens por correo. **Para el mantenedor:** añade al contrato de `informe` el
  campo `archivo_incoherente` (lista de `n`, solo si hay); no toca umbrales.
- **Riesgo:** también salta si la persona corrige a `ARCHIVE`; por eso el texto
  lo dice. No detecta otros cruces, como `REVIEW` por `READING_LATER`. Lleva
  solo números `#N`: ni texto del correo ni datos de `no_enviar_a_externos`.
- **Test:** `ARCHIVE` con 14 avisa; con −3, no; `REVIEW` con 14, no (vistos en
  el prototipo, donde pasan los 41 tests actuales de `informe`). Por escribir:
  umbral propio respetado, config ilegible que no lanza y, con entradas al
  azar, que `scoring` nunca dé `ARCHIVE` con score de otro nivel.
- **Recomendación: hacer**, solo esto: pequeño, y cierra un hueco reproducido.

Se descarta el resto de la fila. Comparar con el desglose del scoring podría dar
avisos falsos: ninguna regla obliga a que su `id` sea el `#N` del informe.
Buscar contradicciones entre razones exige otra pasada del modelo, y una razón
en contra no contradice el nivel: ICD 203 pide precisamente mostrarla.

## 3. Cambios respecto a sesiones anteriores

ICD 203 pide decir si el juicio cambia y por qué; en productos recurrentes, solo
si cambia, y sin fórmulas hechas.

**Comprobado**
- El cambio que viene de las correcciones **ya se explica**. Con tres de
  `ARCHIVE` a `REVIEW`, `ajustes` da +3 al remitente (orden 5), y
  `ajustes-aprendidos.md` obliga a mostrarlo («Aprendido: +2…»).
- `session_log.jsonl` guarda los movimientos autorizados
  (`paso-4i-registro.md`), con retención de 30 días. Lo que se queda en
  `READING_LATER` no se mueve ni se anota: el historial sale sesgado.
- Desde v3.28.2, cada veredicto sale de leer ese correo en esa sesión, nunca de
  otra (`tests/test_regla_veredictos.py`).

**Hipótesis, sin medir.** Un remitente puede cambiar de nivel solo porque escribe
de otra cosa, y enseñar el nivel anterior podría anclar al modelo.

**Propuesta evaluada.** Un subcomando de solo lectura que, **después** del
scoring, cruce remitente y nivel con el log y añada una línea.

- **Antes:** ninguna línea; con ajustes aprendidos, la de «Aprendido».
- **Después (propuesta):** `↺ Antes: ARCHIVE (20/12). Ahora: REVIEW, porque
  cambia el precio`.
- **Dónde:** el cruce, en Python; el porqué, en el modelo.
- **Coste:** unas 60 líneas más tests, un campo nuevo y 20-40 tokens por correo
  que cambie (estimaciones). Además habría que anotar lo que no se mueve: más
  datos personales en disco.
- **Riesgo:** el log guarda asuntos de otras sesiones; el script solo podría
  devolver nivel y fecha, y nunca a una capa externa. Un remitente falsificado
  heredaría el historial.
- **Test:** sesiones con y sin cambio; salida sin asunto; log roto que no lanza.
- **Recomendación: descartar.** Lo explicable con datos ya se dice; lo demás
  exige guardar más y arriesga anclar el juicio. Se reabriría si una simulación
  mostrara cambios de nivel que la persona no entiende.

## 4. Relevancia para el destinatario

ICD 203 pide información relevante para quien la recibe y sus implicaciones. Es
la pregunta central del plugin: «¿leer esto cambiaría algo?».

**Comprobado**
- Ya se puntúa: `cambia_algo_concreto`, `cambio_predicciones` y `hug_the_query`
  son core de `valor_decisional`. En el ejemplo suman 13 y el eje se queda en
  su máximo, 10 (orden 4, `ejes_sin_clampar`).
- Ya se enseña: 4.F lleva «decisional +N» y la tabla de revisión exige desde
  v3.28.18 la columna «Qué es»: de qué trata y qué pide (`interfaz-revision.md`).
- «¿Me toca a mí?» ya tiene criterio en el ensayo P3: `responsabilidad_personal`.
- Nada obliga a que la razón diga **qué** cambia: «cambia algo concreto» cumple
  el formato y no informa.

**Hipótesis.** Con «Qué es» delante, esa vaguedad molesta poco (sin probar).

**Propuesta evaluada.** Una frase en `interfaz-revision.md`: la razón ▲ nombra
la decisión o el plazo, no el criterio.

- **Antes (hoy):** `▲ cambia algo concreto · ▼ falta evidencia esperada`.
- **Después (propuesta):** `▲ decidir antes del día 10 si renuevas a 35 € · ▼ el
  estudio no se enlaza`.
- **Dónde:** en el modelo. Nombrar la consecuencia es juicio y redacción.
- **Coste:** una línea de doctrina, sin Python ni campos; 10-20 tokens (estimación).
- **Riesgo:** arrastra más contenido del correo. Tendría que ser paráfrasis del
  texto saneado, sin enlaces ni datos bancarios. No crea envíos externos.
- **Test:** que la frase está en la doctrina; si se cumple, lo juzga una persona.
- **Recomendación: descartar** como trabajo nuevo y dar la fila por cubierta.
  Si en una simulación las razones salen vagas, basta con esa frase.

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
# 2. Informe: primero REVIEW, después ARCHIVE con el mismo score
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
```

Elaborado con asistencia de IA; requiere revisión humana.
