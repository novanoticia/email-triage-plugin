"""scripts/compilar_applescript.py: qué compila y cómo falla.

`osacompile` solo existe en macOS: aquí se sustituye por uno falso que apunta lo
que recibe y rechaza un `if` sin cerrar y lo que lleve la marca ROMPE. Esto prueba
el script, no que los AppleScript compilen: eso lo dice el trabajo `macos` del CI.
"""
import io
import json
import os
import pathlib
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import compilar_applescript as ca  # noqa: E402

FALSO = '''#!%s
import json, os, sys
salida, fuente = sys.argv[2], sys.argv[3]
assert sys.argv[1] == "-o" and len(sys.argv) == 4, sys.argv
with open(fuente, encoding="utf-8") as f:
    t = f.read()
with open(os.path.join(os.path.dirname(sys.argv[0]), "recibidas"), "a") as f:
    f.write(json.dumps(t) + "\\n")
abierto = "if true then" in t and "end if" not in t
if (abierto and not os.environ.get("FALSO_TRAGA_TODO")) or "ROMPE" in t:
    sys.stderr.write(fuente + ":3: error: Expected end of line (-2741)\\n")
    sys.exit(1)
with open(salida, "wb") as f:
    f.write(b"compilado")
'''


# Para lo que no depende del inventario: generarlo entero lanza la CLI cinco veces.
una_pieza = mock.patch.object(ca, "piezas", new=lambda: [("uno", "return 1\n")])


class ConOsacompileFalso(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bin = pathlib.Path(tmp.name)
        self._ejecutable("osacompile", FALSO % sys.executable)
        # Si algo lo llamara, dejaría rastro. Sin `touch`: no está en este PATH.
        self.rastro = self.bin / "ejecutado"
        self._ejecutable("osascript", "#!/bin/sh\n: > '%s'\n" % self.rastro)
        entorno = mock.patch.dict(os.environ, {"PATH": str(self.bin)})
        entorno.start()
        self.addCleanup(entorno.stop)

    def _ejecutable(self, nombre, texto):
        ruta = self.bin / nombre
        ruta.write_text(texto, encoding="utf-8")
        ruta.chmod(ruta.stat().st_mode | stat.S_IXUSR)

    def _main(self, *argumentos):
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = ca.main(list(argumentos))
        return codigo, salida.getvalue()


class TestCompilacion(ConOsacompileFalso):
    def test_el_rastro_de_osascript_funciona(self):
        # Sin esto, «no hay rastro» podría significar que el espía está roto.
        subprocess.run(["osascript"], check=True)
        self.assertTrue(self.rastro.exists())

    def test_se_envia_a_compilar_cada_pieza_y_no_se_ejecuta_nada(self):
        # Una sola llamada: los recibos de `montar-mover` llevan un UUID nuevo.
        lista = ca.piezas()
        with mock.patch.object(ca, "piezas", return_value=lista):
            codigo, salida = self._main()
        self.assertEqual(codigo, 0, salida)
        recibidas = (self.bin / "recibidas").read_text(encoding="utf-8").splitlines()
        self.assertEqual([json.loads(r) for r in recibidas],
                         [ca.BIEN_FORMADO, ca.MAL_FORMADO] + [t for _, t in lista])
        self.assertIn("Compilan %d de %d" % ((len(lista),) * 2), salida)
        self.assertFalse(self.rastro.exists())

    def test_un_inventario_vacio_no_es_un_exito(self):
        with mock.patch.object(ca, "piezas", return_value=[]):
            for argumentos in ([], ["--listar"]):
                codigo, salida = self._main(*argumentos)
                self.assertEqual(codigo, 1)
                self.assertIn("inventario vacío", salida)

    @una_pieza
    def test_una_salida_vacia_o_ausente_no_es_un_compilado(self):
        for nombre, orden in (("vacía", ': > "$2"'), ("ausente", ":")):
            with self.subTest(nombre):
                self._ejecutable("osacompile", "#!/bin/sh\n%s\n" % orden)
                estado, error = ca.compilar(str(self.bin / "osacompile"), "return 1\n")
                self.assertEqual(estado, ca.FALLA)
                self.assertIn("sin dejar un script compilado", error)
                self.assertEqual(self._main()[0], 1)

    @una_pieza
    def test_solo_un_rechazo_de_osacompile_vale_como_control(self):
        # Compila lo demás, pero ante el script mal formado no llega a rechazarlo.
        for nombre, final, espera, pista in (
                ("sale con 0 sin fichero", "sys.exit(0)", 60, "sin dejar un script compilado"),
                ("muere por una señal", "os.kill(os.getpid(), 9)", 60, "señal 9"),
                ("se cuelga", "import time; time.sleep(30)", 2, "no terminó")):
            with self.subTest(nombre):
                self._ejecutable("osacompile",
                                 FALSO.replace("sys.exit(1)", final) % sys.executable)
                with mock.patch.object(ca, "ESPERA", espera):
                    codigo, salida = self._main()
                self.assertEqual(codigo, 1)
                self.assertIn(pista, salida)
                self.assertNotIn("Compilan", salida)

    @una_pieza
    def test_si_osacompile_lo_rechaza_todo_no_se_culpa_a_los_scripts(self):
        self._ejecutable("osacompile", "#!/bin/sh\nexit 1\n")
        codigo, salida = self._main()
        self.assertEqual(codigo, 1)
        self.assertIn("no compila ni un script mínimo", salida)

    def test_el_que_no_compila_sale_por_su_nombre_con_el_error_y_la_fuente(self):
        malas = [("bueno", "return 1\n"), ("el-malo", "return 1\nROMPE\n"),
                 ("otro-malo", "ROMPE\n")]
        with mock.patch.object(ca, "piezas", return_value=malas):
            codigo, salida = self._main()
        self.assertEqual(codigo, 1)
        self.assertIn("NO COMPILA: el-malo", salida)
        self.assertIn("Expected end of line (-2741)", salida)
        self.assertIn("   2  ROMPE", salida)
        # Un fallo no corta: se informa de todos en la misma pasada.
        self.assertIn("NO COMPILA: otro-malo", salida)
        self.assertRegex(salida, r"No compilan 2 de 3: el-malo, otro-malo\s*$")

    @una_pieza
    def test_si_osacompile_aceptara_cualquier_cosa_no_se_da_por_bueno(self):
        with mock.patch.dict(os.environ, {"FALSO_TRAGA_TODO": "1"}):
            codigo, salida = self._main()
        self.assertEqual(codigo, 1)
        self.assertIn("acepta un script mal formado", salida)

    def test_si_algo_falla_dice_si_se_resuelve_el_diccionario_de_mail(self):
        sonda = [(n, "ROMPE") for n, _ in ca.SONDAS_MAIL]
        with mock.patch.object(ca, "SONDAS_MAIL", sonda), \
                mock.patch.object(ca, "piezas", return_value=[("malo", "ROMPE")]):
            codigo, salida = self._main()
        self.assertEqual(codigo, 1)
        self.assertEqual(salida.count("diccionario de Mail"), len(sonda))

    def test_un_osacompile_colgado_cuenta_como_fallo(self):
        self._ejecutable("osacompile", "#!/bin/sh\nexec /bin/sleep 30\n")
        with mock.patch.object(ca, "ESPERA", 0.2):
            estado, error = ca.compilar(str(self.bin / "osacompile"), "return 1\n")
        self.assertEqual(estado, ca.FALLA)
        self.assertIn("no terminó", error)

    @una_pieza
    def test_sin_osacompile_avisa_y_no_pasa_por_bueno(self):
        (self.bin / "osacompile").unlink()
        codigo, salida = self._main()
        self.assertEqual(codigo, 2)
        self.assertIn("osacompile", salida)

    def test_listar_no_necesita_osacompile(self):
        (self.bin / "osacompile").unlink()
        codigo, salida = self._main("--listar")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida.splitlines(), [n for n, _ in ca.piezas()])


