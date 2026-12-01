"""Con bloques, los cuerpos se leen bloque a bloque (v3.28.22).

Prueba real 2026-11-29: con `scoring.bloques: true`, el PASO 1 leyó los 401
cuerpos de una vez y el modelo los evaluó todos antes de puntuar el primer
bloque. Ahora el PASO 1 lee solo metadatos y los cuerpos de cada bloque se
piden después de puntuar el anterior. Es doctrina más un aviso del lector,
no un freno: este test vigila que la regla siga en su sitio y que el aviso
que cita exista en el código (deriva doc<->código). Sin red.
"""
import os
import unittest

from tests import DIR_SCRIPTS
import triage_helpers as th

SKILL_DIR = os.path.normpath(os.path.join(DIR_SCRIPTS, ".."))


def _leer(*partes):
    with open(os.path.join(SKILL_DIR, *partes), encoding="utf-8") as f:
        return " ".join(f.read().split())


class TestLecturaPorBloques(unittest.TestCase):
    def test_paso_1_lee_solo_metadatos_con_bloques(self):
        skill = _leer("SKILL.md")
        paso = skill[skill.index("## PASO 1 — Conectar"):skill.index("## PASO 1.B")]
        self.assertIn("Con `scoring.bloques: true`, aquí solo los metadatos", paso)
        self.assertIn("lee los cuerpos de cada bloque solo después de puntuar el "
                      "anterior", skill)

    def test_la_referencia_ordena_la_lectura(self):
        ref = _leer("references", "evaluacion-bloques.md")
        for trozo in ("lee **solo los metadatos**, sin cuerpos",
                      "Lee los cuerpos **solo de los correos del bloque 1**",
                      "Solo entonces lee los cuerpos del bloque 2",
                      "`aviso_bloques`"):
            self.assertIn(trozo, ref)
        self.assertIn("pide solo los cuerpos del bloque en curso",
                      _leer("references", "paso-1-doctrina-ejecucion.md"))
        # Revisión Codex, PR #242: el protocolo de proveedores, que el PASO 1
        # manda leer, tampoco puede pedir los cuerpos en ese paso.
        self.assertIn("Con `scoring.bloques: true`, esta etapa no va en el PASO 1",
                      _leer("references", "paso-1-proveedores.md"))

    def test_el_plan_y_el_lector_lo_dicen(self):
        plan = th.cmd_planificar_bloques({"ids": ["a", "b", "c"]},
                                         {"scoring": {"bloques": True}})
        self.assertIn("lee los cuerpos solo del bloque 1", plan["siguiente"])
        self.assertIn('"aviso_bloques"', _leer("scripts", "leer_mailapp.py"))


if __name__ == "__main__":
    unittest.main()
