"""Un reintento que no mueve nada no borra que el correo ya se movió (v3.28.24).

Si se relanza un lote con un correo ya movido, el segundo recibo dice
`fallido` (ya no está en el origen) y `estado-log` dejaba de ofrecer deshacer
el primero, confirmado. Datos inventados.
"""
import itertools
import json
from pathlib import Path
import tempfile
import unittest

import triage_helpers as th

SID, MID = "20261229-100000", "f-1@example.invalid"


class TestReintento(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = str(Path(temp.name) / "session_log.jsonl")

    def intento(self, lote, mail_id=1, **mas):
        r = th.cmd_registrar(self.log, dict({
            "session_id": SID, "ts": "2026-12-29T10:00:00Z", "subject": "Cita",
            "message_id": MID, "from": "p@example.invalid", "from_folder": "INBOX",
            "to_folder": "Revisar", "tier": "REVIEW", "score": 7,
            "modo_scoring": "determinista", "status": "pending", "lote_id": lote * 32,
            "mail_account_id": "CUENTA-1", "mail_id": mail_id}, **mas))
        self.assertTrue(r["ok"], r)

    def recibo(self, lote, estado, mail_id=1, **extra):
        if estado == "confirmado":
            extra.setdefault("mail_id_destino", 999)
        r = th.cmd_cerrar_lote(self.log, {"session_id": SID, "salida": json.dumps({
            "lote_id": lote * 32, "mail_account_id": "CUENTA-1", "resultados": [dict({
                "message_id": MID, "mail_id": mail_id, "from_folder": "INBOX",
                "to_folder": "Revisar", "estado": estado}, **extra)]})})
        self.assertTrue(r["ok"], r)

    def lote(self, lote, estado, **extra):
        self.intento(lote)
        self.recibo(lote, estado, **extra)

    def deshacer(self, ok=True):
        """El deshacer real, con su recibo inverso desde la instancia movida."""
        r = th.cmd_cerrar_deshacer(self.log, {
            "session_id": SID, "revertidos": [MID] if ok else [], "fallidos": [] if ok else [MID],
            "recibos_mail": [{"lote_id": "f" * 32, "mail_account_id": "CUENTA-1", "resultados": [
                dict({"message_id": MID, "mail_id": 999, "from_folder": "Revisar",
                      "to_folder": "INBOX", "estado": "confirmado" if ok else "fallido"},
                     **({"mail_id_destino": 1000} if ok else {}))]}]})
        self.assertTrue(r["ok"], r)

    def ver(self):
        e = th.cmd_estado_log(self.log, SID)
        self.assertEqual((e["movimientos"], e["cierre"]), (1, "confirmado"), e)
        c = e["correos"][0]
        return c["estado"], c["deshacible"], c.get("mail_id_destino")

    MOVIDO = ("movido", True, 999)

    def test_sigue_siendo_deshacible(self):
        self.lote("a", "confirmado")
        for lote in "bcd":
            self.lote(lote, "fallido")
            self.assertEqual(self.ver(), self.MOVIDO)
        listado = th.cmd_estado_log(self.log)["sesiones"]
        self.assertEqual([(s["session_id"], s["deshacibles"]) for s in listado], [(SID, 1)])
        v = th.cmd_verificar_sesion({"session_id": SID, "esperados": 4, "ruta": self.log})
        self.assertEqual((v["veredicto"], v["n_ok"]), ("valido", 1))

    def test_da_igual_el_orden_de_los_recibos(self):
        for n, orden in enumerate(itertools.permutations(
                (("a", "confirmado"), ("b", "fallido"), ("c", "fallido")))):
            with self.subTest(orden=orden):
                self.log += str(n)
                for lote in "abc":
                    self.intento(lote)
                for lote, estado in orden:
                    self.recibo(lote, estado)
                self.assertEqual(self.ver(), self.MOVIDO)

    def test_el_deshacer_cierra_el_intento_conservado(self):
        self.lote("a", "confirmado")
        self.lote("b", "fallido")
        self.deshacer()
        self.assertEqual(self.ver()[:2], ("deshecho", False))

    def test_deshacer_fallido_antes_del_reintento(self):
        self.lote("a", "confirmado")
        self.deshacer(ok=False)
        self.lote("b", "fallido")
        self.assertEqual(self.ver(), ("undo_fallido", True, 999))

    def test_control_lo_ya_deshecho_no_revive(self):
        self.lote("a", "confirmado")
        self.deshacer()
        self.lote("b", "fallido")
        self.assertEqual(self.ver()[:2], ("fallido", False))

    def test_control_sin_un_confirmado_no_se_ofrece(self):
        for n, estados in enumerate((("fallido",), ("fallido", "fallido"),
                                     ("no_verificado", "fallido"),
                                     ("confirmado", "no_verificado"),
                                     ("confirmado", "no_verificado", "fallido"))):
            with self.subTest(estados=estados):
                self.log += str(n)
                for lote, estado in zip("abc", estados):
                    self.lote(lote, estado)
                self.assertEqual(self.ver()[:2], (estados[-1], False))

    def test_control_un_reintento_sin_recibo_sigue_sin_cerrar(self):
        self.lote("a", "confirmado")
        self.intento("b")
        e = th.cmd_estado_log(self.log, SID)
        self.assertEqual((e["cierre"], e["deshacibles"]), ("sin_cerrar", 0))

    def test_control_otra_instancia_sigue_siendo_ambigua(self):
        self.lote("a", "confirmado")
        self.intento("b", mail_id=2)
        self.recibo("b", "fallido", mail_id=2)
        e = th.cmd_estado_log(self.log, SID)["correos"][0]
        self.assertEqual((e["estado"], e["deshacible"], e["mail_id"]), ("ambiguo", False, 2))


if __name__ == "__main__":
    unittest.main()
