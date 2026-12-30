"""Huecos que encontró la mutación en `montar-mover` y `applescript_quote`.

Se mira el texto del script y lo que devolvería, sin ejecutarlo; no se mueve
ningún correo y el diario es un tempfile.
"""
import json
import os
import re
import tempfile
import unittest
from unittest import mock

from tests import DIR_SCRIPTS  # noqa: F401  (pone scripts/ en sys.path)
import triage_helpers as th

A, B = "a@example.invalid", "b@example.invalid"


def _datos(**mas):
    d = {"cuenta": "Trabajo", "origen": "Entrada", "destino_review": "Revisión",
         "mids_review": [A], "instancias_mail": {A: 125},
         "mail_account_id": "cuenta-de-prueba"}
    d.update(mas)
    return d


_LITERAL = r'"(?:[^"\\\n]|\\.)*"'


def _script(r):
    """El script con los blancos seguidos hechos uno: la sangría no importa."""
    return re.sub(r"[ \t]+", " ", r["script"])


def _literales(texto):
    return [json.loads(t) for t in re.findall(_LITERAL, texto)]


def _valor(expresion, separador, **variables):
    """Lo que vale en AppleScript una suma de literales y `(variable as …)`."""
    trozo = r"\s*(?:(%s)|\((\w+) as (?:text|string)\))\s*" % _LITERAL
    if not re.fullmatch(trozo + "(?:&" + trozo + ")*", expresion):
        raise AssertionError("no es una suma de textos: " + expresion)
    partes = []
    for literal, nombre in re.findall(trozo, expresion):
        v = json.loads(literal) if literal else variables[nombre]
        partes.append(separador.join(v) if isinstance(v, list) else str(v))
    return "".join(partes)


