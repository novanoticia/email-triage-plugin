"""Filtro de privacidad hacia las capas externas (v3.28.21).

Prueba real 2026-11-29: antes de enviar a OpenAI, el modelo apartó con un
script propio 9 de 99 correos que llevaban el nombre o la dirección de la
persona. Ahora lo hace el plugin: `filtros.no_enviar_a_externos` (opt-in)
impide que salga un correo con uno de los términos o, con `datos_bancarios`,
un IBAN o una tarjeta válidos. Correos y datos ficticios; transporte simulado.
"""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from tests import DIR_SCRIPTS
from tests.test_jev import lote, respuesta
from tests.test_evaluadores import sobre, CLAVE
import clasificadores as nc
import evaluadores as ev
import jev as j
import triage_helpers as th

ACTIVO = {"activo": True, "acepta_envio_datos": True}
NOMBRE = "Lucía Ferrándiz Olmo"   # ficticio
IBAN = "ES91 2100 0418 4502 0005 1332"   # ejemplo público de formato
TARJETA = "4111 1111 1111 1111"          # número de prueba (Luhn)


def con_filtro(cfg, terminos=(), bancarios=False):
    c = copy.deepcopy(cfg)
    c.setdefault("filtros", {})["no_enviar_a_externos"] = {
        "terminos": list(terminos), "datos_bancarios": bancarios}
    return c


def lote_mixto():
    """Dos correos: el 1 lleva el nombre ficticio; el 2, no."""
    p, cfg = lote(2)
    otro = j.preparar({"perfil_minimo": p["perfil_minimo"], "emails": [{
        "id": "1", "asunto": "Inscripción al taller ficticio",
        "remitente": "ana@example.invalid",
        "cuerpo": "Hola Lucia Ferrandiz Olmo, quiero inscribirme al taller del "
                  "sábado. ¿Podéis confirmar si quedan plazas disponibles?"}]})
    for clave in ("estado", "huella", "s0"):
        p["emails"][0][clave] = otro["emails"][0][clave]
    return p, cfg


class TestFormaYCoincidencia(unittest.TestCase):
    def test_sin_clave_no_filtra(self):
        for data in ({}, {"filtros": None}, {"filtros": {}},
                     {"filtros": {"no_enviar_a_externos": None}}):
            self.assertEqual(th.privacidad_externos(data), ((), False))

    def test_forma_invalida_falla_cerrado(self):
        for valor in ("Lucía", ["Lucía"], {"terminos": "Lucía"},
                      {"terminos": ["ab"]}, {"terminos": [3]},
                      {"terminos": ["x" * 201]}, {"terminos": ["abc"] * 201},
                      {"datos_bancarios": "si"}, {"otra": 1}):
            with self.subTest(valor=valor):
                self.assertIsNone(th.privacidad_externos(
                    {"filtros": {"no_enviar_a_externos": valor}}))
        self.assertIsNone(th.privacidad_externos({"filtros": "x"}))

    def test_normaliza_y_descarta_vacios(self):
        r = th.privacidad_externos({"filtros": {"no_enviar_a_externos": {
            "terminos": ["", "  ", NOMBRE, "lucía  FERRÁNDIZ olmo"]}}})
        self.assertEqual(r, (("lucia ferrandiz olmo",), False))

    def test_palabra_completa_sin_tildes_ni_mayusculas(self):
        t = ("lucia",)
        self.assertTrue(th.contiene_dato_privado(["Hola LUCÍA,"], t, False))
        self.assertTrue(th.contiene_dato_privado(["Lucía:\nte escribo"], t, False))
        self.assertFalse(th.contiene_dato_privado(["Lucianas del barrio"], t, False))
        # El asunto saneado conserva invisibles (Cf): no parten el término.
        for invisible in ("​", "­", "⁠"):
            self.assertTrue(th.contiene_dato_privado(["Para Lu" + invisible + "cía"], t, False))
        d = th.privacidad_externos({"filtros": {"no_enviar_a_externos": {
            "terminos": ["persona@example.invalid"]}}})[0]
        self.assertTrue(th.contiene_dato_privado(
            ["Para: persona@example.invalid."], d, False))

    def test_iban_y_tarjeta_solo_con_datos_bancarios(self):
        for texto in (IBAN, IBAN.replace(" ", ""), "iban " + IBAN.lower() + ".",
                      "DE89 3704 0044 0532 0130 00", "Tarjeta " + TARJETA,
                      TARJETA.replace(" ", "-")):
            with self.subTest(texto=texto):
                self.assertTrue(th.contiene_dato_privado([texto], (), True))
                self.assertFalse(th.contiene_dato_privado([texto], (), False))
        # Revisión Codex, PR #241: una caducidad o una referencia pegadas a
        # la tarjeta no la ocultan.
        for texto in ("Tarjeta " + TARJETA + " 12/30", "caduca 12/30 " + TARJETA,
                      "2030 " + TARJETA + " 99", TARJETA.replace(" ", "") + " 12/30"):
            with self.subTest(texto=texto):
                self.assertTrue(th.contiene_dato_privado([texto], (), True))
        # Revisión Codex, PR #241: partidos entre líneas, con tabulador o con
        # espacio duro tampoco se escapan.
        for texto in ("Tarjeta 4111 1111\n1111 1111", "IBAN ES91 2100\n0418 4502 0005 1332",
                      "4111 1111 1111 1111", "ES91\t2100 0418 4502 0005 1332",
                      "4111\u200b1111 1111 1111", "ES91 2100\u200b0418 4502 0005 1332"):
            with self.subTest(texto=texto):
                self.assertTrue(th.contiene_dato_privado([texto], (), True))
        # Revisión Codex, PR #241: países fuera de SEPA (registro SWIFT completo).
        self.assertEqual(len(th._IBAN_LARGO), 89)
        for texto in ("TR330006100519786457841326", "TR33 0006 1005 1978 6457 8413 26",
                      "BR1800360305000010009795493C1", "SA0380000000608010167519"):
            with self.subTest(texto=texto):
                self.assertTrue(th.contiene_dato_privado([texto], (), True))
        self.assertFalse(th.contiene_dato_privado(["TR330006100519786457841327"], (), True))
        # Dígito de control o Luhn erróneos, o enmascarados: no cuentan.
        for texto in ("ES91 2100 0418 4502 0005 1333", "4111 1111 1111 1112",
                      "ES** **** **** **** **** 1332", "Pedido 1234567890123",
                      "Llama al 958 123 456"):
            with self.subTest(texto=texto):
                self.assertFalse(th.contiene_dato_privado([texto], (), True))


