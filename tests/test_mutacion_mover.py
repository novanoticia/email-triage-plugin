"""Huecos que encontró la mutación en `montar-mover` y `applescript_quote`.

Solo se mira el texto del script; no se ejecuta ni se mueve ningún correo.
"""
import json
import re
import unittest

from tests import DIR_SCRIPTS  # noqa: F401  (pone scripts/ en sys.path)
import triage_helpers as th

A, B = "a@example.invalid", "b@example.invalid"


def _datos(**mas):
    d = {"cuenta": "Trabajo", "origen": "Entrada", "destino_review": "Revisión",
         "mids_review": [A], "instancias_mail": {A: 125},
         "mail_account_id": "cuenta-de-prueba"}
    d.update(mas)
    return d


class TestMontarMover(unittest.TestCase):
    def test_identificador_de_cuenta_invalido_no_da_script(self):
        for malo in ("", "  ", 5, ["x"]):
            with self.subTest(malo):
                r = th.cmd_montar_mover(_datos(mail_account_id=malo))
                self.assertIs(r["ok"], False)
                self.assertNotIn("script", r)
                self.assertIn("mail_account_id", r["error"])

    def test_el_script_comprueba_la_cuenta_y_empieza_el_recibo_vacio(self):
        s = th.cmd_montar_mover(_datos())["script"]
        self.assertIn("if id of acct is not identificadorCuenta then error", s)
        self.assertEqual(s.count("set resultados to {}\n"), 1)
        self.assertLess(s.index("if id of acct is not identificadorCuenta"),
                        s.index("move candidato to"))
        self.assertLess(s.index("set resultados to {}\n"),
                        s.index("move candidato to"))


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
                literales = [json.loads(t) for t in
                             re.findall(r'"(?:[^"\\\n]|\\.)*"', r["script"])]
                fila = {"message_id": A, "mail_id": 125,
                        "from_folder": "Entrada", "to_folder": destino}
                inicio, = [t for t in literales if t.endswith(',"estado":"')]
                self.assertEqual(json.loads(inicio + 'confirmado"}'),
                                 dict(fila, estado="confirmado"))
                cabecera, = [t for t in literales if t.endswith(',"resultados":[')]
                self.assertEqual(json.loads(cabecera + "]}"), {
                    "lote_id": r["lote_id"], "resultados": [],
                    "mail_account_id": "cuenta-de-prueba"})
                # Sin buzón nativo, el recibo da el correo por fallido.
                fallidos = [json.loads(t) for t in literales if t.endswith('"fallido"}')]
                self.assertEqual(fallidos, [] if carpeta else
                                 [dict(fila, estado="fallido")])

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
