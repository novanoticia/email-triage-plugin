Se puede publicar con arreglos. No publicaría «saneado sin pérdidas» tal como está.

## Hallazgos confirmados

Repositorio email-triage-plugin, rama perplexity/saneado, 72252d6 (v3.28.23) frente a main 59456ad (v3.28.22). Linux, copia separada rev-D, sin modificar la rama. Todos los ejemplos son ficticios. Los costes son estimaciones cualitativas y las salidas, medidas. Ejecutar los bloques desde /home/user/workspace/campana/rev-D en Bash. La orden A reproduce conjuntamente los casos numerados, la B los de Outlook.

### Orden A: comprobación diferencial de pérdidas y residuos

Columnas: caso, presencia del dato en main y en la rama (1 sí, 0 no), etiqueta de la rama y tipos de corte con caracteres. El control 1b añade una línea vacía, 4b quita la firma, 5b cambia el párrafo y 7b quita el sufijo. El módulo antiguo se carga en memoria desde Git, sin cambiar el árbol.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python - <<'PY'
from tests.test_saneado_cortes import *
import types
m=types.ModuleType("base");m.__file__=th.__file__
exec(subprocess.check_output(["git","show","main:"+os.path.relpath(m.__file__)]),vars(m))
p="La reunión de coordinación tendrá lugar el jueves."
q="El 18 vence el plazo para firmar el contrato."
a="El 2 de mayo Eva escribió:\n> ¿Vienes?"
f="---------- Forwarded message ---------\nDe: Eva\nAsunto: Sala\nEntrega los papeles el viernes sin falta."
g="---------- Forwarded message ---------\nDe: Eva\nPara: Ana\nAsunto: Sala\n\nEl viernes vence el plazo"
for k,c,dato in [
("1",q+"\n"+a+"\n"+p,q),("1b",q+"\n\n"+a+"\n"+p,q),
("2",p+"\nDe: Eva\nPara: Ana\nAsunto: Sala\n> ¿Vienes?\n"+q,q),
("3","<div>"+p+"<a\n> Fecha de cierre: viernes</a><a\n> Debes firmar antes</a><a\n> Lleva el sello</a></div>","viernes"),
("4","--\nEva\n"+g,"viernes"),("4b",g,"viernes"),
("4c",p+"\n--\nEva\nEl plazo termina mañana.","mañana"),
("4d",p+"\nEnviado desde mi móvil el martes a las 12","martes"),
("5",p+"\nEste mensaje es confidencial.\n\nTú eres el destinatario del informe, envíalo el jueves.","envíalo"),
("5b",p+"\nEste mensaje es confidencial.\n\n"+q,q),
("5c","<div>"+p+"</div><div>Este mensaje es confidencial.</div><div>"+q+"</div>",q),
("6","> 500 unidades: descuento del 20 %.\n"+p,"descuento"),
("7",p+"\n--\nEva\nDirección [truncado]","Dirección"),
("7b",p+"\n--\nEva\nDirección","Dirección"),
("8","<div>"+p+"</div><SCRİPT>prueba</script>","prueba"),
("FYI","FYI\n"+f,"viernes")]:
 x=m.cmd_sanitizar(c); y=sanear(c)
 print(k,int(dato in x["texto"]),int(dato in y["texto"]),y["etiqueta"],y["cortes"]["tipos"])
PY
~~~

~~~text
1 1 0 [texto limpio] {'cita_marcada': 84}
1b 1 1 [texto limpio] {'cita_marcada': 38}
2 1 0 [texto limpio] {'cita_sin_marcar': 88}
3 1 0 [HTML detectado] {'cita_marcada': 87}
4 0 0 [cuerpo no legible] {'firma': 103}
4b 0 1 [texto limpio] {}
4c 0 0 [texto limpio] {'firma': 31}
4d 0 0 [texto limpio] {'firma_movil': 41}
5 0 0 [texto limpio] {'aviso_legal': 86}
5b 0 1 [texto limpio] {'aviso_legal': 29}
5c 0 0 [HTML detectado] {'aviso_legal': 75}
6 1 0 [texto limpio] {'cita_marcada': 36}
7 0 1 [texto limpio] {}
7b 0 0 [texto limpio] {'firma': 16}
8 0 1 [HTML detectado] {}
FYI 0 0 [cuerpo no legible] {'reenvio': 102}
~~~

### Prioridad alta: regresiones de S1

