"""«Dejar en el mismo buzón» se reconoce aunque la tilde venga descompuesta.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_mover_mismo_buzon_nfd.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import unicodedata  # noqa: E402
import triage_helpers as th  # noqa: E402


class TestMismoBuzon(unittest.TestCase):
    def plan(self, destino):
        r = th.cmd_montar_mover({
            "cuenta": "Trabajo", "mail_account_id": "CUENTA-1", "origen": "Recepción",
            "destino_review": "Revisar", "destino_reply_needed": destino,
            "mids_reply_needed": ["f-1@example.invalid"],
            "instancias_mail": {"f-1@example.invalid": 1}})
        self.assertTrue(r["ok"], r)
        return r["n_reply_needed"], r["n_reply_omitidos"]

    def test_nfc_y_nfd_son_el_mismo(self):
        self.assertEqual(self.plan("Recepción"), (0, 1))   # control
        self.assertEqual(self.plan(unicodedata.normalize("NFD", "Recepción")), (0, 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
