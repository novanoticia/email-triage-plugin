"""Si el bloqueo falla justo cuando `compactar` rota el diario, `registrar` no puede decir `ok` y perder la fila.

Caso DUDOSO, no confirmado: falla en 843a57e (v3.28.23). La rotación es real; el fallo del bloqueo se simula. Datos inventados.
Uso, desde la raíz del repositorio: python dudoso_registro_rotado_sin_bloqueo.py
"""
import errno
import fcntl
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path.cwd() / "plugins/email-triage/skills/email-triage/scripts"))
import triage_helpers as th  # noqa: E402


class TestRotadoSinBloqueo(unittest.TestCase):
    def test_ok_significa_que_esta_en_el_diario(self):
        flock = fcntl.flock
        with tempfile.TemporaryDirectory() as tmp:
            ruta = os.path.join(tmp, "session_log.jsonl")
            for i in range(5):
                self.assertTrue(th.cmd_registrar(ruta, {"previa": i})["ok"])
            rotado = []

            def falla_una_vez(fd, op):
                if op == fcntl.LOCK_EX and not rotado:
                    rotado.append(True)
                    self.assertTrue(th.cmd_compactar(ruta, max_lineas=2)["cambio"])
                    raise OSError(errno.ENOLCK, "fallo simulado")
                return flock(fd, op)

            with mock.patch.object(fcntl, "flock", falla_una_vez):
                out = th.cmd_registrar(ruta, {"nota": "nueva"})
            self.assertTrue(rotado)
            filas = [json.loads(x) for x in Path(ruta).read_text(encoding="utf-8").splitlines()]
            self.assertEqual(out["ok"], any(f.get("nota") == "nueva" for f in filas),
                             "`ok` no coincide con lo que hay en el diario")


if __name__ == "__main__":
    unittest.main(verbosity=2)
