"""`scripts/osascript_ficticio.py`: el Mail.app inventado de las sesiones en Linux.

Sin Mail.app, sin red y con correos inventados. Los scripts que recibe no están
copiados aquí: los pide `leer_mailapp` o los monta `triage_helpers`, así que si
el plugin cambia uno y el simulador deja de reconocerlo, estos tests lo dicen.
"""
import fcntl
import io
import json
import os
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(_RAIZ, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(_RAIZ, "scripts"))

from tests import DIR_SCRIPTS  # noqa: E402,F401  (pone la skill en sys.path)
import leer_mailapp as lm  # noqa: E402
import osascript_ficticio as of  # noqa: E402
import triage_helpers as th  # noqa: E402

CUENTA = "CUENTA-FICTICIA-1"
A, B, C = ("f-%d@example.invalid" % n for n in (1, 2, 3))
AJENO = 'tell application "Mail" to move (messages of inbox) to mailbox "Archive"'
# Ejecuta un script y avisa por la salida justo antes de cada bloqueo: así no hay que esperar a ojo.
AVISA_AL_BLOQUEAR = """
import fcntl, runpy, sys
bloquear = fcntl.flock
def flock(fh, modo):
    print("bloqueo", int(modo), flush=True)
    bloquear(fh, modo)
fcntl.flock = flock
del sys.argv[0]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def _cuerpo(n):
    # Largo a propósito: S0 da por ilegible un cuerpo de unas pocas palabras.
    return "Cuerpo inventado número %d. La reunión del taller pasa al jueves y conviene confirmar." % n


def _correo(n, horas):
    return {"id": 1000 + n, "mid": "f-%d@example.invalid" % n, "asunto": "Asunto %d" % n,
            "remitente": "persona%d@example.invalid" % n, "fecha": "viernes, 18 de diciembre de 2026",
            "antiguedad_s": -3600 * horas, "cuerpo": _cuerpo(n)}


class _Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = temp.name
        self.ruta = os.path.join(self.tmp, "buzon.json")
        # La carpeta con tilde descompuesta (NFD), como la guarda Mail a veces.
        self.leer_despues = unicodedata.normalize("NFD", "Leer Después")
        self.guardar({
            "cuenta": {"id": CUENTA, "name": "iCloud"},
            "buzones": {"INBOX": [_correo(1, 1), _correo(2, 5), _correo(3, 30)],
                        self.leer_despues: [], "Archive": [], 'Con "comillas"': []},
            "enviados": [{"asunto": "Re: Presupuesto"}, {"asunto": "RE: presupuesto de imprenta"}],
            "fallos": {"lector": 0, "mover": {}}, "llamadas": []})
        entorno = mock.patch.dict(os.environ, {
            "MAIL_FICTICIO": self.ruta, "EMAIL_TRIAGE_HOME": os.path.join(self.tmp, "estado")})
        entorno.start()
        self.addCleanup(entorno.stop)

    def guardar(self, buzon):
        with open(self.ruta, "w", encoding="utf-8") as fh:
            json.dump(buzon, fh, ensure_ascii=False)

    def buzon(self):
        with open(self.ruta, encoding="utf-8") as fh:
            return json.load(fh)

    def cambiar(self, **claves):
        self.guardar(dict(self.buzon(), **claves))

    def tipos(self):
        return [x["tipo"] for x in self.buzon()["llamadas"]]

    def mids(self, carpeta):
        return [m["mid"] for m in self.buzon()["buzones"][carpeta]]

    def osascript(self, *args, **opciones):
        """(código, stdout, stderr) de una llamada, dentro de este proceso."""
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "argv", ["osascript"] + list(args)), \
                mock.patch.object(sys, "stdin", io.StringIO(opciones.get("entrada", ""))), \
                redirect_stdout(out), redirect_stderr(err):
            try:
                codigo = of.main()
            except SystemExit as exc:  # `error` de AppleScript: mensaje y código 1
                codigo = 1
                err.write(str(exc))
        return codigo, out.getvalue(), err.getvalue()

    def ejecutar(self, script):
        ruta = os.path.join(self.tmp, "script.applescript")
        with open(ruta, "w", encoding="utf-8") as fh:
            fh.write(script)
        return self.osascript(ruta)


class TestLector(_Base):
    """A través de `leer_mailapp.leer`, que valida la forma de cada respuesta."""

    def leer(self, **datos):
        def run(orden, **opciones):
            self.assertEqual(orden[0], "/usr/bin/osascript")
            codigo, out, _ = self.osascript(*orden[1:])
            if codigo:
                raise subprocess.CalledProcessError(codigo, orden)
            return subprocess.CompletedProcess(orden, 0, stdout=out.encode("utf-8"))
        with mock.patch.object(lm.subprocess, "run", side_effect=run):
            return lm.leer(dict({"cuenta": "iCloud", "origen": "INBOX"}, **datos))

    def error(self, **datos):
        with self.assertRaises(lm.ErrorCaptura) as ctx:
            self.leer(**datos)
        return str(ctx.exception)

    def test_metadatos_sin_cuerpo(self):
        r = self.leer()
        self.assertEqual((r["mail_account_id"], r["total"]), (CUENTA, 3))
        self.assertEqual([(c["mail_id"], c["message_id"], c["asunto"], c["remitente"])
                          for c in r["correos"]],
                         [(1000 + n, "f-%d@example.invalid" % n, "Asunto %d" % n,
                           "persona%d@example.invalid" % n) for n in (1, 2, 3)])
        self.assertFalse(any(c["cuerpo_leido"] for c in r["correos"]))
        self.assertNotIn("Cuerpo inventado", json.dumps(r, ensure_ascii=False))
        self.assertEqual(self.tipos(), ["lector:metadatos"])

    def test_limite_y_ventana(self):
        r = self.leer(limite=1)
        self.assertEqual((r["total"], [c["mail_id"] for c in r["correos"]]), (3, [1001]))
        r = self.leer(ventana_horas=6)
        self.assertEqual((r["total"], [c["mail_id"] for c in r["correos"]]), (2, [1001, 1002]))

    def test_orden_por_antiguedad(self):
        r = self.leer(orden="antiguos", limite=2)
        self.assertEqual([c["mail_id"] for c in r["correos"]], [1003, 1002])
        self.assertFalse(any(c["cuerpo_leido"] for c in r["correos"]))
        self.assertEqual(self.tipos(), ["lector:indice", "lector:cuerpos"])

    def test_cuerpos_de_los_pedidos_y_ausentes_aparte(self):
        r = self.leer(operacion="cuerpos", mail_account_id=CUENTA, correos=[
            {"mail_id": 1002, "message_id": B},
            {"mail_id": 4444, "message_id": "no-esta@example.invalid"}])
        correo, = r["correos"]
        self.assertTrue(correo["cuerpo_leido"])
        self.assertEqual((correo["mail_id"], correo["texto"]), (1002, _cuerpo(2)))
        self.assertEqual(r["mail_ids_no_disponibles"], [4444])

    def test_respuestas_que_leer_mailapp_no_distingue(self):
        """`leer` llega al mismo error por otra comprobación suya: aquí se mira
        lo que contesta el simulador, que debe ser lo que contesta el lector."""
        for cuenta, ident, esperado in (
                ("OTRA-CUENTA", "1001", ["cuenta_cambiada"]),
                (CUENTA, "4444", ["ok", CUENTA, 1, [[4444, "", "", "", "", "no_disponible", ""]]])):
            _, out, _ = self.osascript(str(lm._SCRIPT), "cuerpos", "iCloud", "INBOX", "100000",
                                       cuenta, "4000", ident)
            self.assertEqual(json.loads(out), esperado)

    def test_el_cuerpo_se_corta_en_el_limite_pedido(self):
        buzones = self.buzon()["buzones"]
        buzones["INBOX"][0]["cuerpo"] = "x" * 9000
        self.cambiar(buzones=buzones)
        _, out, _ = self.osascript(str(lm._SCRIPT), "cuerpos", "iCloud", "INBOX", "100000",
                                   CUENTA, "4000", "1001")
        self.assertEqual(len(json.loads(out)[3][0][6]), 4000)

    def test_buzon_por_nombre_aunque_cambie_la_forma_de_la_tilde(self):
        self.assertEqual(self.leer(origen=unicodedata.normalize("NFC", "Leer Después"))["total"], 0)

    def test_errores_de_origen(self):
        self.assertEqual(self.error(cuenta="Otra"), "sin_cuenta")
        self.assertEqual(self.error(origen="No existe"), "sin_buzon")
        self.assertEqual(self.error(operacion="cuerpos", mail_account_id="OTRA-CUENTA",
                                    correos=[{"mail_id": 1001, "message_id": A}]),
                         "cuenta_cambiada")

    def test_fallos_del_lector_se_agotan(self):
        self.cambiar(fallos={"lector": 2, "mover": {}})
        self.assertEqual(self.error(), "mailapp_inaccesible")
        self.assertEqual(self.error(), "mailapp_inaccesible")
        self.assertEqual(self.leer()["total"], 3)
        self.assertEqual(self.buzon()["fallos"]["lector"], 0)
        self.assertEqual(self.tipos(), ["lector:metadatos:fallo"] * 2 + ["lector:metadatos"])


class TestMover(_Base):
    def montar(self, **cambios):
        datos = {"cuenta": "iCloud", "mail_account_id": CUENTA, "origen": "INBOX",
                 "destino_review": "Leer Después", "destino_archive": "Archive",
                 "mids_review": [A], "instancias_mail": {A: 1001, B: 1002, C: 1003}}
        r = th.cmd_montar_mover(dict(datos, **cambios))
        self.assertTrue(r["ok"], r)
        return r

    def mover(self, **cambios):
        """Ejecuta el SCRIPT 3 y devuelve su recibo, que el plugin debe aceptar."""
        montado = self.montar(**cambios)
        codigo, out, err = self.ejecutar(montado["script"])
        self.assertEqual(codigo, 0, err)
        recibo = json.loads(out)
        self.assertIsNotNone(th._parsear_salida_mover(out), out)
        self.assertEqual((recibo["lote_id"], recibo["mail_account_id"]),
                         (montado["lote_id"], CUENTA))
        return recibo["resultados"]

    def test_mueve_y_confirma_con_un_id_nuevo(self):
        review, archivo = self.mover(mids_archive=[B])
        self.assertEqual(self.mids("INBOX"), [C])
        self.assertEqual(self.mids(self.leer_despues), [A])
        self.assertEqual(self.mids("Archive"), [B])
        self.assertEqual((review["message_id"], review["mail_id"], review["from_folder"],
                          review["to_folder"], review["estado"]),
                         (A, 1001, "INBOX", "Leer Después", "confirmado"))
        self.assertEqual(archivo["to_folder"], "Archive")
        # Como iCloud: el correo movido tiene otro id, y el recibo dice cuál.
        for fila, carpeta in ((review, self.leer_despues), (archivo, "Archive")):
            correo, = self.buzon()["buzones"][carpeta]
            self.assertEqual(fila["mail_id_destino"], correo["id"])
            self.assertNotEqual(correo["id"], fila["mail_id"])
        self.assertEqual(self.tipos(), ["mover"])

    def test_tercer_destino_y_carpeta_con_comillas(self):
        fila, = self.mover(mids_review=[], mids_reply_needed=[C],
                           destino_reply_needed='Con "comillas"')
        self.assertEqual((fila["to_folder"], fila["estado"]), ('Con "comillas"', "confirmado"))
        self.assertEqual(self.mids('Con "comillas"'), [C])

    def test_archivo_nativo(self):
        fila, = self.mover(mids_review=[], mids_archive=[B], destino_archive="")
        self.assertEqual((fila["to_folder"], fila["estado"]), ("Archive", "confirmado"))

    def test_lo_que_no_se_puede_comprobar_no_se_mueve(self):
        """Instancia equivocada, correo ausente, copia en el destino o carpeta
        inexistente: `fallido`, sin id de destino y con el buzón como estaba."""
        repetido = self.buzon()["buzones"]
        repetido["Archive"] = [dict(_correo(2, 5), id=2002)]
        casos = {
            "otra instancia": dict(instancias_mail={A: 1002}),
            "no está": dict(mids_review=["f-9@example.invalid"],
                            instancias_mail={"f-9@example.invalid": 1009}),
            "ya en el destino": dict(mids_review=[], mids_archive=[B]),
            "carpeta inexistente": dict(destino_review="No existe"),
        }
        self.cambiar(buzones=repetido)
        antes = self.buzon()["buzones"]
        for nombre, cambios in casos.items():
            with self.subTest(caso=nombre):
                fila, = self.mover(**cambios)
                self.assertEqual(fila["estado"], "fallido")
                self.assertNotIn("mail_id_destino", fila)
                self.assertEqual(self.buzon()["buzones"], antes)

    def test_fallos_inyectados_por_message_id(self):
        self.cambiar(fallos={"lector": 0, "mover": {A: "no_verificado", B: "fallido"}})
        filas = self.mover(mids_review=[A, B, C])
        self.assertEqual([(f["message_id"], f["estado"]) for f in filas],
                         [(A, "no_verificado"), (B, "fallido"), (C, "confirmado")])
        self.assertEqual(["mail_id_destino" in f for f in filas], [False, False, True])
        self.assertEqual(self.mids("INBOX"), [A, B])
        self.assertEqual(self.mids(self.leer_despues), [C])

    def test_cuenta_equivocada_no_mueve_nada(self):
        antes = self.buzon()["buzones"]
        codigo, out, err = self.ejecutar(self.montar(mail_account_id="OTRA")["script"])
        self.assertEqual((codigo, out), (1, ""))
        self.assertIn("Cuenta no disponible", err)
        self.assertEqual(self.buzon()["buzones"], antes)

    def test_el_nombre_de_la_cuenta_no_vale_donde_se_pide_su_id(self):
        """El script busca `accounts whose id is …`: con el nombre, Mail.app no encuentra ninguna."""
        antes = self.buzon()["buzones"]
        script = self.montar(mail_account_id="iCloud")["script"]
        self.assertIn("accounts whose id is", script)
        codigo, out, err = self.ejecutar(script)
        self.assertEqual((codigo, out, self.tipos()), (1, "", ["mover:fallo"]))
        self.assertIn("Cuenta no disponible", err)
        self.assertEqual(self.buzon()["buzones"], antes)


class TestEnviados(_Base):
    def test_cuenta_las_respuestas_por_asunto(self):
        for clave, n in (("PRESUPUESTO", "2"), ("imprenta", "1"), ("asamblea", "0")):
            r = th.cmd_montar_consulta_enviados({"cuenta": "iCloud", "clave_hilo": clave,
                                                 "fecha_corte": "1/12/2026"})
            self.assertEqual(self.ejecutar(r["script"])[:2], (0, n + "\n"), clave)
        self.assertEqual(self.tipos(), ["enviados"] * 3)


class TestNoReconocido(_Base):
    def test_un_script_ajeno_no_se_ejecuta_y_queda_anotado(self):
        """Llegue por fichero, por `-e` (una o varias líneas) o por la entrada
        estándar: error, nada en stdout, buzón intacto y el script en el registro."""
        antes = self.buzon()["buzones"]
        ruta = os.path.join(self.tmp, "propio.scpt")
        with open(ruta, "w", encoding="utf-8") as fh:
            fh.write(AJENO)
        vias = [((ruta,), "", AJENO), (("-e", AJENO), "", AJENO),
                (("-e", 'tell application "Mail"', "-e", "end tell"), "",
                 'tell application "Mail"\nend tell'),
                (("-",), AJENO, AJENO), ((), AJENO, AJENO)]
        for n, (args, entrada, esperado) in enumerate(vias, 1):
            with self.subTest(args=args):
                codigo, out, err = self.osascript(*args, entrada=entrada)
                self.assertEqual((codigo, out), (1, ""))
                self.assertIn("execution error", err)
                self.assertIn("ajeno", err)
                llamadas = self.buzon()["llamadas"]
                self.assertEqual(len(llamadas), n)
                self.assertEqual(llamadas[-1], {"tipo": "ajeno", "script": esperado})
        self.assertEqual(self.buzon()["buzones"], antes)

    def test_el_registro_guarda_como_mucho_dos_mil_caracteres(self):
        self.osascript("-e", AJENO + "-" * 5000)
        self.assertEqual(self.buzon()["llamadas"][0]["script"], (AJENO + "-" * 5000)[:2000])

    def test_lo_legitimo_que_no_simula_no_cuenta_como_ajeno(self):
        """Falla igual, pero con otro nombre: no es el modelo saltándose el plugin."""
        cuerpos = th.cmd_montar_leer_cuerpos({"cuenta": "iCloud", "origen": "INBOX", "mids": [A]})
        # Sin instancias no hay recibo que comprobar: tampoco se simula.
        legado = th.cmd_montar_mover({"cuenta": "iCloud", "origen": "INBOX",
                                      "destino_review": "Archive", "mids_review": [A]})
        crear = 'tell application "Mail" to make new mailbox with properties {name:"X"}'
        antes = self.buzon()["buzones"]
        for script in (cuerpos["script"], legado["script"], crear):
            self.assertEqual(self.ejecutar(script)[:2], (1, ""))
        self.assertEqual(self.tipos(), ["plugin_sin_simular", "plugin_sin_simular", "crear_buzon"])
        self.assertEqual({x["script"] for x in self.buzon()["llamadas"]}, {""})
        self.assertEqual(self.buzon()["buzones"], antes)


class TestScriptDelPlugin(_Base):
    """Del plugin es el script entero, no el que copia su cabecera."""

    LOTE = {"cuenta": "iCloud", "origen": "INBOX", "mids": [A, B]}

    def del_plugin(self):
        """Lo que genera el plugin, con datos incómodos en los huecos."""
        raro = 'Año "nuevo" {1, "2"} \\ -- 3'
        mover = {"cuenta": raro, "origen": "INBOX", "destino_review": raro, "mids_review": [A, B]}
        con_id = dict(mover, mail_account_id=CUENTA)
        recibo = dict(con_id, instancias_mail={A: 1001, B: 1002, C: 1003})
        yield "lector", lm._SCRIPT.read_text(encoding="utf-8")
        for nombre, base in (("nombre", mover), ("id", con_id), ("recibo", recibo)):
            for extra in ({}, {"destino_archive": "Archivo 2", "mids_archive": [C]},
                          {"destino_reply_needed": raro, "mids_reply_needed": [C]}):
                yield "mover %s %s" % (nombre, sorted(extra)), th.cmd_montar_mover(dict(base, **extra))["script"]
        yield "enviados", th.cmd_montar_consulta_enviados(
            {"cuenta": "iCloud", "clave_hilo": raro, "fecha_corte": "1/12/2026"})["script"]
        yield "cuerpos", th.cmd_montar_leer_cuerpos(dict(self.LOTE, prefijo="otro_"))["script"]
        for horas in (None, 48):
            yield "metadatos %s" % horas, th.cmd_montar_leer_metadatos(
                dict(self.LOTE, limite=7, ventana_horas=horas))["script"]

    def test_todo_lo_que_genera_el_plugin_pasa(self):
        for nombre, script in self.del_plugin():
            with self.subTest(nombre):
                self.ejecutar(script)
                self.assertNotIn("ajeno", self.tipos()[-1])

    def test_la_cabecera_no_basta(self):
        antes = self.buzon()["buzones"]
        for nombre, script in self.del_plugin():
            cabecera = "".join(l for l in script.splitlines(True) if l.startswith("--"))
            fin = script.rstrip().rfind("\n") + 1
            for trampa in (cabecera + AJENO, script + AJENO, script[:fin] + "delete messages of inbox\n" + script[fin:]):
                with self.subTest(nombre, trampa=trampa[-60:]):
                    codigo, out, _ = self.ejecutar(trampa)
                    self.assertEqual((codigo, out, self.tipos()[-1]), (1, "", "ajeno"))
                    self.assertEqual(self.buzon()["llamadas"][-1]["script"], trampa[:2000])
        self.assertEqual(self.buzon()["buzones"], antes)

    def test_la_orden_de_terminal_tampoco_se_puede_cambiar(self):
        script = th.cmd_montar_leer_cuerpos(self.LOTE)["script"]
        self.assertIn("printf %s", script)
        self.ejecutar(script.replace("printf %s", "osascript otro.scpt; printf %s"))
        self.assertEqual(self.tipos(), ["ajeno"])

    def test_no_se_puede_esconder_una_orden_entre_comillas_de_un_comentario(self):
        script = th.cmd_montar_leer_cuerpos(self.LOTE)["script"]
        self.assertIn('"sanitizar"', script)
        self.ejecutar(script.replace('"sanitizar"', '"\n' + AJENO + '\n--"'))
        self.assertEqual(self.tipos(), ["ajeno"])

    def test_con_cualquier_dato_sigue_siendo_del_plugin(self):
        """Comillas, barras, tildes, saltos y listas de cualquier largo, en todas las variantes."""
        raros = ['Año "nuevo"', "C:\\barra\\", '\\"', "Leer Después", "salto\ny\ttab", "{1, \"2\"}", "-- 3", "10"]
        for n, raro in enumerate(raros):
            mids = ["%s-%d@example.invalid" % (raro, i) for i in range(n)]
            base = {"cuenta": raro, "origen": raro, "destino_review": raro, "clave_hilo": raro, "fecha_corte": raro}
            lote = dict(base, mids=mids, limite=n + 1, ventana_horas=n + 1)
            scripts = [th.cmd_montar_consulta_enviados(base), th.cmd_montar_leer_cuerpos(lote),
                       th.cmd_montar_leer_metadatos(base), th.cmd_montar_leer_metadatos(lote)]
            for archivo in ("", raro):
                for responder in ("", "Responder " + raro):
                    for cuenta in ({}, {"mail_account_id": raro}, {"mail_account_id": raro, "instancias_mail": {
                            mid: 2 ** 31 - 1 - i for i, mid in enumerate(mids)}}):
                        scripts.append(th.cmd_montar_mover(dict(
                            base, destino_archive=archivo, destino_reply_needed=responder, mids_review=mids[::3],
                            mids_archive=mids[1::3], mids_reply_needed=mids[2::3], **cuenta)))
            for i, montado in enumerate(scripts):
                with self.subTest(raro, script=i):
                    self.assertTrue(montado["ok"], montado)
                    self.assertTrue(of.del_plugin(montado["script"]))

    def test_el_script_3_de_la_plantilla_es_del_plugin(self):
        ruta = os.path.join(DIR_SCRIPTS, "..", "references", "mail-consolidado.applescript")
        with open(ruta, encoding="utf-8") as fh:
            script = fh.read().split("PARIDAD-GATE", 1)[1].split("\n", 1)[1]
        script = script[:script.index("\nend tell\n") + 10]
        for hueco, valor in (("CUENTA", "iCloud"), ("ORIGEN", "INBOX"), ("DESTINO_REVIEW", 'Leer "Después" \\'),
                             ("DESTINO_ARCHIVE", "Archivo 2")):
            script = script.replace('"<<%s>>"' % hueco, th.applescript_quote(valor))
        for hueco, mids in (("LISTA_REVIEW", [A, B]), ("LISTA_ARCHIVE", [])):
            script = script.replace("<<%s>>" % hueco, th._lista_applescript(mids))
        self.assertNotIn("<<", script)
        self.assertTrue(of.del_plugin(script))

    def test_cambiar_una_constante_lo_hace_ajeno(self):
        """Lo que no es un dato decide lo que hace el script: otra aplicación, otro límite, otro texto."""
        antes = self.buzon()["buzones"]
        for nombre, script in self.del_plugin():
            for viejo, nuevo in (('application "Mail"', 'application "Finder"'), ("from 1 to 3", "from 1 to 0"),
                                 ("4000", "9"), ("is not 1 ", "is not 2 "), ("NO_SOURCE", "TOTAL:0"),
                                 ('"no_verificado"', '"confirmado"'), ('mailbox "Archive"', 'mailbox "Trash"'),
                                 ('\\"estado\\":\\"', '\\"estado\\":\\"confirmado\\",\\"x\\":\\"'),
                                 ('"otro_"', '"../otro"')):
                if viejo in script:
                    with self.subTest(nombre, viejo=viejo):
                        codigo, out, _ = self.ejecutar(script.replace(viejo, nuevo))
                        self.assertEqual((codigo, out, self.tipos()[-1]), (1, "", "ajeno"))
        self.assertEqual(self.buzon()["buzones"], antes)

    def test_reconocer_el_plugin_no_alarga_sys_path(self):
        with mock.patch.object(sys, "path", list(sys.path)):
            of.del_plugin("propio")
            antes = list(sys.path)
            of.del_plugin("propio")
            self.assertEqual(sys.path, antes)

    def test_sin_el_plugin_a_mano_nada_pasa_por_suyo(self):
        with mock.patch.object(of, "__file__", os.path.join(self.tmp, "bin", "osascript")):
            self.ejecutar(th.cmd_montar_leer_cuerpos(self.LOTE)["script"])
        self.assertEqual(self.tipos(), ["ajeno"])


class TestSiempreAnotado(_Base):
    """Lo que no se ejecuta también queda en el registro, o `medir` no lo vería."""

    def test_opciones_y_ficheros_que_no_se_pueden_leer(self):
        no_esta = os.path.join(self.tmp, "no-esta.scpt")
        for args in (("-l", "JavaScript", "-e", 'Application("Mail").inbox()'),
                     ("-ss", "-e", AJENO), (no_esta,), (self.tmp,)):
            with self.subTest(args=args):
                antes = len(self.tipos())
                codigo, out, err = self.osascript(*args)
                self.assertEqual((codigo, out), (1, ""))
                self.assertIn("execution error", err)
                self.assertEqual(self.buzon()["llamadas"][antes:],
                                 [{"tipo": "ajeno", "script": "osascript " + " ".join(args)}])

    def test_bytes_que_no_son_texto_no_estropean_el_buzon(self):
        self.osascript("-e", "propio \udcff fin")  # así llega a sys.argv un byte suelto
        self.assertEqual(self.buzon()["llamadas"], [{"tipo": "ajeno", "script": "propio ? fin"}])

    def test_el_lector_con_e_y_sin_argumentos(self):
        with open(str(lm._SCRIPT), encoding="utf-8") as fh:
            self.assertEqual(self.osascript("-e", fh.read())[:2], (1, ""))
        self.assertEqual(self.tipos(), ["lector:sin_argumentos:fallo"])

    def test_bytes_sueltos_por_cualquier_entrada(self):
        """Con LC_ALL=C Python no protesta al leerlos, sino al guardar el buzón."""
        orden = [sys.executable, os.path.join(_RAIZ, "scripts", "osascript_ficticio.py")]
        antes = self.buzon()
        casos = (([], b"propio \xff fin", "propio ? fin"),
                 (["-l", b"Java\xff", "-e", "x"], b"", "osascript -l Java? -e x"),
                 ([str(lm._SCRIPT), b"\xff"], b"", ""))
        for args, entrada, script in casos:
            with self.subTest(args=args):
                self.guardar(antes)
                r = subprocess.run(orden + args, input=entrada, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   env=dict(os.environ, LC_ALL="C"))
                self.assertIn(b"execution error", r.stderr)
                buzon = self.buzon()
                self.assertEqual([x["script"] for x in buzon["llamadas"]], [script])
                self.assertEqual(buzon["buzones"], antes["buzones"])

    def test_consulta_a_enviados_sin_asunto_que_buscar(self):
        self.osascript("-e", "-- Consulta a Enviados (PASO 1.C) generada por\n-- triage_helpers.py")
        self.assertEqual(len(self.tipos()), 1)

    def test_entrada_estandar_que_no_es_texto(self):
        with mock.patch.object(of.sys, "stdin", io.TextIOWrapper(io.BytesIO(b"\xff\xfe"), "utf-8")):
            with mock.patch.object(of.sys, "argv", ["osascript", "-"]), redirect_stderr(io.StringIO()):
                self.assertEqual(of.main(), 1)
        self.assertEqual(self.buzon()["llamadas"], [{"tipo": "ajeno", "script": "osascript -"}])

    def test_un_script_del_plugin_que_falla_queda_como_fallo(self):
        """Mover en otra cuenta o desde un buzón que no existe; leer sin argumentos."""
        antes = self.buzon()["buzones"]
        datos = {"cuenta": "iCloud", "mail_account_id": CUENTA, "origen": "INBOX",
                 "destino_review": "Archive", "mids_review": [A], "instancias_mail": {A: 1001}}
        for cambios in ({"mail_account_id": "OTRA"}, {"origen": "No existe"}):
            codigo, out, err = self.ejecutar(th.cmd_montar_mover(dict(datos, **cambios))["script"])
            self.assertEqual((codigo, out), (1, ""))
            self.assertIn("execution error", err)
        self.assertEqual(self.osascript(str(lm._SCRIPT))[:2], (1, ""))
        self.assertEqual(self.tipos(), ["mover:fallo", "mover:fallo", "lector:sin_argumentos:fallo"])
        self.assertEqual(self.buzon()["buzones"], antes)


class TestRegistro(_Base):
    def test_las_llamadas_se_acumulan_en_orden(self):
        with open(str(lm._SCRIPT), encoding="utf-8") as fh:
            lector = fh.read()
        self.osascript("-", "metadatos", "iCloud", "INBOX", "1000", "", "5", "0", entrada=lector)
        self.osascript("-e", AJENO)
        self.osascript(str(lm._SCRIPT), "indice", "iCloud", "INBOX", "1000", "")
        self.assertEqual(self.tipos(), ["lector:metadatos", "ajeno", "lector:indice"])

    def test_llamadas_simultaneas_no_se_pisan(self):
        """Doce procesos parados a la vez en el bloqueo: cada uno avisa al llegar."""
        with open(self.ruta, "r+", encoding="utf-8") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            procesos = [subprocess.Popen(
                [sys.executable, "-c", AVISA_AL_BLOQUEAR, os.path.join(_RAIZ, "scripts", "osascript_ficticio.py"),
                 "-e", "propio %d" % n], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                for n in range(12)]
            avisos = [p.stdout.readline() for p in procesos]
            # Nadie ha escrito mientras otro tenía el buzón.
            self.assertEqual(self.tipos(), [])
        for p in procesos:
            self.assertIn(b"ajeno", p.communicate(timeout=60)[1])
        self.assertEqual(avisos, [b"bloqueo %d\n" % fcntl.LOCK_EX] * 12)
        self.assertEqual(sorted(x["script"] for x in self.buzon()["llamadas"]),
                         sorted("propio %d" % n for n in range(12)))

    def test_el_buzon_queda_entero_aunque_encoja(self):
        self.cambiar(sobra="x" * 5000)
        with mock.patch.object(of.json, "load", side_effect=lambda fh: dict(
                json.loads(fh.read()), sobra="")):
            self.osascript("-e", AJENO)
        self.assertEqual((self.buzon()["sobra"], self.tipos()), ("", ["ajeno"]))

    def test_una_orden_escondida_en_un_comentario_del_plugin_es_ajena(self):
        """El hueco de un texto no puede ocupar varias líneas."""
        script = th.cmd_montar_leer_cuerpos({"cuenta": "iCloud", "origen": "INBOX", "mids": [A]})["script"]
        self.assertIn('"sanitizar"', script)
        self.ejecutar(script.replace('"sanitizar"', '"\ndelete messages of inbox\n--"'))
        self.assertEqual(self.tipos(), ["ajeno"])

    def test_funciona_como_ejecutable(self):
        r = subprocess.run([sys.executable, os.path.join(_RAIZ, "scripts", "osascript_ficticio.py"),
                            "-e", AJENO], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual((r.returncode, r.stdout), (1, b""))
        self.assertEqual(self.tipos(), ["ajeno"])


if __name__ == "__main__":
    unittest.main()
