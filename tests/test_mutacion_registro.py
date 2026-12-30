"""Huecos que encontró la mutación en lo que registra correo movido:
`registrar`, `cerrar-lote`, `verificar-sesion` y `cerrar-deshacer`.

Cada freno se podía quitar sin que fallara nada. Correos inventados,
tempfiles y sin red; ningún test mueve correo.
"""
import errno
import json
import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

from tests import DIR_SCRIPTS  # noqa: F401  (pone scripts/ en sys.path)
import triage_helpers as th

SID = "20261122-101500"
CUENTA = "cuenta-de-prueba"
A, B = "a@example.invalid", "b@example.invalid"


def _fila(mid=A, mail_id=125, **mas):
    return {"message_id": mid, "mail_id": mail_id,
            "from_folder": "Entrada", "to_folder": "Revisión", **mas}


def _recibo(*filas, lote="a", cuenta=CUENTA):
    return {"lote_id": lote * 32, "mail_account_id": cuenta,
            "resultados": [{"estado": "confirmado", **f} for f in filas]}


class _Base(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base = d.name
        self.ruta = os.path.join(d.name, "session_log.jsonl")
        p = mock.patch.dict(os.environ, {th.ENV_BASE_ESTADO: d.name})
        p.start()
        self.addCleanup(p.stop)

    def _movimiento(self, *args, **mas):
        reg = dict(_fila(*args), session_id=SID, lote_id="a" * 32,
                   mail_account_id=CUENTA, score=6, modo_scoring="determinista",
                   status="pending")
        reg.update(mas)
        return {k: v for k, v in reg.items() if v is not None}

    def _registra(self, *args, **mas):
        return th.cmd_registrar(self.ruta, self._movimiento(*args, **mas))

    def _a_mano(self, *registros):
        """Líneas que `registrar` no escribiría: un log editado o dañado."""
        with open(self.ruta, "a", encoding="utf-8") as fh:
            for r in registros:
                fh.write((r if isinstance(r, str) else json.dumps(r)) + "\n")

    def _cierra(self, salida):
        return th.cmd_cerrar_lote(self.ruta, {"session_id": SID, "salida": salida})

    def _verifica(self, esperados=1, **mas):
        return th.cmd_verificar_sesion(
            {"session_id": SID, "esperados": esperados, "ruta": self.ruta, **mas})

    def _lineas(self):
        if not os.path.exists(self.ruta):
            return []
        with open(self.ruta, encoding="utf-8") as fh:
            return fh.readlines()


class TestRegistrar(_Base):
    def test_movimiento_de_mail_sin_lote_cuenta_o_identidad(self):
        for mal in ({"lote_id": 5}, {"lote_id": "z" * 32}, {"mail_account_id": 5},
                    {"mail_account_id": " "}, {"mail_id": None}):
            with self.subTest(mal):
                r = self._registra(**mal)
                self.assertEqual((r["ok"], r["bloquea_movimiento"]), (False, True))
        self.assertEqual(self._lineas(), [])

    def test_origen_desconocido_o_regla_vacia(self):
        for mal in ({"origen": "a_ojo"}, {"origen": "regla_manual", "regla": "  "}):
            with self.subTest(mal):
                r = self._registra(**mal)
                self.assertEqual((r["ok"], r["bloquea_movimiento"]), (False, True))
        self.assertEqual(self._lineas(), [])

    def test_un_recibo_valido_no_se_escribe_a_mano(self):
        self.assertTrue(self._registra()["ok"])
        cierre = dict(_recibo(_fila()), event=th.EVENTO_CIERRE, session_id=SID,
                      n_ok=1, n_lanzados=1, fallidos=[])
        self.assertIs(th.cmd_registrar(self.ruta, cierre)["ok"], False)
        self.assertEqual(len(self._lineas()), 1)

    def test_el_log_solo_lo_lee_su_dueno(self):
        self._registra()
        self.assertEqual(stat.S_IMODE(os.stat(self.ruta).st_mode), 0o600)

    def test_un_fallo_de_disco_nunca_da_ok(self):
        lleno = OSError(errno.ENOSPC, "sin espacio")
        with mock.patch.object(th.os, "write", side_effect=lleno):
            self.assertIs(self._registra()["ok"], False)
        self.assertEqual(self._lineas(), [])
        fichero = os.path.join(self.base, "fichero")
        open(fichero, "w").close()
        for ruta in (self.base, os.path.join(fichero, "log.jsonl")):
            with self.subTest(ruta):
                self.assertIs(th.cmd_registrar(ruta, self._movimiento())["ok"], False)

    def test_rotacion_persistente_ni_da_ok_ni_escribe(self):
        with mock.patch.object(th, "_fd_apunta_a", return_value=False):
            self.assertIs(self._registra()["ok"], False)
        self.assertEqual(self._lineas(), [])

    def test_sin_flock_no_se_cierra_un_lote_y_registrar_no_miente(self):
        self._registra()
        with mock.patch.dict(sys.modules, {"fcntl": None}):
            self.assertIs(self._cierra(_recibo(_fila()))["ok"], False)
            self.assertEqual(len(self._lineas()), 1)
            # Escribir o negarse, pero que `ok` diga lo que hay en el diario.
            r = self._registra(B, 126)
        self.assertEqual(r["ok"], B in "".join(self._lineas()))


class TestCerrarLote(_Base):
    def test_repetir_el_cierre_no_escribe_y_uno_distinto_se_rechaza(self):
        self._registra()
        self.assertGreater(self._cierra(_recibo(_fila()))["bytes"], 0)
        r = self._cierra(_recibo(_fila()))
        self.assertEqual((r["ok"], r["escrito"], r["bytes"]), (True, False, 0))
        r = self._cierra(_recibo(_fila(estado="fallido")))
        self.assertIs(r["ok"], False)
        self.assertEqual(len(self._lineas()), 2)

    def test_un_lote_de_mail_no_se_cierra_con_la_salida_de_texto(self):
        self._registra()
        r = self._cierra("movidos_review:1/1 movidos_archive:0/0")
        self.assertIs(r["ok"], False)
        self.assertEqual(len(self._lineas()), 1)

    def test_el_registro_previo_tiene_que_ser_inequivoco(self):
        for otro in (self._movimiento(),                           # repetido
                     self._movimiento(B, 126, mail_account_id="otra"),
                     self._movimiento(B, "126")):
            with self.subTest(otro):
                if os.path.exists(self.ruta):
                    os.unlink(self.ruta)
                self._a_mano(self._movimiento(), otro)
                r = self._cierra(_recibo(_fila(), _fila(B, 126)))
                self.assertIs(r["ok"], False)
                self.assertIn("inequívoco", r["error"])
                self.assertEqual(len(self._lineas()), 2)

    def test_un_movimiento_repetido_no_se_cierra_como_uno(self):
        self._a_mano(self._movimiento(), self._movimiento())
        self.assertIs(self._cierra(_recibo(_fila()))["ok"], False)

    def test_lineas_ajenas_o_rotas_no_impiden_el_cierre(self):
        self._registra()
        self._a_mano("[]", "{rota", {"session_id": SID, "lote_id": "a" * 32,
                                     "nota": "telemetría"})
        antes = self._lineas()
        self.assertTrue(self._cierra(_recibo(_fila()))["ok"])
        self.assertEqual(self._lineas()[:-1], antes)
        cierre = json.loads(self._lineas()[-1])
        self.assertEqual((cierre["event"], cierre["session_id"], cierre["lote_id"]),
                         ("move_batch_done", SID, "a" * 32))
        self.assertEqual(self._verifica()["veredicto"], "valido")

    def test_entrada_invalida(self):
        for datos in (None, {}, {"session_id": 5}, {"session_id": " "}):
            with self.subTest(datos):
                if datos is not None:
                    datos = dict(datos, salida=_recibo(_fila()))
                r = th.cmd_cerrar_lote(self.ruta, datos)
                self.assertIs(r["ok"], False)
                self.assertIn("se esperaba" if datos is None else
                              "session_id ausente", r["error"])
        self.assertEqual(self._lineas(), [])


class TestVerificarSesion(_Base):
    def _cierre(self, *filas):
        """El cierre de un lote confirmado, escrito a mano."""
        return dict(_recibo(*filas), event="move_batch_done", session_id=SID,
                    n_ok=len(filas), n_lanzados=len(filas), fallidos=[])

    def test_el_recibo_tiene_que_ser_de_los_movimientos_registrados(self):
        # `cerrar-lote` no lo escribiría: se comprueba también al leer.
        for movidos, recibo in (([_fila()], [_fila(mail_id=126)]),
                                ([_fila(), _fila()], [_fila()])):
            with self.subTest(movidos):
                if os.path.exists(self.ruta):
                    os.unlink(self.ruta)
                self._a_mano(*[dict(self._movimiento(), **m) for m in movidos])
                self._a_mano(self._cierre(*recibo))
                r = self._verifica(len(movidos))
                self.assertEqual((r["ok"], r["veredicto"]), (False, "descuadre"))
                self.assertIn("movido(s)", r["error"])

    def test_los_no_verificados_se_nombran(self):
        self._registra()
        self._registra(B, 126)
        self._cierra(_recibo(_fila(), _fila(B, 126, estado="no_verificado")))
        r = self._verifica(2)
        self.assertEqual((r["veredicto"], r["no_verificados"], r["fallidos"]),
                         ("valido", [B], [B]))
        self.assertNotIn("error", r)

    def test_registrar_mas_de_lo_declarado_no_es_valido(self):
        self._registra()
        self._cierra(_recibo(_fila()))
        r = self._verifica(0)
        self.assertEqual((r["ok"], r["veredicto"], r["faltan"]), (False, "incompleto", 0))
        self.assertIn("declara 0 movimiento(s)", r["error"])

    def test_solo_se_avisa_de_recorte_si_sobran_lineas(self):
        self._registra()
        self._cierra(_recibo(_fila()))
        with mock.patch.object(th, "MAX_LINEAS_SESSION_LOG", 2):
            self.assertNotIn("truncado", self._verifica())
            self._a_mano({"session_id": "otra"})
            r = self._verifica()
        self.assertIs(r["truncado"], True)
        self.assertIn("2 líneas de 3", r["aviso"])

    def test_sin_ruta_lee_el_log_de_la_base(self):
        th.cmd_registrar(th.RUTA_SESSION_LOG, self._movimiento())
        r = self._verifica(ruta=None)
        self.assertEqual((r["registrados"], r["ruta"]), (1, self.ruta))

    def test_entrada_invalida_o_log_ilegible(self):
        for datos, error in (
                (None, "se esperaba"), ({"session_id": " "}, "session_id"),
                ({"session_id": SID, "esperados": True}, "un entero"),
                ({"session_id": SID, "ruta": 5}, "una cadena"),
                ({"session_id": SID, "ruta": self.base}, self.base)):
            with self.subTest(datos):
                r = th.cmd_verificar_sesion(datos)
                self.assertIn(error, r["error"])
                self.assertEqual((r["ok"], r["veredicto"], r["registrados"]),
                                 (False, "sin_registro", 0))
        for datos in ({}, {"esperados": -1}):
            r = th.cmd_verificar_sesion(dict(datos, session_id=SID, ruta=self.ruta))
            self.assertEqual((r["esperados"], r["faltan"]), (0, 0))


class TestCerrarDeshacer(_Base):
    def setUp(self):
        super().setUp()
        self._registra()
        self._registra(B, 126)
        self._cierra(_recibo(_fila(), _fila(B, 126)))

    def _deshace(self, revertidos=(), fallidos=(), recibos=(), ruta="", **mas):
        return th.cmd_cerrar_deshacer(self.ruta if ruta == "" else ruta, {
            "session_id": SID, "revertidos": list(revertidos),
            "fallidos": list(fallidos), "recibos_mail": list(recibos), **mas})

    @staticmethod
    def _inverso(*filas, lote="b"):
        return _recibo(*(dict(f, from_folder="Revisión", to_folder="Entrada")
                         for f in filas), lote=lote)

    def test_recibos_ya_deshechos_no_estorban(self):
        fa, fb = _fila(), _fila(B, 126)
        self.assertTrue(self._deshace([A], recibos=[self._inverso(fa)])["ok"])
        r = self._deshace([A, B], recibos=[self._inverso(fa, fb)])
        self.assertEqual((r["ok"], r["ya_deshechos"], r["n_revertidos"]), (True, [A], 1))
        r = self._deshace([A], [B])
        self.assertEqual((r["ok"], r["escrito"], r["n_revertidos"], r["n_fallidos"]),
                         (True, False, 0, 0))

    def test_solo_fallidos_tambien_se_registra(self):
        fa, fb = _fila(), _fila(B, 126)
        self.assertTrue(self._deshace([A], recibos=[self._inverso(fa)])["ok"])
        r = self._deshace([A], [B], [self._inverso(dict(fb, estado="fallido"))])
        self.assertEqual((r["escrito"], r["n_fallidos"]), (True, 1))
        r = self._deshace([], [B], [self._inverso(dict(fb, estado="fallido"))])
        self.assertEqual((r["escrito"], r["n_fallidos"]), (True, 1))

    def test_recibo_invalido_o_repetido(self):
        bueno = self._inverso(_fila())
        antes = self._lineas()
        for recibos in ([{}], [bueno, self._inverso(_fila(), lote="c")]):
            with self.subTest(recibos):
                self.assertIs(self._deshace([A], recibos=recibos)["ok"], False)
        self.assertEqual(self._lineas(), antes)

    def test_entrada_invalida(self):
        antes = self._lineas()
        for datos in ({"session_id": " ", "revertidos": [A]},
                      {"session_id": SID, "revertidos": A, "fallidos": [B]},
                      {"session_id": SID, "revertidos": [A], "fallidos": B}):
            with self.subTest(datos):
                r = th.cmd_cerrar_deshacer(self.ruta, datos)
                self.assertIs(r["ok"], False)
                self.assertIn("session_id ausente" if datos["session_id"] == " "
                              else "deben ser listas", r["error"])
        self.assertEqual(self._lineas(), antes)

    def test_sin_ruta_escribe_en_el_log_de_la_base(self):
        r = self._deshace([A], recibos=[self._inverso(_fila())], ruta=None)
        self.assertEqual((r["ok"], r["ruta"]), (True, self.ruta))
        self.assertEqual(len(self._lineas()), 4)


if __name__ == "__main__":
    unittest.main()
