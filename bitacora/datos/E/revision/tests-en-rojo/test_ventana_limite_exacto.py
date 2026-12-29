"""El límite exacto de la ventana se trata igual con orden y sin orden.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_ventana_limite_exacto.py
"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import leer_mailapp as lm  # noqa: E402


class TestLimite(unittest.TestCase):
    def test_el_segundo_exacto_queda_fuera(self):
        """La lectura sin orden usa `date received > corte` y `_indice_ordenado` dice imitarla."""
        filas = [[1, -172801], [2, -172800], [3, -172799]]
        with mock.patch.object(lm, "_capturar", return_value=("CUENTA-1", 3, filas)):
            self.assertEqual(lm._indice_ordenado(["indice"], "antiguos", 48)[1], [3])


if __name__ == "__main__":
    unittest.main(verbosity=2)
