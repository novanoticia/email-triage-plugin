Se puede publicar con arreglos: evitar que el paso de compilación dé verde sin producir un compilado y proteger la orden real del workflow.

# Revisión F · email-triage-plugin v3.28.22

Revisión de `perplexity/ci-macos-39` en `4aef04d` frente a `59456ad` (main). Todas las órdenes se ejecutan con Bash desde `/home/user/workspace/campana/rev-F`, copia separada con HEAD desacoplado. Sin cambios en la rama ni en la copia del autor. No se ha lanzado ningún workflow.

## Hallazgos confirmados

### F1 · Media · El paso acepta ficheros vacíos y una lista vacía

`scripts/compilar_applescript.py:145-149,160-191` comprueba la existencia de la salida pero no su tamaño, y trata cero entradas como cero errores. El propio doble de `tests/test_compilar_applescript.py` crea salidas vacías. Un control negativo que devuelve 0 sin generar fichero también se interpreta como rechazo del código mal formado, cuando debería distinguirse del rechazo explícito. Reproducción completa, con el falso en PATH:

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
from tests.test_compilar_applescript import TestCompilacion, ca, FALSO, mock, sys
t=TestCompilacion()
t.setUp()
try:
    def check(label):
        rc,s=t._main()
        print(label, rc, s.splitlines()[-1], 'osascript:',t.rastro.exists())
    check('normal (scpt vacío)')
    with mock.patch.object(ca,'piezas',return_value=[]): check('lista vacía')
    with mock.patch.dict('os.environ',{'FALSO_TRAGA_TODO':'1'}): check('acepta todo')
    t._ejecutable('osacompile', FALSO.replace('sys.exit(1)','sys.exit(0)').replace('open(salida, "wb").close()', 'open(salida, "wb").write(b"abc")') % sys.executable)
    check('control rc=0 sin salida, resto con salida')
    t._ejecutable('osacompile','#!/bin/sh\nexit 1\n')
    check('rechaza todo')
    t._ejecutable('osacompile','#!/bin/sh\nexit 0\n')
    check('nunca crea destino')
    with mock.patch.dict('os.environ',{'PATH':''}): check('sin compilador')
finally: t.doCleanups()
PY
```

- **Observado:** `normal (scpt vacío) 0 Compilan 14 de 14`, `lista vacía 0 Compilan 0 de 0` y `control rc=0 sin salida, resto con salida 0 Compilan 14 de 14`. Esperado: error en los tres casos. El espía indica `osascript: False` siempre.
- **Alcance:** la lista vacía se fuerza sustituyendo `piezas`; con el inventario actual no se da de forma natural, porque se añade la sonda VIP incluso sin ficheros. No afirmo que el compilador de macOS cree salidas vacías. Sí está demostrado que el verificador las admite.
- **Propuesta de coste bajo:** rechazar una lista vacía antes de compilar; exigir fichero regular de tamaño positivo, adaptar el falso de éxito para que escriba bytes y añadir pruebas de ambas guardas. Si se mantiene el control negativo, distinguir la salida no nula de una interrupción, de un timeout o de un 0 sin fichero. Usar un control sintáctico sin depender de Mail.

### F2 · Media · Se pueden omitir todas las variantes de mover sin que fallen los tests del compilador

Esta mutación en memoria conserva el inventario pero salta las cinco variantes durante la compilación. No ocurre en el código actual. Se demuestra una carencia de las pruebas, no una omisión en los 14 scripts de esta rama.

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
from tests import test_compilar_applescript as a
from unittest.mock import patch
import io,types,unittest
s=a.pathlib.Path(a.ca.__file__).read_text()
m=types.ModuleType('f'); m.__file__=a.ca.__file__
old='for nombre, texto in lista:'
assert s.count(old)==1
exec(compile(s.replace(old,old+'\n        if nombre.startswith("montar-mover"): continue'),m.__file__,'exec'),vars(m))
with patch.object(a,'ca',m):
    r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(a))
    t=a.TestCompilacion()
    t.setUp()
    try:
        rc,s=t._main()
        print('tests:',r.testsRun,r.wasSuccessful(),'rc:',rc,'piezas:',sum(l.startswith('compila:') for l in s.splitlines()),s.splitlines()[-1])
    finally: t.doCleanups()
PY
```

