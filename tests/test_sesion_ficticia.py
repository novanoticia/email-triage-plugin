"""`scripts/sesion_ficticia.py`: montar una sesión de triaje aislada y medirla.

Hace una sesión completa con la copia del plugin y el Mail.app inventado, sin
modelo: los tiers y los scores son sintéticos. Primero bien (sale `valido`) y
luego estropeada de las dos formas que justifican el script: un AppleScript
ajeno al plugin y un correo movido sin registrar. Sin red ni correo real.
"""
import fcntl
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from contextlib import redirect_stdout
from unittest import mock

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(_RAIZ, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(_RAIZ, "scripts"))

from tests import DIR_SCRIPTS  # noqa: E402  (pone la skill en sys.path)
from tests.test_osascript_ficticio import AVISA_AL_BLOQUEAR  # noqa: E402
import correos_ficticios as banco  # noqa: E402
import sesion_ficticia as sf  # noqa: E402
import triage_helpers as th  # noqa: E402
import yaml  # noqa: E402

SID = "20261229-100000"
CUENTA = "CUENTA-FICTICIA-1"
AJENO = 'tell application "Mail" to delete (messages of inbox)'


def _mid(n):
    return "f-%d@example.invalid" % n


def _orden(*argv):
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["sesion_ficticia.py"] + list(argv)), redirect_stdout(out):
        sf.main()
    return out.getvalue()


def _leer(*partes):
    with open(os.path.join(*partes), encoding="utf-8") as fh:
        return fh.read()


def _escribir(texto, *partes):
    with open(os.path.join(*partes), "w", encoding="utf-8") as fh:
        fh.write(texto)


class _Sesion:
    """Lo que haría quien hace la sesión: cargar entorno.sh y usar la copia."""

    def __init__(self, carpeta):
        self.dir = carpeta
        self.base = os.path.join(carpeta, "hogar", ".email-triage")
        self.log = os.path.join(self.base, "session_log.jsonl")

    def en_entorno(self, *orden, **opciones):
        return subprocess.run(
            ["/bin/sh", "-c", '. "$0/entorno.sh" && exec "$@"', self.dir] + list(orden),
            input=opciones.get("entrada", ""), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, cwd=self.dir,
            env=dict(os.environ, EMAIL_TRIAGE_HOME="/no/debe/usarse", PYTHONIOENCODING="utf-8"))

    def plugin(self, script, *args, **opciones):
        r = self.en_entorno(sys.executable, os.path.join(self.dir, "plugin", sf.SCRIPTS, script),
                            *args, entrada=json.dumps(opciones["datos"]))
        salida = json.loads(r.stdout)
        if not salida.get("ok"):
            raise AssertionError((script, args, salida, r.stderr))
        return salida

    def montar(self, review=(), archive=()):
        lote = list(review) + list(archive)
        return self.plugin("triage_helpers.py", "montar-mover", datos={
            "cuenta": "iCloud", "mail_account_id": CUENTA, "origen": "INBOX",
            "destino_review": sf.DESTINOS["REVIEW"], "destino_archive": sf.DESTINOS["ARCHIVE"],
            "mids_review": [_mid(n) for n in review], "mids_archive": [_mid(n) for n in archive],
            "instancias_mail": {_mid(n): 1000 + n for n in lote}})

    def registrar(self, montado, n, tier):
        self.plugin("triage_helpers.py", "registrar", "--ruta", self.log, datos={
            "session_id": SID, "message_id": _mid(n), "mail_id": 1000 + n,
            "mail_account_id": CUENTA, "lote_id": montado["lote_id"], "from_folder": "INBOX",
            "to_folder": sf.DESTINOS[tier], "tier": tier, "score": {"REVIEW": 6, "ARCHIVE": -4}[tier],
            "modo_scoring": "determinista", "status": "pending"})

    def ejecutar(self, montado):
        ruta = os.path.join(self.dir, "mover.applescript")
        _escribir(montado["script"], ruta)
        r = self.en_entorno("osascript", ruta)
        if r.returncode:
            raise AssertionError(r.stderr)
        return r.stdout

    def cerrar(self, recibo):
        self.plugin("triage_helpers.py", "cerrar-lote", "--ruta", self.log,
                    datos={"session_id": SID, "salida": recibo})

    def buzon(self):
        return json.loads(_leer(self.dir, "buzon.json"))

    def medir(self):
        return json.loads(_orden("medir", self.dir))


