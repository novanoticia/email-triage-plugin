"""El lector distingue «sin permiso de automatización» (v3.28.25).

El AppleScript reconoce el error -1743 por su número y devuelve un código
cerrado por stdout, como `sin_cuenta`; la salida de error se sigue descartando.
Aquí se comprueban el camino de Python y la FORMA del script. AppleScript no se
ejecuta en Linux: que capture el error de verdad solo se ve en un Mac con Mail.
"""
import json
import re
import subprocess
import unittest
from unittest import mock

from tests import DIR_SCRIPTS  # noqa: F401  (pone la skill en sys.path)
from tests import test_osascript_ficticio as ficticio
import leer_mailapp as lm

CODIGO = "permiso_automatizacion_denegado"


class TestCaminoDePython(unittest.TestCase):
    def error(self, **resultado):
        with mock.patch.object(lm.subprocess, "run", **resultado) as run, \
                self.assertRaises(lm.ErrorCaptura) as ctx:
            lm.leer({"cuenta": "Cuenta de prueba", "origen": "Entrada"})
        self.assertEqual(run.call_args[1]["stderr"], subprocess.DEVNULL)
        return str(ctx.exception)

    def salida(self, valor):
        return self.error(return_value=subprocess.CompletedProcess(
            ["osascript"], 0, json.dumps(valor).encode()))

    def test_el_codigo_del_script_es_el_error_del_lector(self):
        self.assertEqual(self.salida([CODIGO]), CODIGO)

    def test_un_codigo_desconocido_se_sigue_rechazando(self):
        for valor in (["otro_codigo"], [CODIGO + " "], [CODIGO, "texto inventado"], CODIGO, [-1743]):
            with self.subTest(valor):
                self.assertEqual(self.salida(valor), "respuesta_mail_invalida")

    def test_una_salida_con_error_sigue_siendo_inaccesible(self):
        self.assertEqual(self.error(side_effect=subprocess.CalledProcessError(1, ["osascript"])),
                         "mailapp_inaccesible")


class TestConElSimulador(ficticio._Base):
    leer = ficticio.TestLector.leer
    error = ficticio.TestLector.error

    def test_sin_permiso(self):
        self.cambiar(fallos={"permiso": True})
        self.assertEqual(self.error(), CODIGO)
        self.assertEqual(self.tipos(), ["lector:metadatos"])


class TestFormaDelScript(unittest.TestCase):
    def setUp(self):
        lineas = lm._SCRIPT.read_text(encoding="utf-8").splitlines()
        self.lineas = [x.strip() for x in lineas if not x.strip().startswith("--")]

    def test_el_manejador_mira_el_numero_y_relanza_lo_demas(self):
        inicio = self.lineas.index("on run argumentos")
        self.assertEqual(self.lineas[inicio:self.lineas.index("end run") + 1], [
            "on run argumentos",
            "try",
            "return my leer(argumentos)",
            "on error mensaje number numero",
            'if numero is -1743 then return my codificar({"%s"})' % CODIGO,
            "error mensaje number numero",
            "end try",
            "end run"])

    def test_el_texto_del_error_solo_se_usa_para_relanzarlo(self):
        self.assertEqual([x for x in self.lineas if re.search(r"\bmensaje\b", x)],
                         ["on error mensaje number numero", "error mensaje number numero"])
        self.assertEqual(sum(x.startswith("on error") for x in self.lineas), 1)

    def test_el_primer_acceso_a_mail_no_tiene_un_try_que_se_lo_trague(self):
        cuerpo = self.lineas[self.lineas.index("on leer(argumentos)"):self.lineas.index("end leer")]
        antes = cuerpo[:cuerpo.index("repeat with unaCuenta in (every account)")]
        self.assertIn('tell application "Mail"', antes)
        self.assertNotIn("try", antes)


if __name__ == "__main__":
    unittest.main()