- **Observado:** `tests: 15 True rc: 0 piezas: 9 Compilan 14 de 14`. Esperado: que la prueba de éxito falle. `tests/test_compilar_applescript.py:68-72` comprueba la suma anunciada a partir del inventario, no las fuentes recibidas por el compilador.
- **Propuesta de coste bajo:** fijar una sola llamada a `piezas()` (los recibos llevan UUID), espiar `compilar` con `wraps` y comparar las fuentes recibidas con esa lista, descontando el control y las sondas. Calcular el resumen con el número de compilaciones reales.

### F3 · Media · Las pruebas permiten sustituir la compilación por el listado o la matriz por un único Python

Las diez pruebas de `tests/test_ci_macos.py` pasan en todos los casos siguientes. El primero deja de compilar sin fallar, el último mantiene tres nombres pero prueba siempre 3.13. Los dos intermedios muestran que solo se comprueba el permiso raíz de macOS, no el efectivo. Son mutaciones en memoria, no defectos del YAML actual.

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
from tests import test_ci_macos as c
import unittest,io
from unittest.mock import patch
for nombre,buscar,nuevo in [
    ('macos.yml','compilar_applescript.py','compilar_applescript.py --listar'),
    ('macos.yml','  macos:\n','  macos:\n    permissions: {}\n'),
    ('macos.yml','  macos:\n','  macos:\n    permissions: {contents: write}\n'),
    ('tests.yml','python-version: "${{ matrix.python-version }}"','python-version: "3.13"'),
]:
    leer=c._leer
    assert leer(nombre).count(buscar)==1
    with patch.object(c,'_leer',side_effect=lambda f:leer(f).replace(buscar,nuevo) if f==nombre else leer(f)):
        r=unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromModule(c))
        print(nombre,nuevo.strip().splitlines()[-1],r.testsRun,r.wasSuccessful())
PY
```

- **Observado:** `10 True` en cada fila; esperado `False` para listar, ampliar permisos o fijar el intérprete. `permissions: {}` no amplía permisos, pero tampoco garantiza la lectura que el test declara comprobar.
- **Propuesta de coste bajo:** comparar el comando normalizado completo en vez de buscar una subcadena; exigir que `actions/setup-python` use la variable de la matriz en Linux y 3.13 en macOS. Comprobar `job.get("permissions", wf["permissions"])` también en macOS. Mantener las comprobaciones de eventos y de `fail-fast`.

## Sospechas sin demostrar

- **Diccionario:** no hay macOS aquí. El diagnóstico del autor por nombre frente a identificador es útil. Si no encuentra Mail, comprobar la imagen y el diccionario en el registro del PR; no lanzar Mail, ejecutar los scripts ni ignorar el fallo para obtener verde.
- **Duración:** `scripts/compilar_applescript.py:40,169-181` y `.github/workflows/macos.yml`. La cota teórica supera el tope del trabajo: `(1 + 2 + 14) × 120 s = 2.040 s` frente a 20 minutos, sin incluir la suite. No he observado un cuelgue real. Para que quede el nombre si el trabajo se interrumpe, imprimirlo antes de invocar el compilador con `flush=True`; plantear un timeout menor solo si lo justifican los tiempos de macOS.

## Falsas alarmas descartadas y alcance

### Nombres, permisos y contenido distribuido

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
import subprocess,yaml,itertools
for ref,path in [('main','tests'),('HEAD','tests'),('HEAD','macos')]:
    w=yaml.safe_load(subprocess.check_output(['git','show',ref+':.github/workflows/'+path+'.yml']))
    print(ref,path,w[True])
    for job,j in w['jobs'].items():
        m=j.get('strategy',{}).get('matrix',{})
        for combo in itertools.product(*m.values()):
            print(j.get('name',job)+(' ('+', '.join(combo)+')' if m else ''), j.get('permissions',w.get('permissions')), j['runs-on'])
PY
git diff --quiet main...HEAD -- plugins/ scripts/install-plugin.sh .claude-plugin/; echo dist=$?
```