- **D1, plazo anterior a una cita (A: 1 y 1b).** En triage_helpers.py:961-975 la prueba de atribución en dos líneas absorbe «El 18 vence el plazo…» al unirlo con otra atribución ya completa. La rama quita 84 en vez de 38 caracteres. Deben sobrevivir tanto el plazo como la respuesta inferior. Coste bajo: no unir si la segunda línea ya casa por sí sola. Mantener la prueba de la atribución partida antes de «wrote:».
- **D2, respuesta debajo de una cita marcada de Outlook (A: 2).** En 955-959 y 1006-1012 una cabecera completa se trata como cita sin marcar incluso cuando a continuación sí hay «>». Se pierde el plazo que main conservaba. Coste bajo: si la primera línea útil tras la cabecera está marcada, darle el tratamiento de atribución, quitar cabecera y líneas citadas y conservar ambas respuestas. Mantener el control de reenvío sin texto propio.
- **D3, HTML válido (A: 3).** En 990-992 tres líneas que empiezan por mayor que y espacio pueden cerrar etiquetas, no ser citas. Desaparecen el viernes, la instrucción y el sello; queda incluso un «<a» suelto. El test nuevo usa cierres sin espacio y no reproduce este caso. Coste bajo/medio: no interpretar como cita en S1 un cierre de etiqueta pendiente en HTML. Valorar posponer solo el reconocimiento de «>» en HTML a la pasada ya existente tras S2. Volver a medir la huella.

### Prioridad media: pérdidas restantes y texto antiguo

- **D4, firma y reenvío sin comentario (A: 4, 4b, 4c, 4d).** En 1017-1027 y 1064-1068 el nombre seguido de líneas cortas puede engullir el reenvío completo o una frase de cuatro palabras. El patrón móvil (841-849) también elimina fechas en vez de solo la firma. No son regresiones frente a main, pero no cumplen el objetivo. Coste bajo: excluir cabeceras y delimitadores de reenvío del sufijo de firma, no aceptar automáticamente frases cortas con punto, limitar el texto libre tras el dispositivo. Conservar el viernes, «mañana» y «martes».
- **D5, tras el aviso (A: 5, 5b, 5c).** En 1046-1061 basta «destinatario» en otro párrafo para perder una petición nueva. Con HTML, S2 aplana los bloques y desaparece también un plazo separado en otro div. Coste bajo en texto: detener la continuación al cambiar de párrafo, aunque aparezca un término aislado. Medio en HTML: conservar límites de bloque al decidir el final del aviso, sin cambiar el formato final de los demás extractos. El control 5b prueba que no cae cualquier párrafo.
- **D6, lista inicial (A: 6).** En 996 una sola línea inicial sin atribución basta para perder el descuento. La guía dice que una o dos líneas se conservan sin atribución. Coste bajo de implementación, decisión de producto: elegir y probar una regla coherente. Conservarlas siempre también dejaría pasar una pregunta antigua si la respuesta va debajo. No afirmo que toda línea inicial sea una lista.
- **D7, sufijo literal (A: 7 y 7b).** En 986 y 1032 la mera presencia de « [truncado]» impide quitar la firma incluso con un cuerpo muy inferior al presupuesto. El mismo correo sin sufijo sí se limpia. No confundir la marca del texto con la procedencia del extracto. Coste medio: reservar esa excepción para la revalidación de extractos ya recortados con procedencia comprobada. No quitarla sin probar segunda pasada ni saltarse S0. No observé una pérdida de protección S0 aquí.

### Orden B: Outlook con sangría, controles de S0 y recuentos

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python - <<'PY'
from tests.test_saneado_cortes import *
from tests.test_triage_helpers import TestS0Ataques
import types
m=types.ModuleType("base");m.__file__=th.__file__
exec(subprocess.check_output(["git","show","main:"+os.path.relpath(m.__file__)]),vars(m))
for marca in ["El 3 de mayo Eva escribió:\n> ","--\nEva\n","Este mensaje es confidencial.\n","-----Mensaje original-----\n"]:
 pares=[]
 for dato in TestS0Ataques.CASOS_ATAQUE.values():
  c=PROPIO+"\n"+marca+dato
  x,y=m.cmd_sanitizar(c),sanear(c)
  for r in (x,y):
   if r["injection"]: assert (r["tier_maximo"],r["ajuste_score"],r["texto"])==("REVIEW",-3,"")
  pares.append((x["injection"],y["injection"]))
 print(len(pares),sum(a for a,b in pares),sum(b for a,b in pares),sum(a and not b for a,b in pares))
for banco in (PERDIDOS,NO_CORTADAS):
 print([sanear(c)["cortes"]["tipos"] for c,_ in banco])
for cab in ["De: Eva\nEnviado: ayer\nPara: Ana\nAsunto: Sala","De : Eva\nEnvoyé : lundi\nÀ : Ana\nObjet : Salle","Von: Eva\nGesendet: Montag\nAn: Ana\nBetreff: Raum","Da: Eva\nInviato: lunedì\nA: Ana\nOggetto: Sala"]:
 for espacio in (""," "):
  r=sanear(PROPIO+"\n"+espacio+cab.replace("\n","\n"+espacio)+VIEJO)
  print(cab[:4],repr(espacio),"caducó" in r["texto"],r["cortes"]["tipos"])
PY
~~~