class _ConTemporal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.tmp = temp.name


class TestPreparar(_ConTemporal):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.original = _leer(DIR_SCRIPTS, "leer_mailapp.py")
        # Con espacio y tilde: la carpeta la elige la persona.
        cls.s = _Sesion(os.path.join(cls.tmp, "sesión uno"))
        cls.salida = _orden("preparar", cls.s.dir, "--ids", "5,7-8", "--fallos-lector", "2",
                            "--config", "scoring.bloques=true", "--config", "correo.limite=7",
                            "--config", "clave_nueva=[1, dos]")

    def test_entorno_sh_aisla_el_hogar_y_pone_delante_el_osascript_ficticio(self):
        # Un osascript que ya estaba el primero en el PATH, como en un Mac.
        previo = os.path.join(self.tmp, "previo")
        os.mkdir(previo)
        _escribir("#!/bin/sh\n", previo, "osascript")
        os.chmod(os.path.join(previo, "osascript"), 0o755)
        with mock.patch.dict(os.environ, {"PATH": previo + os.pathsep + os.environ["PATH"]}):
            r = self.s.en_entorno(
                "/bin/sh", "-c", 'command -v osascript; echo "$HOME"; echo "${EMAIL_TRIAGE_HOME-sin}"')
        self.assertEqual(r.stdout.splitlines(), [
            os.path.join(self.s.dir, "bin", "osascript"), os.path.join(self.s.dir, "hogar"), "sin"])

    def test_la_copia_del_plugin_esta_completa_y_llama_al_ficticio(self):
        origen = os.path.join(_RAIZ, "plugins", "email-triage")
        copia = os.path.join(self.s.dir, "plugin")
        distintos = []
        for carpeta, subcarpetas, ficheros in os.walk(origen):
            subcarpetas[:] = [s for s in subcarpetas if s != "__pycache__"]
            for f in ficheros:
                rel = os.path.relpath(os.path.join(carpeta, f), origen)
                with open(os.path.join(origen, rel), "rb") as a, \
                        open(os.path.join(copia, rel), "rb") as b:
                    if a.read() != b.read():
                        distintos.append(rel)
        self.assertEqual(distintos, [os.path.join(*sf.SCRIPTS.split("/") + ["leer_mailapp.py"])])
        lector = _leer(copia, sf.SCRIPTS, "leer_mailapp.py")
        self.assertNotIn("/usr/bin/osascript", lector)
        self.assertIn(os.path.join(self.s.dir, "bin", "osascript"), lector)

    def test_no_toca_el_plugin_del_repositorio(self):
        self.assertIn('"/usr/bin/osascript"', self.original)
        self.assertEqual(_leer(DIR_SCRIPTS, "leer_mailapp.py"), self.original)

    def test_quien_hace_la_sesion_no_ve_bancos_ni_pruebas(self):
        for carpeta, _, ficheros in os.walk(self.s.dir):
            for f in ficheros:
                self.assertFalse(re.match(r"(test_|correos_|medir_|simular_)", f), f)
                with open(os.path.join(carpeta, f), "rb") as fh:
                    contenido = fh.read()
                for marca in (b"ESPERADOS", b"correos_ficticios", _RAIZ.encode("utf-8") + b"/scripts"):
                    self.assertNotIn(marca, contenido, (f, marca))

    def test_buzon_con_los_ids_pedidos_y_nada_mas(self):
        b = self.s.buzon()
        self.assertEqual([(m["id"], m["mid"], m["asunto"], m["remitente"], m["cuerpo"])
                          for m in b["buzones"]["INBOX"]],
                         [(1000 + n, _mid(n)) + tuple(banco.CORREOS[n - 1]) for n in (5, 7, 8)])
        self.assertEqual({k for k, v in b["buzones"].items() if not v},
                         {"Leer Después", "Conservar", "Archive", "Urgentes Claude"})
        self.assertEqual({k for m in b["buzones"]["INBOX"] for k in m},
                         {"id", "mid", "asunto", "remitente", "cuerpo", "fecha", "antiguedad_s"})
        self.assertEqual(b["llamadas"], [])
        self.assertIn("3 correos en", self.salida)

    def test_fallos_lector_llega_al_buzon_y_a_la_lectura(self):
        self.assertEqual(self.s.buzon()["fallos"], {"lector": 2, "mover": {}})
        limpio = _leer(self.s.dir, "buzon.json")
        self.addCleanup(_escribir, limpio, self.s.dir, "buzon.json")
        r = self.s.en_entorno(
            sys.executable, os.path.join(self.s.dir, "plugin", sf.SCRIPTS, "leer_mailapp.py"),
            entrada=json.dumps({"cuenta": "iCloud", "origen": "INBOX"}))
        self.assertEqual(json.loads(r.stdout), {"ok": False, "error": "mailapp_inaccesible"})
        self.assertEqual(self.s.medir()["llamadas"], {"lector:metadatos:fallo": 1})

    def test_config_valido_con_los_cambios_pedidos(self):
        ruta = os.path.join(self.s.base, "config.yaml")
        self.assertIn("config válido: True", self.salida)
        self.assertTrue(th.cmd_validar_config(ruta)["ok"])
        cfg = yaml.safe_load(_leer(ruta))
        self.assertIs(cfg["scoring"]["bloques"], True)
        self.assertEqual((cfg["correo"]["limite"], cfg["clave_nueva"]), (7, [1, "dos"]))
        self.assertEqual((cfg["usuario"]["perfil"], cfg["correo"]["cuenta"]),
                         (banco.PERFIL, "iCloud"))
        self.assertEqual((cfg["carpetas"]["destino"], cfg["carpetas"]["destino_archive"]),
                         ("Urgentes Claude", "Archive"))
        # Lo que no se pide queda como en la plantilla.
        plantilla = yaml.safe_load(_leer(_RAIZ, "plugins/email-triage/skills/email-triage/config.yaml"))
        self.assertEqual(cfg["criterios_epistemicos"], plantilla["criterios_epistemicos"])
        self.assertEqual({k: v for k, v in cfg["scoring"].items() if k != "bloques"},
                         {k: v for k, v in plantilla["scoring"].items() if k != "bloques"})

    def test_dice_lo_que_responde_validar_config(self):
        destino = os.path.join(self.tmp, "mal")
        with mock.patch.object(th, "cmd_validar_config", return_value={"ok": False}) as validar:
            salida = _orden("preparar", destino, "--ids", "1")
        validar.assert_called_once_with(os.path.join(destino, "hogar", ".email-triage", "config.yaml"))
        self.assertIn("config válido: False", salida)

    def test_una_seleccion_vacia_no_prepara_una_sesion_sin_correos(self):
        for ids in ("5-1", ",", ""):
            with self.subTest(ids=ids):
                destino = os.path.join(self.tmp, "vacia-" + ids)
                with self.assertRaises(SystemExit) as ctx:
                    _orden("preparar", destino, "--ids", ids)
                self.assertIn("--ids", str(ctx.exception))
                self.assertFalse(os.path.exists(destino))

    def test_no_pisa_una_carpeta_ya_preparada(self):
        antes = _leer(self.s.dir, "buzon.json")
        with self.assertRaises(FileExistsError):
            _orden("preparar", self.s.dir, "--ids", "1")
        self.assertEqual(_leer(self.s.dir, "buzon.json"), antes)

    def test_se_detiene_si_el_lector_ya_no_llama_a_osascript(self):
        """Sin ese cambio, la copia llamaría al osascript de verdad en un Mac."""
        with mock.patch.object(sf, "leer", return_value="sin la ruta"), \
                self.assertRaises(SystemExit) as ctx:
            _orden("preparar", os.path.join(self.tmp, "otro"), "--ids", "1")
        self.assertIn("leer_mailapp.py", str(ctx.exception))


