"""`datos_bancarios` retiene un IBAN o una tarjeta aunque cambie el separador o el ancho.

Test en rojo: falla en 843a57e (v3.28.23). Datos inventados.
Uso, desde la raíz del repositorio: python test_privacidad_bancaria_separadores.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import clasificadores as nc  # noqa: E402
import leer_mailapp as lm  # noqa: E402


IBAN, TARJETA = "ES91 2100 0418 4502 0005 1332", "4111 1111 1111 1111"
TEXTO = "Nota de un taller ficticio del martes, con los datos que pediste: "


def retenido(asunto, cuerpo):
    """El camino real: lector, `preparar` y el filtro previo al envío."""
    limpio = lm._saneado([1, "a@example.invalid", "ana@example.invalid", asunto,
                          "2026-12-29", "cuerpo", cuerpo], 1500)
    estado = nc.preparar({"perfil_minimo": "Perfil ficticio.", "emails": [
        {"id": "1", "asunto": limpio["asunto"], "remitente": limpio["remitente"],
         "cuerpo": limpio["texto"]}]})["emails"][0]["estado"]
    return nc.privado(estado, ((), True))


class TestSeparadores(unittest.TestCase):
    def test_se_retiene_con_cualquier_separador_habitual(self):
        for sep in (" ", "-", "\u2010", "\u2011", "\u2013", "\u2014", ".", " - "):
            for nombre, dato in (("IBAN", IBAN), ("tarjeta", TARJETA)):
                with self.subTest(separador=ascii(sep), dato=nombre):
                    d = dato.replace(" ", sep)
                    self.assertTrue(retenido("Datos", TEXTO + d), "cuerpo")
                    self.assertTrue(retenido("Pago " + d, TEXTO), "asunto")

    def test_se_retiene_en_ancho_completo(self):
        ancho = "".join(chr(ord(c) + 0xFEE0) if c.isalnum() else c for c in IBAN)
        self.assertTrue(retenido("Datos", TEXTO + ancho))

    def test_control_los_numeros_corrientes_no_se_retienen(self):
        """Ya pasa hoy: vigila que el arreglo no retenga de más."""
        for dato in ("29.12.2026 a las 10.30", "1.234.567,89 euros", "192.0.2.15", "2024-2026",
                     IBAN[:-1] + "3", TARJETA[:-1] + "2"):
            with self.subTest(dato=dato):
                self.assertFalse(retenido("Datos", TEXTO + dato))


if __name__ == "__main__":
    unittest.main(verbosity=2)