class TestClasificadores(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"TYPESAFE_API_KEY": "clave-ficticia"})
        env.start()
        self.addCleanup(env.stop)

    def test_el_correo_con_el_termino_no_sale(self):
        p, cfg = lote_mixto()
        t = Mock(side_effect=respuesta)
        r = j.comparar(p, con_filtro(cfg, [NOMBRE]), ACTIVO, t)
        self.assertTrue(r["ok"], r)
        self.assertEqual(t.call_count, 1)
        enviado = json.dumps(t.call_args[0][0], ensure_ascii=False)
        self.assertNotIn("Ferrandiz", enviado)
        filas = {f["id"]: f for f in r["resultados"]}
        self.assertEqual(filas["1"]["motivo"], "privacidad_no_enviado")
        self.assertTrue(filas["1"]["usar_principal"])
        self.assertNotIn("propuesta", filas["1"])
        self.assertEqual(filas["2"]["motivo"], "solo_comparacion")
        self.assertEqual(r["privacidad"],
                         {"terminos": 1, "datos_bancarios": False, "excluidos": 1})
        self.assertNotIn("ferr", json.dumps(r, ensure_ascii=False).casefold())

    def test_sin_filtro_la_salida_no_cambia(self):
        p, cfg = lote_mixto()
        sin = j.comparar(copy.deepcopy(p), cfg, ACTIVO, respuesta)
        vacio = j.comparar(copy.deepcopy(p), con_filtro(cfg), ACTIVO, respuesta)
        self.assertNotIn("privacidad", sin)
        for r in (sin, vacio):
            for f in r["resultados"]:
                f.pop("duracion_segundos")
        self.assertEqual(sin, vacio)

    def test_filtro_invalido_no_envia_nada(self):
        p, cfg = lote_mixto()
        t = Mock(side_effect=respuesta)
        c = con_filtro(cfg, ["ab"])
        r = j.comparar(p, c, ACTIVO, t)
        self.assertFalse(r["ok"])
        self.assertEqual(r["motivo"], "privacidad_invalida")
        t.assert_not_called()


    def test_perfil_con_dato_privado_detiene_el_lote(self):
        # Revisión de seguridad, PR #241: el perfil mínimo viaja en cada
        # petición, así que un término o un IBAN en él no puede salir.
        for perfil, filtro in (("Perfil de " + NOMBRE + ", que coordina talleres.", [NOMBRE]),
                               ("Cobro en " + IBAN + "; coordino talleres.", [])):
            with self.subTest(perfil=perfil):
                p, cfg = lote_mixto()
                p = j.preparar({"perfil_minimo": perfil, "emails": [{
                    "id": "1", "asunto": "Taller", "remitente": "ana@example.invalid",
                    "cuerpo": "Quiero inscribirme al taller del sábado por la mañana."}]})
                t = Mock(side_effect=respuesta)
                r = j.comparar(p, con_filtro(cfg, filtro, True), ACTIVO, t)
                self.assertFalse(r["ok"])
                self.assertEqual(r["motivo"], "privacidad_perfil")
                t.assert_not_called()
                self.assertNotIn("1332", json.dumps(r))