class TestMontarMover(unittest.TestCase):
    def test_identificador_de_cuenta_invalido_no_da_script(self):
        for malo in ("", "  ", 5, ["x"]):
            with self.subTest(malo):
                r = th.cmd_montar_mover(_datos(mail_account_id=malo))
                self.assertIs(r["ok"], False)
                self.assertNotIn("script", r)
                self.assertIn("mail_account_id", r["error"])

    def test_el_script_comprueba_la_cuenta_y_empieza_el_recibo_vacio(self):
        s = _script(th.cmd_montar_mover(_datos(mids_archive=[B],
                                               instancias_mail={A: 125, B: 126})))
        mueve = s.index("move candidato to")
        self.assertLess(s.index("if id of acct is not identificadorCuenta then error"),
                        mueve)
        # Vaciarlo después del primer movimiento perdería ese resultado.
        self.assertLess(s.rindex("set resultados to {}"), mueve)

    def _rechaza(self, texto, **mas):
        r = th.cmd_montar_mover(_datos(**mas))
        self.assertIs(r["ok"], False)
        self.assertNotIn("script", r)
        self.assertIn(texto, r["error"])

    def test_instancias_de_mail_invalidas_no_dan_script(self):
        for malo in ([A], {A: "125"}, {A: True}, {A: 1.5}, {A: 0}, {A: -1}, {A: 2**31}):
            with self.subTest(malo):
                self._rechaza("id interno positivo", instancias_mail=malo)
        for bueno in (1, 2**31 - 1):
            self.assertIs(th.cmd_montar_mover(
                _datos(instancias_mail={A: bueno}))["ok"], True)

    def test_dos_correos_no_comparten_instancia(self):
        self._rechaza("repetidas", mids_review=[A, B], instancias_mail={A: 125, B: 125})

    def test_message_ids_de_otro_tipo_no_dan_script(self):
        for malo in (None, True, [A]):
            with self.subTest(malo):
                self._rechaza("debe ser texto", mids_review=[malo])

    def test_listas_nulas_valen_como_vacias(self):
        r = th.cmd_montar_mover(_datos(mids_review=None, mids_archive=None,
                                       destino_reply_needed="Responder",
                                       mids_reply_needed=None))
        self.assertIs(r["reply_needed_movido"], True)
        self.assertEqual((r["ok"], r["n_review"], r["n_archive"], r["n_reply_needed"],
                          r["n_reply_omitidos"]), (True, 0, 0, 0, 0))
        r = th.cmd_montar_mover(_datos(mids_reply_needed=5))
        self.assertEqual((r["ok"], r["n_reply_omitidos"]), (True, 0))

    def test_el_recibo_nombra_el_destino_real_y_es_json(self):
        """Un recibo con otra carpeta no casaría con el registro previo."""
        for carpeta, destino in (("", "Archive"), ("Guardados", "Guardados")):
            with self.subTest(carpeta):
                r = th.cmd_montar_mover(_datos(
                    mids_review=[], mids_archive=[A], destino_archive=carpeta))
                self.assertEqual(r["archivo_nativo"], not carpeta)
                literales = _literales(_script(r))
                fila = {"message_id": A, "mail_id": 125,
                        "from_folder": "Entrada", "to_folder": destino}
                inicio, = [t for t in literales if re.search(r'"estado"\s*:\s*"$', t)]
                self.assertEqual(json.loads(inicio + 'confirmado"}'),
                                 dict(fila, estado="confirmado"))
                # Sin buzón nativo, el recibo da el correo por fallido.
                fallidos = [json.loads(t) for t in literales
                            if re.search(r'"estado"\s*:\s*"fallido"\s*}$', t)]
                self.assertEqual(fallidos, [] if carpeta else
                                 [dict(fila, estado="fallido")])

    def test_lo_que_devuelve_el_script_cierra_el_lote(self):
        """Compone el retorno como lo haría AppleScript: un movimiento
        confirmado y otro sin verificar, y `cerrar-lote` tiene que admitirlo."""
        r = th.cmd_montar_mover(_datos(mids_archive=[B],
                                       instancias_mail={A: 125, B: 126}))
        s = _script(r)
        inicios = [t for t in _literales(s) if re.search(r'"estado"\s*:\s*"$', t)]
        finales = {"mail_id_destino" in x: x for x in
                   re.findall(r'^ ?set cierreFila to (.+)$', s, re.M)}
        self.assertIn("(item indiceID of recibos", s)
        for x in re.findall(r'^ ?set end of resultados to (.+)$', s, re.M):
            self.assertRegex(x, r"& ?estadoMovimiento ?& ?cierreFila ?$")
        filas = [inicios[0] + "confirmado" + _valor(finales[True], "", idDestino=900),
                 inicios[1] + "no_verificado" + _valor(finales[False], "")]
        separador, = re.findall(r'text item delimiters to ("[^"]*")', s)
        devuelto, = re.findall(r"^ ?return (.+)$", s, re.M)
        salida = _valor(devuelto, json.loads(separador), resultados=filas)
        self.assertEqual(json.loads(salida)["lote_id"], r["lote_id"])

        sid = "20261122-101500"
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.dict(os.environ, {th.ENV_BASE_ESTADO: d}):
            ruta = os.path.join(d, "session_log.jsonl")
            for mid, mail_id, destino in ((A, 125, "Revisión"), (B, 126, "Archive")):
                self.assertTrue(th.cmd_registrar(ruta, {
                    "session_id": sid, "message_id": mid, "mail_id": mail_id,
                    "from_folder": "Entrada", "to_folder": destino, "score": 6,
                    "modo_scoring": "determinista", "status": "pending",
                    "lote_id": r["lote_id"],
                    "mail_account_id": "cuenta-de-prueba"})["ok"])
            c = th.cmd_cerrar_lote(ruta, {"session_id": sid, "salida": salida})
            self.assertEqual((c["ok"], c["n_ok"], c["n_lanzados"], c["fallidos"]),
                             (True, 1, 2, [B]))
            self.assertEqual(c["resultados"][0]["mail_id_destino"], 900)
            with open(ruta, encoding="utf-8") as fh:
                self.assertEqual(len(fh.readlines()), 3)

    def test_el_valor_sospechoso_se_recorta_a_120(self):
        largo = "a" * 200 + "@example.invalid"
        r = th.cmd_montar_mover(_datos(mids_review=[largo + " x"],
                                       instancias_mail={largo + " x": 125}))
        self.assertEqual([len(s["valor"]) for s in r["sospechosos"]], [120])


class TestEscapado(unittest.TestCase):
    def test_controles_a_espacio_y_tabulador_intacto(self):
        self.assertEqual(th.applescript_quote('a\tb\r\nc\x00\u2028"\\'),
                         '"a\tb  c  \\"\\\\"')


if __name__ == "__main__":
    unittest.main()