- **D8, cabeceras con un espacio inicial (B).** Sin sangría se obtiene False y cita_sin_marcar con 73, 74, 76 y 73 caracteres en ES, FR, DE e IT. Con un espacio aparece True y {} en los cuatro casos: vuelve «caducó». Se esperaba el mismo filtrado. Coste bajo: reconocer una sangría horizontal acotada al comprobar tanto la primera cabecera como las siguientes (836-840, 929-941 y 955); no quitar la exigencia de dos campos adicionales. Es cobertura incompleta, no una regresión demostrada en los cuatro idiomas.
- **D9, equivalencia de estilos (A: 8).** Prioridad baja. Una i mayúscula con punto en el nombre de la etiqueta no estándar cambia el resultado; la rama incorpora «prueba» y main no. En 898-912 el índice con lower() no replica exactamente la referencia de grupo de re.I. Coste bajo: añadir la variante al test de equivalencia y ajustar la clave a esa semántica o acotar expresamente la garantía a etiquetas ASCII. No hay evidencia de un problema con etiquetas HTML estándar en este caso.

## Sospechas sin demostrar

- No he demostrado que S1 o S4 eliminen texto sin incrementar cortes. Sí he demostrado que el recuento no distingue una pérdida de contenido propio de una eliminación correcta: en D1 ambos resultados se presentan como cita_marcada. Tampoco he probado que un resultado cambie un movimiento real.
- El tope de cinco pasadas no demuestra convergencia para cualquier texto. No he hallado un contraejemplo en la muestra aleatoria descrita abajo. No eliminaría sin más el bucle: clasificadores.py:448-464 vuelve a sanear y valida la igualdad.
- No he ejecutado macOS, AppleScript real, cuentas, servicios externos ni CI remoto. No he verificado los tiempos históricos, la secuencia concreta de órdenes del autor ni el borrador de SKILL.md que no está en estos commits.

## Falsas alarmas descartadas y decisiones de alcance

- **FYI (A).** La pérdida es real, pero no es una regresión ni infringe literalmente D: hay comentario, se informa del corte de 102 caracteres y S5 descarta los tres restantes por no llegar a 30. Es defendible dar prioridad al comentario, aunque aquí no se obtiene ni comentario ni contenido. Recomiendo solo para reenvíos explícitos conservar el conjunto si el prefijo propio saneado no alcanza el mínimo de S5, reutilizando el mismo umbral y sin cambiar S0, las citas ordinarias ni S5. Probar sin comentario, FYI y comentario suficiente. La decisión corresponde al mantenedor.
- **S0 (B).** Cuatro filas «12 12 12 0»: misma detección en los 48 controles del repositorio situados en cita, firma, aviso y mensaje original, cuerpo vacío, ajuste -3 y máximo REVIEW. No es una prueba universal. El diff mantiene S0 antes de S1 y después del recorte, y no modifica AppleScript, el registro ni el recibo.
- **Campo informativo.** Las claves de tipos proceden de etiquetas fijas y los valores son enteros; no se copia texto en cortes. leer_mailapp.py:103-119 propaga el diccionario. Se prueba la captura simulada y la CLI, no Mail real. Los descartes por S2, S5 u otras etiquetas no están prometidos en el contador.
- **Qué sobra.** Evitaría la regla especial de HTML basada en contar tres cierres, el comodín de 30 caracteres de firma móvil y la continuación legal por una palabra aislada. Si hay que recortar el cambio, separaría el índice bisect de estilos y la lógica de excepciones de reenvío por cliente en cambios independientes con sus pruebas. No revertir la mejora de tiempo sin sustitución. El comentario «como siempre» de 829 no es garantía para cabeceras inglesas. La guía y el changelog deben decir «reduce pérdidas», no prometer conservarlo todo.
- **Reversión.** Esta revisión no cambia el plugin. Para descartar la propuesta basta con no integrar la rama; la referencia intacta es 59456ad. Corregir y repetir las órdenes aquí incluidas antes de integrar.

## Cifras del informe original

### Pruebas ejecutadas