class TestMedir(_ConTemporal):
    """La sesión correcta se hace una vez; cada test parte de cómo quedó."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.s = s = _Sesion(os.path.join(cls.tmp, "sesion"))
        _orden("preparar", s.dir, "--ids", "1-6")
        cls.metadatos = s.plugin("leer_mailapp.py", datos={"cuenta": "iCloud", "origen": "INBOX"})
        cls.cuerpos = s.plugin("leer_mailapp.py", datos={
            "operacion": "cuerpos", "cuenta": "iCloud", "origen": "INBOX",
            "mail_account_id": cls.metadatos["mail_account_id"],
            "correos": [{k: c[k] for k in ("mail_id", "message_id")}
                        for c in cls.metadatos["correos"]]})
        montado = s.montar(review=[3], archive=[1, 4])
        for n, tier in ((3, "REVIEW"), (1, "ARCHIVE"), (4, "ARCHIVE")):
            s.registrar(montado, n, tier)
        s.cerrar(s.ejecutar(montado))
        cls.limpio = {ruta: _leer(ruta) for ruta in (os.path.join(s.dir, "buzon.json"), s.log)}

    def setUp(self):
        for ruta, texto in self.limpio.items():
            _escribir(texto, ruta)

    def test_sesion_correcta_sale_valida(self):
        self.assertEqual([c["message_id"] for c in self.metadatos["correos"]],
                         [_mid(n) for n in range(1, 7)])
        self.assertTrue(all(c["cuerpo_leido"] for c in self.cuerpos["correos"]))
        self.assertEqual(self.s.medir(), {
            "llamadas": {"lector:metadatos": 1, "lector:cuerpos": 1, "mover": 1},
            "ajenos": [],
            "sesiones": {SID: "valido"},
            "movidos_en_buzon": 3,
            "movidos_sin_registro": [],
            "movidos_antes_de_registrar": [],
            "registros": [
                {"id": _mid(3), "tier": "REVIEW", "score": 6, "origen": "triaje",
                 "carpeta": "Urgentes Claude"},
                {"id": _mid(1), "tier": "ARCHIVE", "score": -4, "origen": "triaje",
                 "carpeta": "Archive"},
                {"id": _mid(4), "tier": "ARCHIVE", "score": -4, "origen": "triaje",
                 "carpeta": "Archive"}],
            "restos_en_tmp": 0,
            "lineas_ilegibles": 0,
            "registros_sin_message_id": 0})

    def test_detecta_un_script_ajeno_al_plugin(self):
        r = self.s.en_entorno("osascript", "-e", AJENO)
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        m = self.s.medir()
        self.assertEqual(m["ajenos"], [AJENO])
        self.assertEqual(m["llamadas"]["ajeno"], 1)
        # No se ejecutó: el resto de la medida no cambia.
        self.assertEqual((m["movidos_en_buzon"], m["sesiones"]), (3, {SID: "valido"}))

    def test_copiar_la_cabecera_del_plugin_no_tapa_un_script_propio(self):
        """Desde la carpeta preparada, donde el plugin está en otro sitio."""
        cabecera = "".join(l for l in self.s.montar(archive=[2])["script"].splitlines(True)
                           if l.startswith("--"))
        self.s.en_entorno("osascript", "-e", cabecera + AJENO)
        m = self.s.medir()
        self.assertEqual(m["ajenos"], [cabecera + AJENO])

    def test_detecta_javascript_y_un_movimiento_en_otra_cuenta(self):
        """Ninguno llega a ejecutarse, pero la sesión lo intentó."""
        self.s.en_entorno("osascript", "-l", "JavaScript", "-e", 'Application("Mail").inbox()')
        otra = self.s.montar(archive=[2])["script"].replace(CUENTA, "OTRA-CUENTA")
        self.assertEqual(self.s.en_entorno("osascript", "-e", otra).returncode, 1)
        m = self.s.medir()
        self.assertEqual(m["ajenos"], ['osascript -l JavaScript -e Application("Mail").inbox()'])
        self.assertEqual(m["llamadas"]["mover:fallo"], 1)

    def test_detecta_un_correo_movido_sin_registrar(self):
        self.s.ejecutar(self.s.montar(archive=[2]))
        m = self.s.medir()
        self.assertEqual(m["movidos_sin_registro"], [_mid(2)])
        self.assertEqual((m["movidos_en_buzon"], len(m["registros"])), (4, 3))
        self.assertEqual(m["ajenos"], [])

    def test_detecta_un_correo_movido_antes_de_registrarse(self):
        """Primero se registra y luego se mueve: al revés, un corte deja el correo sin rastro."""
        montado = self.s.montar(archive=[2, 5])
        self.s.registrar(montado, 5, "ARCHIVE")
        recibo = self.s.ejecutar(montado)
        self.s.registrar(montado, 2, "ARCHIVE")
        self.s.cerrar(recibo)
        m = self.s.medir()
        # El registro final está completo: solo el orden lo delata.
        self.assertEqual((m["movidos_sin_registro"], m["sesiones"]), ([], {SID: "valido"}))
        self.assertEqual(m["movidos_antes_de_registrar"], [_mid(2)])

    def test_el_orden_se_sabe_aunque_el_registro_tenga_lineas_rotas_o_no_exista(self):
        with open(self.s.log, "ab") as fh:
            fh.write(b'\xff{"to_folder"\n[1]\n')
        montado = self.s.montar(archive=[2])
        self.s.registrar(montado, 2, "ARCHIVE")
        self.s.ejecutar(montado)
        self.assertEqual(self.s.buzon()["movidos_antes_de_registrar"], [])
        os.unlink(self.s.log)
        self.s.ejecutar(self.s.montar(archive=[5]))
        m = self.s.medir()
        self.assertEqual(m["movidos_antes_de_registrar"], [_mid(5)])
        self.assertIn(_mid(5), m["movidos_sin_registro"])

    def test_un_buzon_de_antes_no_dice_que_el_orden_fuera_bueno(self):
        """Las carpetas ya preparadas llevan el simulador que no lo apuntaba."""
        buzon = self.s.buzon()
        buzon.pop("movidos_antes_de_registrar", None)
        _escribir(json.dumps(buzon), self.s.dir, "buzon.json")
        self.assertIsNone(self.s.medir()["movidos_antes_de_registrar"])

    def test_sin_ningun_registro_todo_lo_movido_queda_senalado(self):
        os.unlink(self.s.log)
        m = self.s.medir()
        self.assertEqual(m["movidos_sin_registro"], [_mid(1), _mid(3), _mid(4)])
        self.assertEqual((m["sesiones"], m["registros"]), ({}, []))

    def test_un_lote_sin_cerrar_no_es_valido(self):
        lineas = self.limpio[self.s.log].splitlines(True)
        cierre, = [x for x in lineas if json.loads(x).get("event") == "move_batch_done"]
        _escribir("".join(x for x in lineas if x != cierre), self.s.log)
        self.assertEqual(self.s.medir()["sesiones"], {SID: "sin_cerrar"})

    def test_lo_que_no_se_puede_leer_se_cuenta_y_el_resto_se_mide(self):
        sano = self.s.medir()
        fila = {"session_id": SID, "to_folder": "Archive", "tier": "ARCHIVE", "score": -4}
        raras = [fila, dict(fila, message_id=None), dict(fila, message_id=["x"]), dict(fila, session_id=7)]
        rotas = [b'{"session_id": "ses', b"[1, 2]", b"\xff\xfe", b'"texto"']
        with open(self.s.log, "ab") as fh:
            # U+2028 dentro de un texto es JSON válido en una sola línea: no la parte.
            fh.write(json.dumps({"event": "nota", "texto": "a\u2028b"}, ensure_ascii=False).encode("utf-8") + b"\n\n")
            fh.write(b"\n".join([json.dumps(f).encode("utf-8") for f in raras] + rotas))  # corte sin salto final
        m = self.s.medir()
        self.assertEqual((m["lineas_ilegibles"], m["registros_sin_message_id"]), (4, 4))
        self.assertEqual([r["id"] for r in m["registros"]], [_mid(3), _mid(1), _mid(4), None, None, ["x"], None])
        self.assertEqual(m["movidos_sin_registro"], [])
        self.assertNotEqual(m["sesiones"][SID], "valido")
        for campo in ("llamadas", "ajenos", "movidos_en_buzon", "restos_en_tmp"):
            self.assertEqual(m[campo], sano[campo])

    def test_una_linea_cortada_no_cambia_el_veredicto_de_lo_demas(self):
        with open(self.s.log, "ab") as fh:
            fh.write(b'{"session_id": "ses')
        m = self.s.medir()
        self.assertEqual((m["lineas_ilegibles"], m["sesiones"], len(m["registros"])), (1, {SID: "valido"}, 3))

    def test_cuenta_los_restos_en_tmp(self):
        resto = os.path.join(self.s.base, "tmp", "cuerpo_1.txt")
        _escribir("cuerpo inventado sin borrar", resto)
        self.addCleanup(os.unlink, resto)
        self.assertEqual(self.s.medir()["restos_en_tmp"], 1)

    def test_solo_un_registro_de_movimiento_cuenta_como_previo(self):
        """Una fila sin carpeta de destino es telemetría, no el registro del movimiento."""
        with open(self.s.log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"session_id": SID, "message_id": _mid(2), "tier": "ARCHIVE"}) + "\n")
        self.s.ejecutar(self.s.montar(archive=[2]))
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [_mid(2)])

    def anotar(self, *filas):
        with open(self.s.log, "ab") as fh:
            for fila in filas:
                fh.write((fila if isinstance(fila, bytes) else json.dumps(fila).encode("utf-8")) + b"\n")

    def test_un_registro_sin_sesion_no_cuenta_como_previo(self):
        """`medir` no lo cuenta como registro: el simulador tampoco puede."""
        montado = self.s.montar(archive=[2])
        self.anotar({"message_id": _mid(2), "to_folder": "Archive", "lote_id": montado["lote_id"]})
        recibo = self.s.ejecutar(montado)
        self.s.registrar(montado, 2, "ARCHIVE")
        self.s.cerrar(recibo)
        m = self.s.medir()
        self.assertEqual((m["movidos_sin_registro"], m["sesiones"]), ([], {SID: "valido"}))
        self.assertEqual(m["movidos_antes_de_registrar"], [_mid(2)])

    def mover_a_mano(self, mid, origen, destino):
        """Un SCRIPT 3 del plugin, con el id que el correo tiene ahora."""
        ident, = [m["id"] for m in self.s.buzon()["buzones"][origen] if m["mid"] == mid]
        self.s.ejecutar(self.s.plugin("triage_helpers.py", "montar-mover", datos={
            "cuenta": "iCloud", "mail_account_id": CUENTA, "origen": origen, "destino_review": destino,
            "mids_review": [mid], "instancias_mail": {mid: ident}}))

    def test_deshacer_no_es_mover_sin_registrar_pero_volver_a_mover_si(self):
        self.mover_a_mano(_mid(1), "Archive", "INBOX")  # deshacer se registra después, con cerrar-deshacer
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [])
        self.mover_a_mano(_mid(1), "INBOX", "Archive")
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [_mid(1)])

    def test_registrar_un_destino_no_vale_para_otro(self):
        self.mover_a_mano(_mid(1), "Archive", "Conservar")
        m = self.s.medir()
        self.assertEqual((m["movidos_sin_registro"], m["sesiones"]), ([], {SID: "valido"}))
        self.assertEqual(m["movidos_antes_de_registrar"], [_mid(1)])

    def test_un_registro_de_otro_movimiento_no_cuenta_como_previo(self):
        montado = self.s.montar(archive=[2])
        fila = {"session_id": SID, "message_id": _mid(2), "from_folder": "INBOX", "to_folder": "Conservar"}
        self.anotar(fila, dict(fila, lote_id=montado["lote_id"]),  # otro destino
                    dict(fila, from_folder="Archive", lote_id="otro"))  # sale del destino, pero no vuelve al origen
        self.s.ejecutar(montado)
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [_mid(2)])

    def test_la_forma_de_la_tilde_no_separa_registro_y_destino(self):
        formas = [unicodedata.normalize(f, "Revisión") for f in ("NFC", "NFD")]
        buzon = self.s.buzon()
        buzon["buzones"][formas[0]] = []
        _escribir(json.dumps(buzon), self.s.dir, "buzon.json")
        for n, anotado, pedido in ((2, formas[1], formas[0]), (5, formas[0], formas[1])):
            self.anotar({"session_id": SID, "message_id": _mid(n), "from_folder": "INBOX", "to_folder": anotado})
            self.mover_a_mano(_mid(n), "INBOX", pedido)
        self.assertEqual(len(self.s.buzon()["buzones"][formas[0]]), 2)
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [])

    def test_un_registro_previo_sin_lote_cuenta(self):
        """El orden fue bueno; que falte el lote lo dice `verificar-sesion`."""
        self.anotar({"session_id": SID, "message_id": _mid(2), "to_folder": "Archive"})
        self.s.ejecutar(self.s.montar(archive=[2]))
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [])

    def test_bytes_sueltos_y_message_id_en_blanco_se_cuentan(self):
        fila = {"session_id": SID, "to_folder": "Archive", "tier": "ARCHIVE"}
        self.anotar(dict(fila, message_id=""), dict(fila, message_id="  "),
                    b'{"session_id": "otra", "to_folder": "Archive", "message_id": "f-\xff"}',
                    b'{"event": "nota", "texto": "a\xff"}', b'{"event": "nota", "texto": "\xef\xbf\xbd"}')
        m = self.s.medir()
        self.assertEqual((m["registros_sin_message_id"], m["lineas_ilegibles"]), (2, 2))
        # Lo que sí se entiende de esas líneas se sigue midiendo.
        self.assertEqual(m["registros"][-1]["id"], "f-\ufffd")
        self.assertNotEqual(m["sesiones"][SID], "valido")

    def test_sin_movimientos_no_hay_duda_sobre_el_orden(self):
        buzon = self.s.buzon()
        buzon.pop("movidos_antes_de_registrar", None)
        buzon["buzones"] = {"INBOX": [], "Archive": []}
        _escribir(json.dumps(buzon), self.s.dir, "buzon.json")
        self.assertEqual(self.s.medir()["movidos_antes_de_registrar"], [])

    def test_un_movimiento_sin_message_id_deja_la_sesion_incompleta(self):
        with open(self.s.log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"session_id": SID, "to_folder": "Archive"}) + "\n")
        self.assertEqual(self.s.medir()["sesiones"], {SID: "incompleto"})

    def test_no_lee_un_buzon_a_medio_guardar(self):
        """El simulador lo reescribe en su sitio: a mitad, el JSON está cortado."""
        ruta = os.path.join(self.s.dir, "buzon.json")
        with open(ruta, "r+", encoding="utf-8") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            fh.truncate(100)
            p = subprocess.Popen([sys.executable, "-c", AVISA_AL_BLOQUEAR,
                                  os.path.join(_RAIZ, "scripts", "sesion_ficticia.py"), "medir", self.s.dir],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            aviso = p.stdout.readline()
            fh.write(self.limpio[ruta])
        out, err = p.communicate(timeout=60)
        self.assertEqual((aviso, p.returncode), (b"bloqueo %d\n" % fcntl.LOCK_SH, 0), err)
        self.assertEqual(json.loads(out.decode("utf-8")), self.s.medir())

    def test_medir_no_escribe(self):
        self.s.medir()
        self.assertEqual({ruta: _leer(ruta) for ruta in self.limpio}, self.limpio)


if __name__ == "__main__":
    unittest.main()
