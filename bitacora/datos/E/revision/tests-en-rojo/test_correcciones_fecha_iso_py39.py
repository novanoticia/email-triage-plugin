"""Una corrección con huso `+0100` o décimas de segundo cuenta también en Python 3.9.

Test en rojo: falla en 843a57e (v3.28.23) solo con Python 3.9 o 3.10; con 3.11 o posterior pasa. Datos inventados.
Uso, desde la raíz del repositorio: python test_correcciones_fecha_iso_py39.py
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
from datetime import datetime, timedelta, timezone  # noqa: E402
import triage_helpers as th  # noqa: E402


class TestFechaCorreccion(unittest.TestCase):
    def test_se_aprende_igual(self):
        """El `ts` lo escribe el modelo («ISO8601», sin más detalle)."""
        hace_poco = (datetime.now(timezone.utc) - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S")
        for sufijo in ("+01:00", "+0100", ".5Z"):   # el primero es el control
            with self.subTest(sufijo=sufijo), tempfile.TemporaryDirectory() as tmp:
                ruta = os.path.join(tmp, "correcciones.jsonl")
                linea = json.dumps({"ts": hace_poco + sufijo, "from": "p@example.invalid",
                                    "subject": "Taller", "tier_asignado": "ARCHIVE",
                                    "tier_corregido": "REVIEW"}) + "\n"
                Path(ruta).write_text(linea * 6, encoding="utf-8")
                self.assertEqual(th.cmd_ajustes(ruta)["correcciones_usadas"], 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