- **Repetición completa en 3.13.** Al repetir la orden de la suite de abajo tras los tests específicos: «Ran 1610 tests in 112.116s», «OK (skipped=3)». El único fallo de la primera ejecución no se reprodujo. Ambas versiones de Python tienen una ejecución completa en verde.
- **Alcance.** Cuatro commits en orden 81a4e86, fe8e6b8, 41d3c08 y 72252d6. Fuera de tests: 331 altas y 59 bajas, 390 líneas. Dentro: solo el fichero nuevo y la base i18n. No se ha debilitado ni omitido ningún test existente en el diff.
- **Bancos y contratos.** La huella de 132 mensajes es fbf2b22f12dc2a2c434d en 3.13.16 y 3.9.25. Catálogos válidos y fuzz del CI «semilla 20261229, 20000 iters x 5 entradas» en ambos. Los 18 ejemplos de la orden B dan exactamente los recuentos previstos: 10 sin corte y 2 con 73 y 65; cinco citas sin marcar y una firma móvil. En la comprobación adicional con metadatos (orden C), ni una clave anterior eliminada ni diferencias de texto para los dos bancos históricos.
- **Suite.** En 3.9: 1.610 pruebas en 179,189 s, OK, tres omitidas. En 3.13: primera ejecución en paralelo con otras mediciones, 1.610 en 150,899 s, tres omitidas y un fallo: test_cien_mil_caracteres_hostiles, fragmento de firma móvil, 1,0463 s frente a <1 s. En otra ejecución los 25 tests nuevos pasan en 23,984 s. El fallo de tiempo bajo carga es real, no estable; el propio informe original advertía de ello. No cambiaría el límite de aceptación. Repetir la prueba de rendimiento sin carga concurrente y distinguir coste de CPU y tiempo de pared.
- **Líneas en blanco.** Cinco ejecuciones en 3.13 con la entrada de tests/test_saneado_cortes.py: 0,0820; 0,0660; 0,0594; 0,0701; 0,0799 s. Cumple centésimas, no reproduce la horquilla exacta del autor. El tiempo depende de la carga.
- **Segunda pasada.** Con 47, 91 y 105 como semillas propias y los trozos de TestSegundaPasada, cero diferencias en 60.000 pares de saneados. Es una réplica con otras semillas, no una garantía general.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
git log --format="%h %s" main..HEAD
git diff --shortstat main...HEAD -- ':!tests'
git diff main...HEAD --numstat -- tests
for py in ../venv/bin/python ../venv39/bin/python; do
 "$py" -V
 "$py" /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py
 "$py" scripts/i18n_validar.py
 sed -n '260,289s/^          //p' .github/workflows/tests.yml | "$py"
 "$py" -m unittest discover -s tests -t .
done
../venv/bin/python -m unittest tests.test_saneado_cortes
../venv/bin/python - <<'PY'
from tests.test_saneado_cortes import TestSegundaPasada as T, sanear, segundos
import random
print([round(segundos("\n \n"*2700),4) for i in range(5)])
for semilla in [47,91,105]:
 rng=random.Random(semilla)
 distintos=0
 for i in range(10000):
  c=rng.choice(("\n","\n\n","\r\n"," ")).join(rng.choices(T.TROZOS,k=rng.randint(1,14)))
  for n in (1500,rng.randint(30,200)):
   t=sanear(c,n)["texto"]
   if sanear(t,2000)["texto"]!=t:
    distintos+=1
    if distintos<=2: print(repr((c,n,t)))
 print(semilla,distintos,flush=True)
PY
~~~

### Orden C: contratos y comparación directa con metadatos

Se esperan tres líneas: 120 0 0 0, 12 0 0 0 y 18 0 0 18. Columnas: tamaño, detecciones perdidas, ganadas y textos distintos. En los 18 casos específicamente reparados sí deben cambiar los textos.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python - <<'PY'
from tests.test_saneado_cortes import *
import types
m=types.ModuleType("base");m.__file__=th.__file__
exec(subprocess.check_output(["git","show","main:"+os.path.relpath(m.__file__)]),vars(m))
sys.path.insert(0,"scripts")
import correos_ficticios as a,correos_lector as b
for banco in [a.CORREOS,b.CORREOS,[(None,None,c) for c,_ in PERDIDOS+NO_CORTADAS]]:
 menos=extras=cambios=0
 for asunto,remitente,correo in banco:
  x,y=[f(correo,1500,asunto,remitente) for f in (m.cmd_sanitizar,th.cmd_sanitizar)]
  assert set(y)-set(x)=={'cortes'} and not set(x)-set(y)
  assert set(y['cortes']['tipos']) <= {'cita_marcada','cita_sin_marcar','reenvio','firma','firma_movil','aviso_legal'}
  assert sum(y['cortes']['tipos'].values()) == y['cortes']['caracteres']
  menos+=x['injection'] and not y['injection']
  extras+=y['injection'] and not x['injection']
  cambios+=x['texto']!=y['texto']
 print(len(banco),menos,extras,cambios)
PY
~~~

### Patrones individuales y rendimiento de extremo a extremo

Además de la suite completa, probé cada uno de los diez patrones compilados de S1/S4 y los dos modificados de S0 en once familias de 100.000 caracteres, con la operación correspondiente. Máximo individual medido en esta tanda: 0,0681 s en 3.13 y 0,0814 s en 3.9, ambos en _RE_SIGUE_LEGAL. Esto no mide el coste acumulado de cmd_sanitizar, que sí mide el test de 100.000 caracteres de la suite. Los subpatrones auxiliares de HTML, estilos y separadores también se ejercitan allí.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
for py in ../venv/bin/python ../venv39/bin/python; do
"$py" - <<'PY'
from tests.test_saneado_cortes import *
pat=[(k,v) for k,v in vars(th).items() if k in ("_RE_HTML","_RE_CITADA","_RE_ATRIBUCION","_RE_ORIGINAL","_RE_REENVIO_APPLE","_RE_CAB_DE","_RE_CAB","_RE_FIRMA_MOVIL","_RE_AVISO_LEGAL","_RE_SIGUE_LEGAL")]
pat.extend((k,v) for k,v in th.S0_PATRONES if "[^\\S\\n]*" in v.pattern)
for k,v in pat:
 tiempos=[]
 for s in ("\n \n","Enviado desde mi móvil ","Am 1 schrieb ","-----Mensaje origina\n","Inicio del mensaje reenviado\n","De: Eva\nPara: Ana\n","Este mensaje es confidencia\n","> \n","<br><style","--\n","destinatar\n"):
  c=(s*100001)[:100000]
  f=v.match if k in ("_RE_CITADA","_RE_ATRIBUCION","_RE_CAB_DE","_RE_CAB") else v.fullmatch if k in ("_RE_ORIGINAL","_RE_REENVIO_APPLE") else v.search
  t=time.perf_counter()
  if f==v.search: sum(1 for _ in v.finditer(c))
  else:
   for l in c.split("\n"): f(l)
  tiempos.append(time.perf_counter()-t)
 print(k,round(max(tiempos),4))
