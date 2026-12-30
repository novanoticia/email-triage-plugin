"""`scripts/correos_v2.py`: la huella de `ESPERADOS` una vez aceptado.

Mientras `ESPERADOS` es una propuesta el módulo no lleva huella y aquí solo se
comprueba que no está a medias. Cuando el mantenedor lo acepta, el módulo trae
`HUELLA_ESPERADOS`, `ACEPTADO`, `REPASO` y `RATIFICADOS`, y la huella tiene que
ser la de `ESPERADOS`: si alguien cambia un nivel sin que el mantenedor lo
decida y se regenere el módulo, falla. No fija ningún nivel concreto. Sin red.

Decisión del mantenedor (29 y 30-12-2026): la segunda cifra de acierto, la de
`ids_firmes()`, deja fuera también los correos cambiados en el repaso y los
que él ratificó, porque le ayudó a decidirlos uno de los modelos que se miden.
"""
import hashlib
import json
import os
import re
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(_RAIZ, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(_RAIZ, "scripts"))

from tests import DIR_SCRIPTS  # noqa: E402,F401  (pone la skill en sys.path)
import correos_v2 as cv  # noqa: E402

DE_LA_ACEPTACION = ("HUELLA_ESPERADOS", "ACEPTADO", "REPASO", "RATIFICADOS")
ACEPTADO = hasattr(cv, "HUELLA_ESPERADOS")


def huella(esperados):
    """sha256 de `ESPERADOS` escrito como JSON compacto y en ASCII."""
    texto = json.dumps([[nivel, letras] for nivel, letras in esperados], separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


class TestEstado(unittest.TestCase):
    def test_o_esta_todo_lo_de_la_aceptacion_o_no_esta_nada(self):
        presentes = [nombre for nombre in DE_LA_ACEPTACION if hasattr(cv, nombre)]
        self.assertIn(presentes, ([], list(DE_LA_ACEPTACION)))

    def test_la_huella_no_depende_del_orden_de_calculo(self):
        """La receta es estable: dos cálculos dan lo mismo y un cambio de nivel la cambia."""
        esperados = list(cv.ESPERADOS)
        self.assertEqual(huella(esperados), huella(tuple(esperados)))
        nivel, letras = esperados[0]
        otro = "ARCHIVE" if nivel != "ARCHIVE" else "REVIEW"
        self.assertNotEqual(huella([(otro, letras)] + esperados[1:]), huella(esperados))


@unittest.skipUnless(ACEPTADO, "ESPERADOS es todavía una propuesta: no hay huella que comprobar")
class TestHuella(unittest.TestCase):
    def test_la_huella_es_la_de_esperados(self):
        self.assertRegex(cv.HUELLA_ESPERADOS, r"^[0-9a-f]{64}$")
        self.assertEqual(cv.HUELLA_ESPERADOS, huella(cv.ESPERADOS))

    def test_la_fecha_de_aceptacion_es_una_fecha(self):
        self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}$", cv.ACEPTADO), cv.ACEPTADO)
        self.assertIn(cv.ACEPTADO, cv.__doc__)

    def test_repaso_son_ids_del_banco(self):
        self.assertIsInstance(cv.REPASO, frozenset)
        self.assertLessEqual(set(cv.REPASO), set(range(1, len(cv.CORREOS) + 1)))

    def test_los_ratificados_son_ids_del_banco_que_no_cambiaron(self):
        self.assertIsInstance(cv.RATIFICADOS, frozenset)
        self.assertLessEqual(set(cv.RATIFICADOS), set(range(1, len(cv.CORREOS) + 1)))
        self.assertFalse(set(cv.RATIFICADOS) & set(cv.REPASO))

    def test_los_firmes_no_llevan_nada_del_repaso(self):
        fuera = (set(cv.DISCUTIDOS) | set(cv.SIN_DECIDIR) | set(cv.CUADERNILLO)
                 | set(cv.REPASO) | set(cv.RATIFICADOS))
        self.assertEqual(set(cv.ids_firmes()), set(range(1, len(cv.CORREOS) + 1)) - fuera)
        self.assertTrue(cv.REPASO)
        for reserva in (True, False):
            self.assertFalse(set(cv.ids_firmes(reserva=reserva)) & fuera)

    def test_no_queda_ninguno_sin_decidir(self):
        self.assertFalse(cv.SIN_DECIDIR)


if __name__ == "__main__":
    unittest.main()