class TestInventario(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piezas = ca.piezas()
        cls.nombres = [n for n, _ in cls.piezas]

    def test_entra_todo_fichero_applescript_del_repositorio(self):
        for ruta in RAIZ.rglob("*.applescript"):
            rel = ruta.relative_to(RAIZ).as_posix()
            self.assertTrue(any(n.startswith(rel) for n in self.nombres), rel)

    def test_entran_los_bloques_de_la_documentacion_y_la_sonda_vip(self):
        texto = " ".join(self.nombres)
        for trozo in ("paso-1-proveedores.md", "salidas-por-modo.md", "sonda_vip.py"):
            self.assertIn(trozo, texto)

    def test_la_plantilla_se_trocea_por_script_sin_perder_nada(self):
        ruta = (ca.SKILL / "references" / "mail-consolidado.applescript")
        texto = ruta.read_text(encoding="utf-8")
        trozos = ca.trocear(texto)
        self.assertEqual("".join(t for _, t in trozos), texto)
        self.assertEqual([n for n, _ in trozos],
                         ["SCRIPT 1", "SCRIPT 2", "SCRIPT 3", "SCRIPT 4"])

    def test_no_queda_ningun_hueco_por_rellenar(self):
        for nombre, texto in self.piezas:
            self.assertIsNone(re.search(r"<<[A-Z_]+>>", texto), nombre)

    def test_un_hueco_desconocido_es_un_error_y_no_un_silencio(self):
        with self.assertRaisesRegex(ValueError, "HUECO_NUEVO"):
            ca.rellenar('set x to "<<HUECO_NUEVO>>"')

    def test_montar_mover_cubre_todas_las_ramas_de_la_cli(self):
        mover = [t for n, t in self.piezas if n.startswith("montar-mover")]
        self.assertEqual(len(mover), 5)
        # Archivo nativo o carpeta, por reply a otra carpeta o sin mover.
        self.assertEqual({("arcBoxOK" in t, "set rnBox to" in t) for t in mover},
                         {(a, b) for a in (True, False) for b in (True, False)})
        for t in mover:
            # Es lo que emite la CLI: por id de cuenta y con recibos.
            self.assertIn("accounts whose id is", t)
            self.assertIn("set recibostoReview to", t)
        todo = "\n".join(mover)
        for rama in ("set toReview to {}", "recibostoArchive", "recibostoReply",
                     "set resultados to resultados &"):
            self.assertIn(rama, todo)
        # Los valores que obligan a escapar tienen que llegar al compilador.
        self.assertIn('\\"', todo)
        self.assertIn("\\\\", todo)

    def test_los_scripts_de_mover_salen_de_la_cli(self):
        with mock.patch.object(ca.th, "cmd_montar_mover", side_effect=AssertionError):
            ca.piezas()

    def test_un_error_de_montar_mover_no_se_calla(self):
        with mock.patch.object(ca, "CASOS_MOVER", [("sin datos", {})]):
            with self.assertRaisesRegex(ValueError, "sin datos.*instancias_mail"):
                ca.piezas()

    def test_solo_correos_inventados(self):
        for nombre, texto in self.piezas:
            for dominio in re.findall(r"@([A-Za-z0-9.-]+\.[a-z]+)", texto):
                self.assertEqual(dominio, "example.invalid", nombre)


if __name__ == "__main__":
    unittest.main()