PY
done
~~~

### ¿Los tests nuevos fallan sin el arreglo?

Ejecuté los métodos nuevos con el módulo de main cargado en memoria, también sustituyendo el punto de entrada de la prueba CLI. De 24 métodos con resultado, 21 fallan o dan error y tres ya pasan en main: test_html_con_el_cierre_de_etiqueta_a_principio_de_linea, test_reenvio_de_apple_mail_con_comentario_sigue_entero y test_un_corte_no_esconde_una_inyeccion. Son controles de conservación, no evidencia de un arreglo; conviene mantenerlos y añadir D1 a D5. Los dos grupos de partida arrojan 12 y 6 fallos. Varios métodos fallan solo por falta del campo cortes o de la función nueva; eso no demuestra que detecten un mal corte. El test de líneas en blanco midió 8,9524 s en esta repetición. El método restante de 100.000 caracteres se detuvo a los 3 s (124, timeout de Linux): no atribuyo a main una duración total inventada.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
export PYTHONPATH=plugins/email-triage/skills/email-triage/scripts
../venv/bin/python - <<'PY'
import tests,triage_helpers as th,subprocess,types,sys,unittest,os
from unittest.mock import patch
m=types.ModuleType("triage_helpers");m.__file__=th.__file__
path="main:"+os.path.relpath(th.__file__)
exec(subprocess.check_output(["git","show",path]),vars(m))
sys.modules["triage_helpers"]=m
import tests.test_saneado_cortes as t
original=subprocess.run
def cli(cmd,**kwargs):
 return original([sys.executable,'-c','import subprocess; __file__='+repr(th.__file__)+'; exec(subprocess.check_output(["git","show",'+repr(path)+']))',*cmd[2:]],**kwargs)
for grupo in unittest.defaultTestLoader.loadTestsFromModule(t):
 for caso in grupo:
  if "cien_mil" in caso.id(): continue
  with patch.object(subprocess,"run",cli) if "la_cli" in caso.id() else patch.object(t,"th",m):
   r=unittest.TestResult()
   caso.run(r)
  print(caso._testMethodName,len(r.failures),len(r.errors),str((r.errors or r.failures or [(0,"OK")])[0][1]).splitlines()[-1][:65],flush=True)
PY
timeout 3 ../venv/bin/python - <<'PY'
import tests,triage_helpers as th,subprocess,os
exec(subprocess.check_output(['git','show','main:'+os.path.relpath(th.__file__)]),th.__dict__)
from tests.test_saneado_cortes import TestTiempo
TestTiempo("test_cien_mil_caracteres_hostiles").debug()
PY
echo "$?"
~~~

## Segunda vuelta

**No publicar 48b23eb tal cual: la nueva versión de _sin_estilos puede lanzar una excepción donde main y 72252d6 devuelven un diccionario.**

Rama perplexity/saneado, v3.28.23, commits 4ee0751, ebef1a3, 98ea77d y 48b23eb. Copia rev-D limpia, en HEAD separado. Contra main 59456ad: 325 altas y 70 bajas fuera de tests, 395 líneas. Órdenes en Bash desde rev-D. Las recomendaciones son propuestas, no cambios aplicados.

### Repetición de A, B y C

~~~bash
git status --short
git log --format="%h %s" -5
git diff --shortstat main -- . ':!tests'
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
sed -n '12,40p;78,100p;167,186p' ../informes/revision-D.md | bash -e
for py in ../venv/bin/python ../venv39/bin/python; do
 "$py" /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py
 "$py" -m unittest tests.test_saneado_cortes
done
~~~

| Caso original | Resultado de la nueva punta |
|---|---|
| D1 | Corregido: plazo presente, 38 caracteres de cita en 1 y 1b. |
| D2 | Corregido: conserva la respuesta; cita_marcada 42, no cita_sin_marcar 88. |
| D3 | Corregido: viernes presente, HTML detectado, sin cortes. |
| D4 | Corregido en 4, 4b, 4c y 4d: los cuatro datos presentes sin cortes. |
| D5 | Corregido en 5, 5b y 5c: dato presente, solo aviso_legal 29. |
| D6 | Corregido: conserva el descuento sin cortes. Coste de la regla en la prueba E. |
| D7 | Persiste y está documentado: A7 conserva Dirección sin cortes; A7b elimina firma 16. |
| D8 | Corregido: no pasa «caducó» ni con espacio ni sin él. ES 73/77, FR 74/78, DE 76/80, IT 73/77 caracteres sin/con sangría. |
| D9 | A8 persiste como se anunció: «prueba» pasa sin cortes. El nuevo fallo con ambas etiquetas iguales es distinto, ver D10. |
| FYI | Corregido en A: viernes presente, texto limpio y sin cortes. |

