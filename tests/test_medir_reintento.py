"""`sesion_ficticia.py medir` cuenta intentos distintos (v3.28.25).

Un movimiento que falla y se repite en otro lote deja dos filas con el mismo
Message-ID: la sesión es correcta y salía `incompleto`. Buzón inventado.
"""
import json
import os
import unittest

from tests import test_sesion_ficticia as base

MID = base._mid(2)


class TestMedirReintento(base._ConTemporal):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.s = s = base._Sesion(os.path.join(cls.tmp, "sesion"))
        base._orden("preparar", s.dir, "--ids", "1-3")
        cls.mover([1, 2], {MID: "fallido"})
        cls.primero = base._leer(s.log)
        cls.mover([2], {})
        cls.reintento = base._leer(s.log)

    @classmethod
    def mover(cls, numeros, fallos):
        buzon = cls.s.buzon()
        buzon["fallos"]["mover"] = fallos
        base._escribir(json.dumps(buzon), cls.s.dir, "buzon.json")
        montado = cls.s.montar(archive=numeros)
        for n in numeros:
            cls.s.registrar(montado, n, "ARCHIVE")
        cls.s.cerrar(cls.s.ejecutar(montado))

    def veredicto(self, registro):
        base._escribir(registro, self.s.log)
        return self.s.medir()["sesiones"]

    def filas(self):
        return [x for x in self.reintento.splitlines(True) if json.loads(x).get("message_id") == MID]

    def test_un_reintento_en_otro_lote_es_valido(self):
        a, b = map(json.loads, self.filas())
        self.assertNotEqual(a["lote_id"], b["lote_id"])
        self.assertEqual(a["mail_id"], b["mail_id"])
        self.assertEqual(self.veredicto(self.reintento), {base.SID: "valido"})

    def test_una_fila_duplicada_en_el_mismo_lote_no_es_valida(self):
        for fila in self.filas():
            self.assertEqual(self.veredicto(self.reintento + fila), {base.SID: "incompleto"})

    def test_una_sesion_sin_reintentos_no_cambia(self):
        self.assertEqual(self.veredicto(self.primero), {base.SID: "valido"})
        self.assertEqual(self.veredicto(self.primero + self.filas()[0]), {base.SID: "incompleto"})

    def test_un_lote_id_con_otra_forma_no_impide_medir(self):
        rara = dict(json.loads(self.filas()[0]), lote_id=["x"], mail_id={})
        self.assertNotEqual(self.veredicto(self.reintento + json.dumps(rara) + "\n"),
                            {base.SID: "valido"})

    def test_un_identificador_sin_su_forma_no_crea_otro_intento(self):
        """Mismo correo dos veces, sin lote y con un cierre agregado que dice dos."""
        fila = {"session_id": base.SID, "message_id": MID, "from_folder": "INBOX", "to_folder": "Archive",
                "tier": "ARCHIVE", "score": -4, "modo_scoring": "determinista", "status": "pending"}
        cierre = {"session_id": base.SID, "event": "move_batch_done", "n_ok": 2}
        for extra in ({}, {"mail_id": {}}, {"lote_id": 1}, {"lote_id": "otro"}, {"mail_id": 1002},
                      {"lote_id": 1, "mail_id": 1002}):
            with self.subTest(extra):
                filas = (fila, dict(fila, **extra), cierre)
                self.assertEqual(self.veredicto("".join(json.dumps(f) + "\n" for f in filas)),
                                 {base.SID: "incompleto"})


if __name__ == "__main__":
    unittest.main()
