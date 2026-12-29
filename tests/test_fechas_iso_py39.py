"""Las fechas ISO habituales se leen igual en Python 3.9 que en 3.11+ (v3.28.24).

`datetime.fromisoformat` de 3.9 no admite `+0100`, `+01` ni un número de decimales
distinto de 3 o 6. El formato básico (`20261229T093005Z`) sigue sin leerse ahí. El `ts` de una corrección lo escribe el
modelo, y la corrección se descartaba sin aviso. En 3.11+ ya pasaba. Datos inventados.
"""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import tempfile
import unittest

import triage_helpers as th


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


class TestParseTs(unittest.TestCase):
    def test_formas_equivalentes(self):
        base, decimas = utc(2026, 12, 29, 9, 30, 5), utc(2026, 12, 29, 9, 30, 5, 500000)
        for texto, esperado in (
                ("2026-12-29T10:30:05+01:00", base), ("2026-12-29T10:30:05+0100", base),
                ("2026-12-29T10:30:05+01", base), ("2026-12-29 10:30:05+0100", base),
                ("2026-12-29 10:30:05 +0100", base),   # date '+%F %T %z'
                ("2026-12-29T04:00:05-0530", base),
                ("2026-12-29T09:30:05.5Z", decimas), ("2026-12-29T09:30:05,5Z", decimas),
                ("2026-12-29T09:30:05.50", decimas), ("2026-12-29T10:30:05.5+0100", decimas),
                ("2026-12-29T09:30:05.1234567Z", utc(2026, 12, 29, 9, 30, 5, 123456)),
                ("2026-12-29T10:30+0100", utc(2026, 12, 29, 9, 30)),
                ("2026-12-29", utc(2026, 12, 29))):
            with self.subTest(texto=texto):
                self.assertEqual(th._parse_ts(texto), esperado)

    def test_lo_ilegible_sigue_siendo_none(self):
        for texto in (None, 5, "", "ayer", "2026-13-29T10:00:00+0100", "2026-12-29T25:00:00.5Z",
                      "2026-12-29T10:00:00+9900", "2026-12-29T10:00:00+1", "2026-1229",
                      "2026-12-29T10:00:00+0100 ", "2026-12-29T10:00:00.5Z\n",
                      "\u0662\u0660\u0662\u0666-12-29T10:00:00+0100"):
            with self.subTest(texto=texto):
                self.assertIsNone(th._parse_ts(texto))


class TestCorrecciones(unittest.TestCase):
    def test_la_correccion_se_aprende(self):
        hace_poco = (datetime.now(timezone.utc) - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S")
        for sufijo in ("+01:00", "+0100", ".5Z", ".123456789+01"):   # el primero es el control
            with self.subTest(sufijo=sufijo), tempfile.TemporaryDirectory() as tmp:
                ruta = os.path.join(tmp, "correcciones.jsonl")
                linea = json.dumps({"ts": hace_poco + sufijo, "from": "p@example.invalid",
                                    "subject": "Taller", "tier_asignado": "ARCHIVE",
                                    "tier_corregido": "REVIEW"}) + "\n"
                Path(ruta).write_text(linea * 6, encoding="utf-8")
                self.assertEqual(th.cmd_ajustes(ruta)["correcciones_usadas"], 6)


if __name__ == "__main__":
    unittest.main()