- **Resultado:** por producto de las dimensiones, sin usar el auxiliar del autor: `unittest (3.12)`, `unittest (3.13)`, `i18n` y `sincronia-con-release` conservan el nombre. Son nuevos `unittest (3.9)` y `macos`. Solo hay un eje, `python-version`. `runs-on` selecciona `ubuntu-24.04` para 3.9 y `ubuntu-latest` en los otros dos casos; no añade un valor a la matriz. `fail-fast: false` evita cancelar las otras dos patas si falla 3.9. Predicción estática, no observación del PR ni consulta de reglas de protección.
- **Permisos:** los dos workflows declaran `contents: read` en la raíz. `git diff main...perplexity/ci-macos-39` muestra que no cambia una línea de `i18n`. El nuevo usa los mismos eventos (`push` a `main` y `pull_request`), solo `actions/checkout@v4` y `actions/setup-python@v5`, no hace referencia a secretos ni necesita escribir en GitHub. Los pasos de sincronía usan Git local; i18n regenera un catálogo localmente. La instalación usa `PyYAML==6.0.3` según `requirements.txt`. No se puede certificar el cierre de avisos de CodeQL localmente.
- **Plugin:** `dist=0`; no hay cambios de contrato, saneado, escape, registro, recibos, JSONL ni en el código instalado. No se ha modificado, omitido ni eliminado ningún test existente en el diff. El único cambio en un archivo ya existente es `tests.yml`.

### Qué se compila y qué no

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
git ls-files '*.applescript' '*.scpt'
../venv39/bin/python -B scripts/compilar_applescript.py --listar
../venv/bin/python -B - <<'PY'
from scripts import compilar_applescript as c
import sys,subprocess,json
for name,datos in c.CASOS_MOVER:
    p=subprocess.run([sys.executable,str(c.SKILL/'scripts'/'triage_helpers.py'),'montar-mover'],input=json.dumps(datos),capture_output=True,text=True)
    r=json.loads(p.stdout)
    print(name, r['ok'],r.get('error',''))
for f,d in [(c.th.cmd_montar_leer_metadatos,{}),(c.th.cmd_montar_leer_cuerpos,{'mids':c.MIDS[:1]}),(c.th.cmd_montar_consulta_enviados,{'clave_hilo':'Prueba','fecha_corte':'1/1/2025'})]:
    r=f(dict(cuenta=c.CUENTA,origen=c.ORIGEN,**d))
    print(f.__name__,r['ok'],r['script'] in [t for _,t in c.piezas()])