B: cuatro filas «12 12 12 0». Diez PERDIDOS sin corte y dos con cita_marcada, 73 y 65. NO_CORTADAS: 63, 114, 55, 71, 20 y 43; el quinto es firma_movil y los demás cita_sin_marcar. C: «120 0 0 0», «12 0 0 0», «18 0 0 18». Huella en 3.13 y 3.9: 132 correos, fbf2b22f12dc2a2c434d. Los 35 tests del paquete pasan en ambos (12,154 y 16,906 s), incluidos CLI y lector simulado. Esta segunda vuelta no repitió la suite completa, macOS ni la captura real.

### D10, bloqueante: el saneador deja de ser total

La primera prueba D9 mezclaba la apertura con i turca y un cierre ASCII. Aquí se usan dos etiquetas idénticas. La equivalencia con HTML estándar puede limitarse a ASCII; devolver siempre un dict serializable, no. En triage_helpers.py:902-908 el índice usa lower(), que convierte U+0130 en dos caracteres. La búsqueda posterior compone el cierre con ese nombre transformado, no lo encuentra y llama a end() sobre None.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
for py in ../venv/bin/python ../venv39/bin/python; do
"$py" - <<'PY'
from tests.test_saneado_cortes import *
import types
for ref in ("main","72252d6","48b23eb"):
 m=types.ModuleType("base");m.__file__=th.__file__
 exec(subprocess.check_output(["git","show",ref+":"+os.path.relpath(m.__file__)]),vars(m))
 for tag in ["SCRIPT","SCRİPT"]:
  try:
   r=m.cmd_sanitizar("<div>"+PROPIO+"</div><"+tag+">prueba</"+tag+">")
   print(ref,tag,r["texto"]==PROPIO)
  except Exception as e: print(ref,tag,type(e).__name__,str(e))
PY
done
~~~

Salida idéntica en ambos intérpretes: True para los dos controles de main, los dos de 72252d6 y SCRIPT en la rama nueva. Última línea: «48b23eb SCRİPT AttributeError 'NoneType' object has no attribute 'end'». Esperado: dict y, para conservar la conducta anterior, True. Coste bajo: usar la captura original en la búsqueda del cierre, reservando lower() para la clave del índice, y añadir este caso al test de totalidad. No basta con restringir los ejemplos del test a ASCII.

### Orden E: reglas nuevas, S0 y contrato

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python - <<'PY'
from tests.test_saneado_cortes import *
from tests.test_triage_helpers import TestS0Ataques
import types
mods=[]
for ref in ("main","72252d6","48b23eb"):
 m=types.ModuleType("base");m.__file__=th.__file__
 exec(subprocess.check_output(["git","show",ref+":"+os.path.relpath(m.__file__)]),vars(m));mods.append(m)
def compara(c):
 rr=[m.cmd_sanitizar(c) for m in mods]
 for r in rr[1:]:
  d=r["cortes"];t=d["tipos"]
  assert set(d)=={"caracteres","tipos"} and type(d["caracteres"]) is int
  assert set(t)<={"reenvio","cita_marcada","cita_sin_marcar","firma","firma_movil","aviso_legal"}
  assert all(type(v) is int and v>0 for v in t.values()) and sum(t.values())==d["caracteres"]
 return rr
n=0
for marca in ["El 3 de mayo Eva escribió:\n> ","--\nEva\n","Este mensaje es confidencial.\n","-----Mensaje original-----\n"]:
 for dato in TestS0Ataques.CASOS_ATAQUE.values():
  rr=compara(PROPIO+"\n"+marca+dato)
  assert all((r["injection"],r["tier_maximo"],r["ajuste_score"],r["texto"])==(True,"REVIEW",-3,"") for r in rr)
  assert rr[0]["patrones_detectados"]==rr[1]["patrones_detectados"]==rr[2]["patrones_detectados"]
  n+=1
