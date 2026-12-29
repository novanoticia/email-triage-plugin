"""Si el config de la base existe pero no se puede leer, no sale nada.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_privacidad_base_ilegible.py
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import clasificadores as nc  # noqa: E402


class TestBaseIlegible(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.ruta = os.path.join(temp.name, "config.yaml")

    def test_control_sin_config_en_la_base(self):
        self.assertEqual(nc.privacidad_de_base({}, ruta=self.ruta), {})

    def test_enlace_roto(self):
        """P. ej. un config enlazado a una carpeta sincronizada que no está montada."""
        os.symlink(self.ruta + ".no-existe", self.ruta)
        with self.assertRaises(nc.ErrorCapaDisco):
            nc.privacidad_de_base({}, ruta=self.ruta)

    def test_directorio(self):
        os.mkdir(self.ruta)
        with self.assertRaises(nc.ErrorCapaDisco):
            nc.privacidad_de_base({}, ruta=self.ruta)


if __name__ == "__main__":
    unittest.main(verbosity=2)