PY
```

- **Inventario:** tres ficheros físicos, seis piezas (cuatro en `mail-consolidado.applescript`, una en `mail-consolidado-v2.applescript` y una en `leer_mailapp.applescript`), dos bloques Markdown (`paso-1-proveedores.md:114` y `salidas-por-modo.md:92`), la sonda VIP y cinco variantes del generador. El v2 retirado contiene `error "lector_retirado"`: compilar no equivale a ejecutarlo.
- **Matiz de cobertura:** en la orden anterior el CLI rechaza los tres casos por nombre con `falta instancias_mail` y admite los dos por id con recibos. Es coherente con `triage_helpers.py:7055-7059`: el script de CI llama directamente a `cmd_montar_mover` y cubre también código compatible con llamadas antiguas. No son cinco escenarios válidos de la interfaz de línea de órdenes. Para cubrir listas vacías con el contrato actual, usar `_POR_ID` y un mapa de instancias vacío en ese caso.
- **Límites:** los otros tres generadores devuelven `True False` (generan código; su salida no está en el inventario). No faltan ficheros AppleScript ni bloques actuales; el encargo refiere expresamente a `montar-mover` como generador. No describirlo como cobertura de todos los generadores.
- **Control de errores:** en F1, acepta todo con fichero: 1; rechaza todo o nunca crea destino: 1 y los 14 nombres; no existe: 2. `compilar` solo llama a `[osacompile, "-o", destino, fuente]`, sin intérprete de shell. El espía de `osascript` solo se invoca a propósito en su propia prueba. El caso con un fallo aislado se comprueba más abajo.

### Qué recortaría

De las 195 líneas (`wc -l scripts/compilar_applescript.py`), conservaría el inventario, los datos ficticios con escapes, el troceado, el timeout, los nombres de los fallos y su salida no nula. Primero simplificaría `rellenar`: hacer una sola sustitución con una función que compruebe la clave y nombre el hueco desconocido, sin recorrer antes todo el texto. Sustituiría `os.path` y la apertura manual por `pathlib`, ya importada. Las dos sondas de Mail son diagnóstico, no parte de la cobertura: si se quiere recortar más, ejecutarlas solo tras un fallo o dejarlas como receta de diagnóstico en el informe. El listado y la fuente numerada son útiles al depurar sin Mac; no añadiría un segundo analizador de AppleScript.

## Cifras contrastadas

### Mutaciones dirigidas a los tests nuevos

En este bloque solo se sustituyen cadenas en memoria. El espía se prueba anulando su escritura; en el test del dominio se simula la devolución del detector sin fabricar un correo ajeno. Las demás mutaciones se aplican al texto de los YAML o al módulo del compilador. Los índices siguen el orden de declaración del test en cada clase.

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
from tests import test_ci_macos as w,test_compilar_applescript as a
import unittest,io,types
from unittest.mock import patch
def comprobar(clase,i):
    n=[n for n in vars(clase) if n.startswith('test_')][i]
    r=unittest.TextTestRunner(stream=io.StringIO()).run(unittest.TestSuite([clase(n)]))
    print(n, 'SOBREVIVE' if r.wasSuccessful() else 'detectado', (r.errors+r.failures)[0][1].splitlines()[-1][:72] if not r.wasSuccessful() else '',flush=True)
    assert r.testsRun==1 and not r.wasSuccessful()
leer=w._leer
for cls,f,cambios in [
(w.TestMatrizDePython,'tests.yml', [('"3.9", ',''),('permissions:\n  contents: read',''),('fail-fast: false','fail-fast: true'),('ubuntu-24.04','ubuntu-22.04')]),
(w.TestTrabajoDeMacos,'macos.yml',[('  macos:\n','  macos:\n    name: otro\n'),('macos-latest','ubuntu-latest'),('pull_request:','workflow_dispatch:'),('python3 scripts/compilar_applescript.py','echo omitido'),('!cancelled()','success()'),('python3 scripts/compilar_applescript.py','python3 scripts/compilar_applescript.py || true')])]:
    for i,(old,new) in enumerate(cambios):
        assert old in leer(f)
        with patch.object(w,'_leer',side_effect=lambda k:leer(k).replace(old,new) if k==f else leer(k)):
            comprobar(cls,i)
src=a.pathlib.Path(a.ca.__file__).read_text()
with patch.object(a.subprocess,'run',return_value=None): comprobar(a.TestCompilacion,0)
for i,(old,new) in enumerate([
('lista = piezas()', 'lista = piezas(); subprocess.run(["osascript"])'),
('NO COMPILA: %s','ERROR: %s'),
('if compilar(osacompile, CONTROL) is None:', 'if False:'),
('in SONDAS_MAIL:', 'in []:'),
('return "osacompile no terminó en %s s" % ESPERA','return "otro"'),
('return 2','return 0'),
('if args.listar:', 'if False:'),
('sorted(RAIZ.rglob("*.applescript"))','[]'),
('sorted(PLUGIN.rglob("*.md"))','[]'),
('if not cabeceras:', 'if True:'),
('rellenar(trozo)', 'trozo'),
('if faltan:', 'if faltan:\n        return texto'),
('in CASOS_MOVER:', 'in CASOS_MOVER[:3]:')
],1):
    assert old in src
    m=types.ModuleType('f'); m.__file__=a.ca.__file__
    exec(compile(src.replace(old,new),m.__file__,'exec'),vars(m))
    with patch.object(a,'ca',m):
        if i<8: comprobar(a.TestCompilacion,i)
        else: comprobar(a.TestInventario,i-8)
with patch.object(a.re,'findall',return_value=['distinto']): comprobar(a.TestInventario,6)
PY
```

Resultado: 25 de 25 pruebas reaccionan a su mutación dirigida. Esto no implica que detecten todas las regresiones: véanse F2 y F3.

### Aceptación y rechazo aislado

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
from tests.test_compilar_applescript import TestCompilacion,FALSO,sys
t=TestCompilacion()
t.setUp()
try:
    f=FALSO.replace('open(salida, "wb").close()', 'open(salida, "wb").write(b"abc")')
    for marca in ('INEXISTENTE','lector_retirado'):
        t._ejecutable('osacompile',f.replace('ROMPE',marca) % sys.executable)
        rc,s=t._main()
        print(rc, s.count('\ncompila: ')+s.startswith('compila: '),t.rastro.exists(),s.splitlines()[-1])
        print(*[l for l in s.splitlines() if l.startswith('NO COMPILA:') or '(-2741)' in l],sep='\n')