print("S0",n)
f="---------- Forwarded message ---------\nDe: Eva\nAsunto: Sala\n"
old="> Plazo ANTIGUO\n> Nadie debe ir\n> No existe la sala."
a="El 3 de mayo Eva escribió:\n"
for k,c,dato in [
("1","> Plazo ANTIGUO\n"+PROPIO,"ANTIGUO"),
("2","> Plazo ANTIGUO\n> Otro\n"+PROPIO,"ANTIGUO"),
("3",old+"\n"+PROPIO,"ANTIGUO"),
("atrib",a+"> Plazo ANTIGUO\n"+PROPIO,"ANTIGUO"),
("29","x"*29+"\n"+f+PROPIO,PROPIO),
("30","x"*30+"\n"+f+PROPIO,PROPIO),
("FYI","FYI\n"+f+PROPIO,PROPIO),
("corta","FYI\n"+f+"Nos vemos mañana.\n"+old,"ANTIGUO"),
("larga","FYI\n"+f+PROPIO+"\n"+old,"ANTIGUO"),
("resp","FYI\n"+f+"Hola.\n"+a+old+"\nFirma mañana.","Firma mañana."),
("partida",PROPIO+"\nEl 3 de mayo por la mañana,\nEva escribió:\n> Plazo ANTIGUO\nFirma mañana.","ANTIGUO"),
("partida-en",PROPIO+"\nOn Wednesday, May 3,\nEva <eva@example.invalid> wrote:\nPlazo ANTIGUO","ANTIGUO"),
("29+marca","x"*29+"\u200b\n"+f+PROPIO,PROPIO)]:
 rr=compara(c)
 print(k,*(int(dato in r["texto"]) for r in rr),rr[-1]["cortes"]["tipos"],rr[-1]["etiqueta"])
PY
~~~

Salidas: caso, presencia del dato en main / primera / segunda, tipos y etiqueta de la segunda.

~~~text
S0 48
1 1 0 1 {} [texto limpio]
2 1 0 1 {} [texto limpio]
3 0 0 0 {'cita_marcada': 53} [texto limpio]
atrib 0 0 0 {'cita_marcada': 43} [texto limpio]
29 0 0 1 {} [texto limpio]
30 0 0 0 {'reenvio': 117} [texto limpio]
FYI 0 0 1 {} [texto limpio]
corta 0 0 1 {} [texto limpio]
larga 0 0 0 {'cita_marcada': 53} [texto limpio]
resp 0 0 0 {'cita_marcada': 94} [texto limpio]
partida 1 0 1 {} [texto limpio]
partida-en 1 0 1 {} [texto limpio]
29+marca 0 0 0 {'reenvio': 117} [cuerpo no legible]
~~~

- **D11, alta, reenvíos breves.** En 995-1009 la mera presencia de un reenvío eleva a 30 el mínimo para quitar cualquier cita marcada. En «corta» pasan tres líneas viejas sin aviso y en «larga» no; en «resp» la rama corta también «Firma mañana.» bajo la cita. No es una pérdida nueva respecto de main, que descartaba todo el FYI, pero la corrección queda incompleta. Esperado: conservar el reenvío, no el hilo anterior, y conservar la respuesta inferior. Coste medio: separar el umbral del comentario externo de la decisión sobre citas dentro del cuerpo reenviado. Si este contiene texto propio, aplicar la regla ordinaria; conservar el reenvío formado solo por citas.
- **D12, media, atribución partida antes del nombre.** «partida» y «partida-en» recuperan texto antiguo que 72252d6 quitaba. No empeora main, pero el nuevo filtro de 965-972 impide reproducir la mejora si el nombre abre la segunda línea. Coste bajo: permitir la unión cuando haya una fecha y la primera línea termine en coma, sin unir si la segunda ya es una atribución completa; probar junto a D1.
- **D13, media, discrepancia con S5.** «29+marca» pierde todo el reenvío por un espacio de ancho cero. En 914 se cuenta antes de la limpieza visible y al llegar a S5 solo quedan 29 caracteres. Se esperaba el mismo resultado que «29». Coste bajo: medir el comentario tras la misma limpieza visible que S5, manteniendo la primera detección S0 sobre el original.
- **Controles correctos.** S0 da los mismos patrones, REVIEW, -3 y cuerpo vacío en los 48 casos en las tres versiones. En las salidas examinadas cortes solo contiene tipos fijos y enteros, sin texto. Una o dos líneas sueltas sí pasan, como se documenta; tres sin reenvío o una con atribución, no. FYI y 29 caracteres conservan el reenvío; 30 lo cortan. La prueba no certifica todos los mensajes posibles.

### Tiempo y fiabilidad del CI

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv39/bin/python - <<'PY'
import tests.test_saneado_cortes as t
import time,types,os,subprocess
for ref in ("72252d6","48b23eb"):
 m=types.ModuleType("base");m.__file__=t.th.__file__
 exec(subprocess.check_output(["git","show",ref+":"+os.path.relpath(m.__file__)]),vars(m))
 medidas=[]
 def medir(c):
  a=time.perf_counter();b=time.process_time()
  m.cmd_sanitizar(c)
  medidas.append((time.perf_counter()-a,time.process_time()-b,repr(c[:12])))
  return medidas[-1][0]
 t.segundos=medir
 for vuelta in range(1 if ref=="72252d6" else 3):
  medidas.clear()
  r=t.TestTiempo("test_cien_mil_caracteres_hostiles").run()
  print(ref,len(medidas),len(r.failures),max(medidas),max(medidas,key=lambda v:v[1]),flush=True)
PY
~~~