class TestEvaluadoresLLM(unittest.TestCase):
    def test_el_correo_con_el_termino_no_sale(self):
        p, cfg = lote_mixto()
        t = Mock(return_value=sobre("openai", cfg, ident="2"))
        capa = dict(ACTIVO, proveedor="openai")
        with patch.dict(os.environ, {"OPENAI_API_KEY": CLAVE}):
            r = ev.procesar(p, con_filtro(cfg, [NOMBRE]), capa, t, "comparar")
        self.assertTrue(r["ok"], r)
        self.assertEqual(t.call_count, 1)
        self.assertNotIn("Ferrandiz", json.dumps(t.call_args[0][0], ensure_ascii=False))
        self.assertEqual(r["resultados"][0]["motivo"], "privacidad_no_enviado")
        self.assertEqual(r["privacidad"]["excluidos"], 1)

    def test_perfil_con_dato_privado_detiene_el_lote(self):
        p, cfg = lote_mixto()
        p["perfil_minimo"] = "Perfil de " + NOMBRE + "."
        t = Mock(return_value=sobre("openai", cfg, ident="2"))
        with patch.dict(os.environ, {"OPENAI_API_KEY": CLAVE}):
            r = ev.procesar(p, con_filtro(cfg, [NOMBRE]), dict(ACTIVO, proveedor="openai"),
                            t, "comparar")
        self.assertFalse(r["ok"])
        self.assertEqual(r["motivo"], "privacidad_perfil")
        t.assert_not_called()


class TestConfigDeLaBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        env = patch.dict(os.environ, {"EMAIL_TRIAGE_HOME": tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def escribir_base(self, texto):
        (self.base / "config.yaml").write_text(texto, encoding="utf-8")

    def test_sin_base_no_cambia(self):
        cfg = {"filtros": {}}
        self.assertIs(nc.privacidad_de_base(cfg), cfg)

    def test_una_copia_no_puede_quitar_terminos_de_la_base(self):
        self.escribir_base(json.dumps(con_filtro({}, [NOMBRE], True)))
        cfg = nc.privacidad_de_base(con_filtro({"otra": 1}, ["Otro Término"]))
        self.assertEqual(cfg["otra"], 1)
        self.assertEqual(th.privacidad_externos(cfg),
                         (("otro termino", "lucia ferrandiz olmo"), True))
        self.assertEqual(th.privacidad_externos(nc.privacidad_de_base({})),
                         (("lucia ferrandiz olmo",), True))

    def test_base_ilegible_o_mal_formada_detiene(self):
        for texto in ("filtros: [", "- lista", json.dumps(con_filtro({}, ["ab"]))):
            with self.subTest(texto=texto):
                self.escribir_base(texto)
                with self.assertRaisesRegex(nc.ErrorCapaDisco, "privacidad_base_invalida"):
                    nc.privacidad_de_base({})
        with self.assertRaisesRegex(nc.ErrorCapaDisco, "privacidad_invalida"):
            nc.privacidad_de_base(con_filtro({}, ["ab"]))

    def test_cli_aplica_la_base_aunque_config_sea_otra_copia(self):
        p, cfg = lote_mixto()
        (self.base / "config-evaluadores.yaml").write_text(json.dumps(ACTIVO))
        self.escribir_base(json.dumps(con_filtro(cfg, [NOMBRE])))
        copia = self.base / "copia.yaml"
        copia.write_text(json.dumps(cfg))
        script = str(Path(DIR_SCRIPTS) / "evaluadores.py")
        env = dict(os.environ, EMAIL_TRIAGE_HOME=str(self.base), OPENAI_API_KEY="")
        r = subprocess.run([sys.executable, script, "comparar", "--config", str(copia)],
                           input=json.dumps(p), text=True, capture_output=True, env=env)
        out = json.loads(r.stdout)
        motivos = {f["id"]: f["motivo"] for f in out["resultados"]}
        self.assertEqual(motivos, {"1": "privacidad_no_enviado",
                                   "2": "credencial_ausente_o_invalida"})
        self.assertEqual(out["llamadas"], 0)
        self.assertNotIn("Traceback", r.stderr)


class TestValidarConfig(unittest.TestCase):
    def test_solo_recuentos_y_aviso_si_no_vale(self):
        _, info = th._avisos_config_usuario(con_filtro({}, [NOMBRE], True))
        self.assertEqual(info["no_enviar_a_externos"],
                         {"terminos": 1, "datos_bancarios": True})
        self.assertNotIn("ferr", json.dumps(info, ensure_ascii=False).casefold())
        avisos, info = th._avisos_config_usuario(con_filtro({}, ["ab"]))
        self.assertTrue(any("no_enviar_a_externos" in a for a in avisos), avisos)
        self.assertNotIn("no_enviar_a_externos", info)


if __name__ == "__main__":
    unittest.main()
