"""Una escritura a medias en el diario no puede responder `ok: true`.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_registro_escritura_corta.py
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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

class TestEscrituraCorta(Base):
    def test_no_da_por_guardado_lo_que_no_cabe(self):
        """Disco casi lleno: os.write guarda 40 bytes y avisa solo con su retorno.
        Vale que lo complete o que diga `ok: false`; no que diga que sí y no esté."""
        real, llamadas = os.write, []

        def corta(fd, datos):
            llamadas.append(len(datos))
            return real(fd, datos[:40] if len(llamadas) == 1 else datos)
        with mock.patch.object(th.os, "write", corta):
            r = th.cmd_registrar(self.log, fila(1))
        self.assertTrue(llamadas)
        self.assertEqual(r["ok"], "f-1@example.invalid" in self.ids(),
                         "respuesta %r; líneas legibles %r" % (r, self.ids()))

if __name__ == "__main__":
    unittest.main(verbosity=2)
