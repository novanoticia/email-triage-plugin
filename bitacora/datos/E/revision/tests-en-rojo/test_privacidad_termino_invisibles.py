"""Un término privado partido por un carácter invisible se sigue reconociendo.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_privacidad_termino_invisibles.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import triage_helpers as th  # noqa: E402


class TestInvisibles(unittest.TestCase):
    def test_termino_partido(self):
        terminos, _ = th.privacidad_externos({"filtros": {"no_enviar_a_externos": {
            "terminos": ["Lucía Ferrándiz"]}}})
        # U+200B ya se cubre (control); los demás tampoco se ven y pasan.
        for ch in ("\u200b", "\U000e0100", "\u180b", "\u3164", "\u2800"):
            with self.subTest(caracter=ascii(ch)):
                self.assertTrue(th.contiene_dato_privado(
                    ("Nota de Luc%sía Ferrándiz" % ch,), terminos, False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