finally: t.doCleanups()
PY
```

El primero imprime `0 14 False Compilan 14 de 14`. El segundo imprime `1 13 False No compilan 1 de 14`, `NO COMPILA: plugins/email-triage/skills/email-triage/references/mail-consolidado-v2.applescript` y el error simulado `Expected end of line (-2741)`. Ambos rechazan correctamente el control, ninguno ejecuta scripts.

### Matriz Linux y comparación

- **Rama:** `export EMAIL_TRIAGE_HOME="$(mktemp -d)"` antes de cada ejecución de `../venv39/bin/python -B -m unittest discover -s tests -t .`, y lo mismo con `../venv312` y `../venv`. Las tres devolvieron `Ran 1610 tests`, `OK (skipped=3)`. Tiempos observados respectivamente: 236,555 s, 172,536 s y 186,239 s; el sandbox compartido no es un banco de rendimiento.
- **YAML:** `/tmp/f/lint/bin/actionlint -shellcheck= .github/workflows/tests.yml .github/workflows/macos.yml` devuelve 0, sin avisos; ShellCheck no incluido. `git diff --check main...HEAD` limpio.
- **Pasos de CI:** repetidos por extracción de las órdenes locales del YAML. Seis de seis pasos adicionales de `unittest` en 3.9.25 y 3.13.16, incluidos los 30 criterios, la versión, el árbol de scripts, el changelog, el formato y el fuzz (semilla 20261229, 20.000 iteraciones por cinco entradas). En 3.12.15, sincronía con `v3.28.22`, validación de catálogos, regeneración de 139 frases sin diff y pruebas i18n e idioma, todo en verde. No se reinstalaron dependencias: las tres tenían PyYAML 6.0.3. Orden ejecutada:

```bash
set -eo pipefail
for v in venv39 venv venv312; do
  export EMAIL_TRIAGE_HOME="$(mktemp -d)"
  PATH="$PWD/../$v/bin:$PATH" python3 -B - <<'PY'
