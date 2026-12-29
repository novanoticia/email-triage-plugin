"""Huecos que encontró la mutación en `scoring`: frenos y formas raras del
config o del payload que se podían quitar sin que fallara nada."""
import unittest

from tests import DIR_SCRIPTS  # noqa: F401  (pone scripts/ en sys.path)
import triage_helpers as th

LISTA = "lista@example.invalid"


def _cfg(**mas):
    crit = lambda **k: {"eje": "valor_decisional", "si": 9, "no": 0, **k}
    return {"criterios_epistemicos": {"a": crit(core=True), "b": crit()},
            "hard_rules": {"sender_bulk_penalizacion": -4, "otra": -4},
            "tiers": {"reply_needed": 8, "review": 4, "reading_later": 0}, **mas}


def _puntua(cfg=None, **payload):
    return th.cmd_scoring({"verdicts": {"a": "no", "b": "no"}, **payload}, cfg or _cfg())


class TestTier(unittest.TestCase):
    def test_el_tope_por_inyeccion_solo_baja(self):
        r = _puntua(extra_points=-5, tier_maximo="REVIEW")
        self.assertEqual(r["tier"], "ARCHIVE")
        r = _puntua(forzar_reply_needed=True, tier_maximo="REVIEW")
        self.assertEqual(r["tier"], "REVIEW")

    def test_cap_sin_accion_se_puede_apagar(self):
        si = {"a": "si", "b": "no"}
        r = _puntua(verdicts=si)
        self.assertEqual((r["tier"], "cap_aplicado" in r), ("REVIEW", True))
        r = _puntua(_cfg(scoring={"cap_reply_needed_sin_accion": False}), verdicts=si)
        self.assertEqual((r["tier"], "cap_aplicado" in r), ("REPLY_NEEDED", False))

    def test_el_suelo_solo_consta_si_sube_el_tier(self):
        cfg = _cfg(filtros={"suelo_prioritarios": "REVIEW"})
        self.assertIn("suelo_aplicado", _puntua(cfg, prioritario=True))
        r = _puntua(cfg, prioritario=True, extra_points=5)
        self.assertEqual(r["tier"], "REVIEW")
        self.assertNotIn("suelo_aplicado", r)


class TestHardRules(unittest.TestCase):
    def _puntos(self, regla="sender_bulk_penalizacion", cfg=None, **payload):
        r = _puntua(cfg, hard_rules=[regla], **payload)
        return [(h["puntos"], "nota" in h) for h in r["hard_rules"]]

    def test_solo_se_atenua_el_remitente_masivo(self):
        self.assertEqual(self._puntos(), [(-4, False)])
        self.assertEqual(self._puntos(remitente_en_historial=True), [(-1, True)])
        self.assertEqual(self._puntos("otra", remitente_en_historial=True), [(-4, False)])

    def test_un_conteo_cero_no_gradua(self):
        self.assertEqual(self._puntos(remitente_conteo_historial=0), [(-4, False)])
        self.assertEqual(self._puntos(remitente_en_historial=True,
                                      remitente_conteo_historial=0), [(-1, True)])

    def test_tope_de_atenuacion(self):
        for tope, puntos in ((0, 0), (True, -1), ("x", -1)):
            with self.subTest(tope):
                cfg = _cfg(scoring={"sender_bulk_atenuado_a": tope})
                self.assertEqual(self._puntos(cfg=cfg, remitente_en_historial=True),
                                 [(puntos, True)])
        cfg = _cfg(scoring={"sender_bulk_atenuado_a": 0},
                   hard_rules={"sender_bulk_penalizacion": -1})
        self.assertEqual(self._puntos(cfg=cfg, remitente_en_historial=True), [(0, True)])

    def test_un_booleano_no_suma_puntos(self):
        r = _puntua(_cfg(hard_rules={"x": True}), hard_rules=["x", "y"], extra_points=True)
        self.assertEqual(r["score"], 0)
        motivos = {i.get("hard_rule", i.get("campo")): i["motivo"] for i in r["ignorados"]}
        self.assertCountEqual(motivos, ["x", "y", "extra_points"])
        self.assertIn("no definida", motivos["y"])

    def test_remitente_exento_sin_hard_rules(self):
        cfg = _cfg(filtros={"remitentes_sin_penalizacion_masiva": [LISTA]})
        self.assertIs(_puntua(cfg, remitente=LISTA)["sender_bulk_exento"], True)


