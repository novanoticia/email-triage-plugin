"""scripts/compilar_applescript.py: qué compila y cómo falla.

`osacompile` solo existe en macOS: aquí se sustituye por uno falso que rechaza
los `tell` sin cerrar y lo que lleve la marca ROMPE. Esto prueba el script, no
que los AppleScript compilen: eso solo lo dice el trabajo `macos` del CI.
"""
import io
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
import os, sys
salida, fuente = sys.argv[2], sys.argv[3]
assert sys.argv[1] == "-o" and len(sys.argv) == 4, sys.argv
with open(fuente, encoding="utf-8") as f:
    t = f.read()
abiertos = t.count('tell application "Mail"\\n') > t.count("end tell")
if (abiertos and not os.environ.get("FALSO_TRAGA_TODO")) or "ROMPE" in t:
    sys.stderr.write(fuente + ":3: error: Expected end of line (-2741)\\n")
    sys.exit(1)
open(salida, "wb").close()
'''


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

    def test_todo_compila_y_no_se_ejecuta_nada(self):
        codigo, salida = self._main()
        self.assertEqual(codigo, 0, salida)
        self.assertIn("%d de %d" % ((len(ca.piezas()),) * 2), salida)
        self.assertFalse(self.rastro.exists())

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

    def test_si_osacompile_aceptara_cualquier_cosa_no_se_da_por_bueno(self):
        with mock.patch.dict(os.environ, {"FALSO_TRAGA_TODO": "1"}):
            codigo, salida = self._main()
        self.assertEqual(codigo, 1)
        self.assertIn("acepta un script mal formado", salida)

    def test_si_falta_el_diccionario_de_mail_lo_dice(self):
        sonda = [(n, "ROMPE") for n, _ in ca.SONDAS_MAIL]
        with mock.patch.object(ca, "SONDAS_MAIL", sonda):
            codigo, salida = self._main()
        self.assertIn("diccionario de Mail", salida)
        # Es una pista: el veredicto lo dan los scripts.
        self.assertEqual(codigo, 0)

    def test_un_osacompile_colgado_cuenta_como_fallo(self):
        self._ejecutable("osacompile", "#!/bin/sh\nexec /bin/sleep 30\n")
        with mock.patch.object(ca, "ESPERA", 0.2):
            error = ca.compilar(str(self.bin / "osacompile"), "return 1\n")
        self.assertIn("no terminó", error)

    def test_sin_osacompile_avisa_y_no_pasa_por_bueno(self):
        (self.bin / "osacompile").unlink()
        codigo, salida = self._main()
        self.assertEqual(codigo, 2)
        self.assertIn("osacompile", salida)

    def test_listar_no_necesita_osacompile(self):
        (self.bin / "osacompile").unlink()
        codigo, salida = self._main("--listar")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida.split("\n")[:-1], [n for n, _ in ca.piezas()])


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

    def test_montar_mover_cubre_todas_sus_ramas(self):
        mover = "\n---\n".join(t for n, t in self.piezas if n.startswith("montar-mover"))
        for rama in ("accounts whose name is", "accounts whose id is", "arcBoxOK",
                     "set rnBox to", "recibostoReview", "recibostoArchive",
                     "recibostoReply", "set toReview to {}",
                     "set resultados to resultados &", "fallidos_reply"):
            self.assertIn(rama, mover)
        # Los valores que obligan a escapar tienen que llegar al compilador.
        self.assertIn('\\"', mover)
        self.assertIn("\\\\", mover)

    def test_solo_correos_inventados(self):
        for nombre, texto in self.piezas:
            for dominio in re.findall(r"@([A-Za-z0-9.-]+\.[a-z]+)", texto):
                self.assertEqual(dominio, "example.invalid", nombre)


if __name__ == "__main__":
    unittest.main()