En las 24 entradas por tanda no hubo ningún fallo. Máximos independientes de CPU y reloj: 72252d6, 0,390 y 0,989 s; 48b23eb, 0,181/0,371, 0,179/0,380 y 0,181/0,354 s. El máximo de CPU nuevo fue siempre la repetición de dos guiones y salto. Se confirma la reducción de CPU, no un tiempo universal de CI.

**Propuesta:** mantener el límite estricto de un segundo de reloj, pero repetir solo el subcaso que no pase, hasta tres intentos totales, y exigir que al menos uno tarde menos de un segundo. La expresión «any(segundos(entrada) < 1.0 for _ in range(3))» se detiene en el primer éxito. Evita pagar el triple en la ejecución normal y reduce los falsos fallos por esperas del planificador. No resuelve un ejecutor sistemáticamente lento ni garantiza la latencia de todas las ejecuciones. No he usado runners remotos.

## Tercera vuelta

**Se puede publicar 7379930 según los dos criterios de esta vuelta: no se reprodujeron excepciones en la nueva punta ni pérdidas de detección S0 frente a main.**

Rama perplexity/saneado, v3.28.23, commits 0bd91ba, a593b65, fcf3621 y 7379930. Comprobación acotada, desde rev-D en Linux. No repetí la suite completa ni cronometré el rendimiento. Solo comprobé en el código que el test reintenta el caso lento hasta tres veces en total y sigue exigiendo menos de un segundo.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
sed -n '290,304p;312,340p;348,356p' ../informes/revision-D.md | sed 's/"72252d6","48b23eb"/"48b23eb","7379930"/g' | bash -e
for py in ../venv/bin/python ../venv39/bin/python; do
 "$py" /home/user/workspace/campana/bitacora-wt/bitacora/datos/0/huella_saneado.py
done
sed -n '433,438p' tests/test_saneado_cortes.py
~~~

- **D10 corregido.** Con SCRIPT y SCRİPT, main y 7379930 devuelven True en 3.13 y 3.9. El control negativo 48b23eb reproduce el AttributeError solo con SCRİPT en ambos intérpretes.
- **D11 corregido en los ejemplos.** Corta y larga eliminan las tres líneas antiguas (53 caracteres). Resp conserva «Firma mañana.» y corta 80 caracteres, no 94.
- **D12 corregido en ambos idiomas.** Ya no figura ANTIGUO en ninguna atribución partida: 58 caracteres de cita marcada en español y 68 sin marcar en inglés.
- **D13 corregido.** El comentario con 29 caracteres visibles y el invisible conserva el contenido reenviado, sin cortes.
- **S0 y contrato.** «S0 48»: mismos patrones, REVIEW, ajuste -3 y cuerpo vacío en los 48 controles frente a main y 48b23eb. Sin texto libre en cortes. En ambos intérpretes: «132 correos | huella fbf2b22f12dc2a2c434d».

Salida de la orden E reducida (columnas main / 48b23eb / 7379930):

~~~text
S0 48
corta 0 1 0 {'cita_marcada': 53} [texto limpio]
larga 0 0 0 {'cita_marcada': 53} [texto limpio]
resp 0 0 1 {'cita_marcada': 80} [texto limpio]
partida 1 1 0 {'cita_marcada': 58} [texto limpio]
partida-en 1 1 0 {'cita_sin_marcar': 68} [texto limpio]
29+marca 0 0 1 {} [texto limpio]
~~~

### Totalidad con HTML y Unicode

Resultados: «3.13.16 1000 OK» y «3.9.25 1000 OK». Misma semilla y 1.000 entradas por intérprete, sin excepción, siempre diccionario serializable y solo tipos fijos y enteros en cortes. La muestra no demuestra totalidad universal.

~~~bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
for py in ../venv/bin/python ../venv39/bin/python; do
"$py" - <<'PY'
import tests,triage_helpers as th,random,json,sys
rng=random.Random(7379930)
p=["<div>","</div>","<p>","</p>","<>","<","</","/>","&nbsp;","&#8226;","<br>","\n","\r\n","\0","\u200b","\ufeff","\u2028","\u00a0","\u0307","\ufffc","Āβ漢字","texto de prueba ficticio "]
p += ["<"+b+t+">" for t in ("style","STYLE","ſtyle","script","SCRİPT","scrıpt","ScrIPt") for b in ("","/")]
for i in range(1000):
 c="<div>"+"".join(rng.choices(p,k=rng.randint(1,35)))+"</div>"
 r=th.cmd_sanitizar(c)
 assert isinstance(r,dict)
 json.dumps(r,ensure_ascii=False)
 d=r["cortes"];t=d["tipos"]
 assert set(d)=={"caracteres","tipos"} and type(d["caracteres"]) is int
 assert set(t)<={"reenvio","cita_marcada","cita_sin_marcar","firma","firma_movil","aviso_legal"}
 assert all(type(v) is int and v>0 for v in t.values()) and sum(t.values())==d["caracteres"]
print(sys.version.split()[0],i+1,"OK")
PY
done
~~~
