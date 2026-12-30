"""Instrucciones que las sesiones simuladas leyeron de dos maneras (v3.28.26).

32 sesiones ficticias, 2026-12: `gate-cuerpo` «preferente» que nadie ejecutó,
la ficha completa «reservada» que se tomó por permiso y «dejar en» una carpeta
donde el correo no estaba. Es doctrina, no mecanismo: el test fija que la
redacción ambigua no vuelva.
"""
import os
import unittest

from tests import DIR_SCRIPTS

SKILL = os.path.dirname(DIR_SCRIPTS)


def leer(*p):
    with open(os.path.join(SKILL, *p), encoding="utf-8") as f:
        return f.read()


def plano(t):
    return " ".join(t.split())


class TestTextosInstrucciones(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = leer("SKILL.md")
        cls.p = plano(cls.skill)
        i = cls.skill.index("### 4.D")
        cls.d = plano(cls.skill[i:cls.skill.index("### 4.E", i)])

    def fila(self, inicio):
        return next(l for l in self.skill.splitlines() if l.startswith(inicio))

    def test_gate_cuerpo_es_opcional_y_sigue_documentado(self):
        self.assertIn("**Opcional**: `gate-cuerpo`", self.d)
        self.assertNotIn("Vía preferente", self.d)
        self.assertIn('triage_helpers.py" gate-cuerpo <', self.d)

    def test_no_se_lee_el_cuerpo_de_los_ignorados(self):
        self.assertIn("**Remitente en `remitentes_ignorar`**: no leas su cuerpo", self.d)

    def test_una_sola_regla_de_cobertura(self):
        self.assertIn("en cada correo, evalúa todos los que tengan `activo: true`", self.p)
        self.assertIn("Evalúa **todos** los criterios activos", self.p)
        for t in (self.p, plano(leer("references", "criterios-catalogo.md"))):
            self.assertNotIn("cuando el correo lo amerita", t)
        self.assertNotIn("el resto contextual", self.p)
        self.assertNotIn("13 criterios core", self.d)

    def test_reply_needed_siempre_con_ficha_completa(self):
        ref = plano(leer("references", "interfaz-revision.md"))
        self.assertIn("Cada `REPLY_NEEDED` se muestra siempre con la ficha completa de 4.F", ref)
        self.assertNotIn("se reserva para `REPLY_NEEDED`", ref)
        self.assertIn("cada `REPLY_NEEDED` la lleva siempre", self.p)

    def test_reading_later_no_se_mueve(self):
        fila = self.fila("| **READING_LATER** |")
        self.assertIn("**No se mueve**: se queda donde está", fila)
        self.assertNotIn("carpetas.pendiente", fila)

    def test_cuerpo_no_legible_incluye_los_textos_cortos(self):
        fila = self.fila("| `[cuerpo no legible]` |")
        self.assertIn("Menos de 30 caracteres útiles", fila)
        self.assertIn("`[cuerpo no legible — HTML sin texto plano]`", fila)


if __name__ == "__main__":
    unittest.main()
