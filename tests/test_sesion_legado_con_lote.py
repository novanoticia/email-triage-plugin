"""Un lote de Mail.app sin su recibo no es `valido` por llevar un session_id antiguo (v3.28.24).

`legado` disculpa a las sesiones que no podían cerrarse. Una fila con `lote_id`
sí podía: ese campo es posterior al corte. `estado-log` ya lo veía. Datos inventados.
"""
import json
from pathlib import Path
import tempfile
import unittest

import triage_helpers as th

ANTIGUA, ACTUAL = "20261017-100000", "20261229-100000"


class TestLegadoConLote(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = str(Path(temp.name) / "session_log.jsonl")

    def mover(self, sid, n=1, **mas):
        fila = dict({"session_id": sid, "ts": "2026-10-17T10:00:00Z", "subject": "Cita",
                     "message_id": "f-%d@example.invalid" % n, "from": "p@example.invalid",
                     "from_folder": "INBOX", "to_folder": "Revisar", "tier": "REVIEW",
                     "score": 7, "modo_scoring": "determinista", "status": "pending"}, **mas)
        self.assertTrue(th.cmd_registrar(self.log, fila)["ok"])

    def con_lote(self, sid, n=1):
        self.mover(sid, n, lote_id="a" * 32, mail_account_id="CUENTA-1", mail_id=n)

    def ver(self, sid, esperados=1):
        v = th.cmd_verificar_sesion({"session_id": sid, "esperados": esperados, "ruta": self.log})
        self.assertEqual(v["cierre"], th.cmd_estado_log(self.log, sid)["cierre"])
        return v["ok"], v["veredicto"], v["cierre"]

    def test_sin_recibo_no_es_valido(self):
        for sid in (ANTIGUA, ACTUAL):
            with self.subTest(sid=sid):
                self.con_lote(sid)
                self.assertEqual(self.ver(sid), (False, "sin_cerrar", "sin_cerrar"))

    def test_mezcla_de_filas_con_y_sin_lote(self):
        self.mover(ANTIGUA, 1)
        self.con_lote(ANTIGUA, 2)
        self.assertEqual(self.ver(ANTIGUA, 2), (False, "sin_cerrar", "sin_cerrar"))

    def test_control_con_su_recibo_es_valido(self):
        self.con_lote(ANTIGUA)
        r = th.cmd_cerrar_lote(self.log, {"session_id": ANTIGUA, "salida": json.dumps({
            "lote_id": "a" * 32, "mail_account_id": "CUENTA-1", "resultados": [
                {"message_id": "f-1@example.invalid", "mail_id": 1, "from_folder": "INBOX",
                 "to_folder": "Revisar", "estado": "confirmado", "mail_id_destino": 9}]})})
        self.assertTrue(r["ok"], r)
        self.assertEqual(self.ver(ANTIGUA), (True, "valido", "confirmado"))

    def test_control_una_sesion_antigua_sin_lote_sigue_siendo_legado(self):
        self.mover(ANTIGUA)
        self.assertEqual(self.ver(ANTIGUA), (True, "valido", "legado"))


if __name__ == "__main__":
    unittest.main()