import sys, subprocess,yaml
print(sys.version,yaml.__version__,flush=True)
jobs=yaml.safe_load(open('.github/workflows/tests.yml'))['jobs']
for j in (['sincronia-con-release','i18n'] if sys.version_info.minor==12 else ['unittest']):
    for step in jobs[j]['steps']:
        if 'run' in step and not step['run'].startswith(('pip install','python3 -m unittest discover -s tests -t . -v')):
            print(j,step['name'],flush=True)
            p=subprocess.run(['bash','-e','-c',step['run']],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            print(p.stdout[-280:],flush=True)
            p.check_returncode()
PY
done
```

### Patrones de 100.000 caracteres

Las tres expresiones del script tardaron 0,00339 s, 0,00128 s y 0,00666 s en los casos siguientes. Las cuatro de los tests también quedaron por debajo de un segundo; son muestras, no una garantía para cualquier entrada.

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv/bin/python -B - <<'PY'
from scripts import compilar_applescript as ca
import time,re
for regex,text in [(ca._RE_HUECO,'<<'+'A'*99998),(ca._RE_CABECERA,'-- SCRIPT '+'1'*99990),(ca._RE_BLOQUE,'```applescript\n'+'a'*99985),(re.compile(r'\bosascript\b|\|\|\s*true'),'||'+' '*99998),(re.compile(r'<<[A-Z_]+>>'),'<<'+'A'*99998),(re.compile(r'@([A-Za-z0-9.-]+\.[a-z]+)'),'@'+'.'*99999),(re.compile(r'No compilan 2 de 3: el-malo, otro-malo\s*$'),'No compilan 2 de 3: el-malo, otro-malo'.ljust(99999)+'x')]:
    t=time.perf_counter()
    regex.findall(text)
    print(regex.pattern, len(text),round(time.perf_counter()-t,5))
PY
```

### Repetición de la línea de partida

En el archivo de `59456ad` ejecuté la misma suite con los tres intérpretes. Copié el enlace de metadatos de mi worktree para que la prueba de contraste de la línea base pudiera consultar el historial; no hice checkout sobre la copia del autor.

```bash
set -eo pipefail
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
V="$PWD/.."; base="$(mktemp -d)"; git archive 59456ad | tar -x -C "$base"; cp .git "$base/"
for v in venv39 venv312 venv; do (cd "$base" && "$V/$v/bin/python" -B -m unittest discover -s tests -t . -q); done
```

Resultado: `Ran 1585 tests` y `OK (skipped=3)` en las tres versiones; 227,169 s, 120,087 s y 93,834 s respectivamente. La diferencia de recuento son las 25 pruebas nuevas. Los avisos de ficheros sin cerrar aparecen también en la base. Las condiciones de carga no son comparables, por lo que las diferencias de tiempo no prueban una regresión.

### Mutación i18n

`scripts/i18n_mutar.py`, a través de su función `ejecutar`, con sus 59 mutantes reales y un ejecutor focalizado en i18n, idioma y CI: control sin mutar en verde, salida `59 []` y código 0. Detectó el checkout superficial en `test_i18n_paquete` y el cambio de nombre en `test_ci_macos`. La primera comprobación evita atribuir la detección a un error previo.

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv312/bin/python -B - <<'PY'
from scripts import i18n_mutar as mu
import sys,subprocess,glob,os
modulos=['tests.test_idioma','tests.test_ci_macos']+[s[:-3].replace('/','.') for s in sorted(glob.glob('tests/test_i18n*.py'))]
def probar(copia):
    p=subprocess.run([sys.executable,'-B','-m','unittest','-q','-f',*modulos],cwd=copia,env={**os.environ,**mu.entorno_de_mutacion()},capture_output=True,text=True)
    print(next((s for s in p.stderr.splitlines() if s.startswith(('FAIL: ','ERROR: ','OK'))),p.returncode),flush=True)
    return p.returncode
vivos=mu.ejecutar(mu.MUTANTES,correr=probar)
print(len(mu.MUTANTES),vivos)
raise SystemExit(mu.codigo_de_salida(vivos))
PY
```

Comprobación de los dos mutantes del fichero modificado con el ejecutor completo predeterminado del autor:

```bash
export EMAIL_TRIAGE_HOME="$(mktemp -d)"
../venv312/bin/python -B - <<'PY'
from scripts import i18n_mutar as mu
ci=[x for x in mu.MUTANTES if x[1]=='.github/workflows/tests.yml']
print([x[0] for x in ci],flush=True)
vivos=mu.ejecutar(ci)
print(len(ci),vivos)
raise SystemExit(mu.codigo_de_salida(vivos))
PY
```

Resultado: `2 []`, código 0, sin supervivientes. Por tanto, los dos cambios simulados en `tests.yml` se detectan también con el ejecutor predeterminado.

No doy por repetida la invocación literal para los 59 mutantes con la suite completa en cada copia: inicié `export EMAIL_TRIAGE_HOME="$(mktemp -d)"; ../venv312/bin/python -B scripts/i18n_mutar.py` y la interrumpí (130) para no seguir ocupando el sandbox compartido tras obtener las dos comprobaciones anteriores. El 59/59 independiente corresponde al ejecutor focalizado. No hay un resultado final de la invocación literal en esta revisión.

### Qué se sabe de las imágenes y qué queda para el PR

- **Ubuntu:** [GitHub anunció la migración de ubuntu-latest a Ubuntu 26.04](https://github.blog/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration/) entre octubre y noviembre de 2026. [Una reproducción en x64 del 30 de noviembre](https://nilaykabariya.blog/deploy/setup-python-version-not-found-ubuntu-26-04) documenta que `setup-python@v7` no encontró 3.9 en 26.04 y sí instaló 3.9.25 en 24.04. Justifica fijar 24.04, sin acreditar la ejecución concreta del PR con `@v5`.
- **macOS:** [GitHub documenta que macos-latest es ARM64 y que los runners estándar de repositorios públicos son gratuitos](https://docs.github.com/en/actions/reference/runners/github-hosted-runners). No he podido comprobar que la imagen no incluya ningún Python anterior a 3.11. [La documentación de Python para Actions](https://docs.github.com/en/actions/tutorials/build-and-test-code/python) separa lo preinstalado de lo descargable y [un análisis de binarios disponibles](https://lesstep.com/github-actions/errors/python-version-not-found/) incluye 3.9.13 y 3.10.11 para Apple Silicon. No inferir que 3.9 sea imposible. El PR prueba macOS con 3.13, no con 3.9; la combinación con 3.9 seguirá sin comprobar.
- **No probado:** los checks en GitHub, las versiones realmente instaladas en los runners, los avisos CodeQL, la suite en macOS y la compilación real. No he repetido la fase roja anterior a la implementación del autor; la contrasté con mutaciones sobre el resultado final.