class TestFormasRaras(unittest.TestCase):
    def test_secciones_vacias_equivalen_a_ausentes(self):
        vacio = dict.fromkeys(("criterios_epistemicos", "scoring", "tiers", "hard_rules"))
        payload = dict.fromkeys(("verdicts", "extra_points", "hard_rules"))
        self.assertEqual(th.cmd_scoring(payload, vacio), th.cmd_scoring({}, {}))

    def test_criterio_sin_eje_o_vacio_no_revienta(self):
        cfg = _cfg(scoring={"contrato_p2": True})
        cfg["criterios_epistemicos"].update(sin_eje={"si": 3}, nulo=None)
        r = _puntua(cfg, verdicts={"a": "si", "b": "no", "sin_eje": "si", "nulo": "si"})
        self.assertEqual(r["score"], 9)
        self.assertCountEqual([i["criterio"] for i in r["ignorados"]], ["sin_eje", "nulo"])
        self.assertEqual(r["cobertura"]["core_total"], 1)
        r = th.cmd_scoring({}, _cfg(criterios_epistemicos=["a"],
                                    scoring={"contrato_p2": True}))
        self.assertEqual(r["cobertura"]["core_total"], 0)

    def test_un_rango_que_no_son_dos_numeros_no_recorta(self):
        for rango in ([0, 5, 10], [0, "5"], [False, 5], [0]):
            with self.subTest(rango):
                r = _puntua(_cfg(scoring={"ejes": {"valor_decisional": rango}}),
                            verdicts={"a": "si", "b": "no"})
                self.assertEqual(r["score"], 9)
                self.assertEqual(r["ignorados"][0]["eje"], "valor_decisional")


class TestCobertura(unittest.TestCase):
    def test_solo_la_capa_veloz_limita_a_los_core(self):
        for veloz, faltan in (({"solo_criterios_core": True}, []),
                              ({"solo_criterios_core": False}, ["b"]), ({}, ["b"])):
            with self.subTest(veloz):
                r = _puntua(_cfg(comportamiento_veloz=veloz), verdicts={"a": "si"})
                self.assertEqual(r.get("criterios_sin_evaluar", []), faltan)

    def test_p2_no_toma_un_veredicto_invalido_por_no_evaluado(self):
        cfg = _cfg(scoring={"contrato_p2": True})
        r = _puntua(cfg, verdicts={"a": "quizá", "b": "no_aplica"},
                    motivos_no_evaluado={"b": "  "})
        self.assertEqual([i["criterio"] for i in r["ignorados"]], ["a"])
        self.assertEqual(r["no_evaluados"],
                         [{"criterio": "b", "estado": "no_aplica", "motivo": None}])
        self.assertEqual(r["criterios_sin_evaluar"], ["a"])
        cfg["criterios_epistemicos"]["b"]["no_aplica"] = 2    # opción propia
        r = _puntua(cfg, verdicts={"a": "no", "b": "no_aplica"})
        self.assertEqual((r["score"], r["no_evaluados"]), (2, []))

    def test_secciones_nulas_valen_como_vacias(self):
        r = _puntua(_cfg(hard_rules=None), verdicts=None)
        self.assertEqual((r["modo"], r["ignorados"]), ("determinista", []))
        r = _puntua(_cfg(hard_rules=None), hard_rules=["otra"])
        self.assertEqual([i["hard_rule"] for i in r["ignorados"]], ["otra"])
        r = _puntua(_cfg(criterios_epistemicos=None))
        self.assertCountEqual([i["criterio"] for i in r["ignorados"]], ["a", "b"])

    def test_p2_causas_de_incertidumbre(self):
        cfg = _cfg(scoring={"contrato_p2": True})
        r = _puntua(cfg, causas_incertidumbre="abc")
        self.assertEqual((r["confianza"]["causas"], len(r["ignorados"])), ([], 1))
        r = _puntua(cfg, causas_incertidumbre=["cuerpo_no_legible", 5],
                    etiqueta_cuerpo="[cuerpo no legible]")
        self.assertEqual(r["confianza"]["causas"], ["cuerpo_no_legible"])

    def test_un_eco_sin_final_no_verifica_ni_acusa(self):
        texto = {"inicio": "a b c", "fin": "x y z"}
        for ancla, eco in ((texto, {"inicio": "a b c"}), ({"inicio": "a b c"}, texto)):
            r = _puntua(ancla_extracto=ancla, eco_lectura=eco)
            self.assertNotIn("lectura_recortada", r)
            self.assertNotIn("lectura_verificada", r)
            self.assertEqual(r["ignorados"][0]["campo"], "eco_lectura")


if __name__ == "__main__":
    unittest.main()
