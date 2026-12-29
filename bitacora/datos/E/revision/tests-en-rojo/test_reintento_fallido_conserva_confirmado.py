"""Un reintento que no mueve nada no borra que el correo ya se movió.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_reintento_fallido_conserva_confirmado.py
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import triage_helpers as th  # noqa: E402


def fila(n, sid="20261229-100000", **mas):
    return dict({"session_id": sid, "ts": "2026-12-29T10:00:00Z", "subject": "Cita",
                 "message_id": "f-%d@example.invalid" % n, "from": "p@example.invalid",
                 "from_folder": "INBOX", "to_folder": "Revisar", "tier": "REVIEW", "score": 7,
                 "modo_scoring": "determinista", "status": "pending", "lote_id": "a" * 32,
                 "mail_account_id": "CUENTA-1", "mail_id": n}, **mas)


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = os.path.join(temp.name, "session_log.jsonl")

    def ids(self):
        """Message-ID de las líneas que se pueden leer."""
        salida = []
        for linea in Path(self.log).read_text(encoding="utf-8").splitlines():
            try:
                salida.append(json.loads(linea)["message_id"])
            except ValueError:
                pass
        return salida

class TestReintento(Base):
    def lote(self, lote, estado, **extra):
        self.assertTrue(th.cmd_registrar(self.log, fila(1, lote_id=lote))["ok"])
        recibo = {"lote_id": lote, "mail_account_id": "CUENTA-1", "resultados": [
            dict({"message_id": "f-1@example.invalid", "mail_id": 1, "from_folder": "INBOX",
                  "to_folder": "Revisar", "estado": estado}, **extra)]}
        r = th.cmd_cerrar_lote(self.log, {"session_id": "20261229-100000",
                                          "salida": json.dumps(recibo)})
        self.assertTrue(r["ok"], r)

    def correo(self):
        return th.cmd_estado_log(self.log, "20261229-100000")["correos"][0]

    def test_sigue_siendo_deshacible(self):
        """El segundo lote falla porque el correo ya está en el destino."""
        self.lote("a" * 32, "confirmado", mail_id_destino=999)
        self.assertTrue(self.correo()["deshacible"])
        self.lote("b" * 32, "fallido")
        c = self.correo()
        self.assertEqual((c["deshacible"], c.get("mail_id_destino")), (True, 999), c)

if __name__ == "__main__":
    unittest.main(verbosity=2)
