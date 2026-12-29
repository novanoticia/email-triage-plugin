"""Un lote de Mail.app sin su recibo no es `valido` por llevar un session_id antiguo.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_sesion_legado_con_recibo_pendiente.py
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

class TestLegadoConLote(Base):
    def test_las_dos_vistas_dicen_sin_cerrar(self):
        """`lote_id` no existía antes del corte: esta sesión no puede ser legado.
        `estado-log` ya lo ve; `verificar-sesion` da la sesión por buena."""
        sid = "20261017-100000"
        self.assertTrue(th.cmd_registrar(self.log, fila(1, sid))["ok"])
        self.assertEqual(th.cmd_estado_log(self.log, sid)["cierre"], "sin_cerrar")
        v = th.cmd_verificar_sesion({"session_id": sid, "esperados": 1, "ruta": self.log})
        self.assertEqual((v["veredicto"], v["cierre"]), ("sin_cerrar", "sin_cerrar"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
