"""`registrar` responde `ok: true` solo si su línea quedó entera y legible (v3.28.24).

Dos fallos con el mismo efecto (el lote se movía y su registro se perdía): una
última línea sin salto se tragaba el registro siguiente, y una escritura a
medias (disco casi lleno) se daba por buena. Datos inventados.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tests import DIR_SCRIPTS
import triage_helpers as th

SID, LOTE = "20261229-100000", "a" * 32
PREVIA = b'{"session_id":"20261228-090000","message_id":"previa@example.invalid"}\n'

# Escribe N filas; con cortar=1, una de cada dos se queda a medias, con una
# pausa para que el otro proceso tenga ocasión de colarse.
PROCESO = """
import json, os, sys, time
sys.path.insert(0, sys.argv[1])
import triage_helpers as th
real, n = os.write, [0]
def corta(fd, datos):
    n[0] += 1
    if n[0] % 2:
        return real(fd, datos)
    k = real(fd, datos[:37]); time.sleep(0.002); return k
if sys.argv[4] == "1":
    th.os.write = corta
print(json.dumps([[m, th.cmd_registrar(sys.argv[2], {"message_id": m, "relleno": "x" * 80})["ok"]]
                  for m in (sys.argv[3] + str(i) for i in range(60))]))
"""

# Escritura corta real: el sistema no deja que el fichero pase de `limite`.
LIMITE = """
import json, resource, signal, sys
sys.path.insert(0, sys.argv[1])
import triage_helpers as th
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
limite = int(sys.argv[3])
resource.setrlimit(resource.RLIMIT_FSIZE, (limite, limite))
r = th.cmd_registrar(sys.argv[2], {"message_id": "nueva@example.invalid"})
sys.stderr.write(json.dumps(r))
"""


def fila(n):
    return {"session_id": SID, "ts": "2026-12-29T10:00:00Z", "subject": "Cita",
            "message_id": "f-%d@example.invalid" % n, "from": "p@example.invalid",
            "from_folder": "INBOX", "to_folder": "Revisar", "tier": "REVIEW", "score": 7,
            "modo_scoring": "determinista", "status": "pending", "lote_id": LOTE,
            "mail_account_id": "CUENTA-1", "mail_id": n}


class TestLineaEntera(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = Path(temp.name) / "session_log.jsonl"

    def leer(self):
        """(message_id de las líneas legibles, número de líneas ilegibles)."""
        buenas, malas = [], 0
        for linea in self.log.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                buenas.append(json.loads(linea)["message_id"])
            except ValueError:
                malas += 1
        return buenas, malas

    def test_ultima_linea_sin_salto(self):
        for previo, ids in ((PREVIA[:-1], ["previa@example.invalid"]),
                            (b'{"session_id":"20261228-', []),
                            (b'{"subject":"Reuni\xc3', [])):
            with self.subTest(previo=previo):
                self.log.write_bytes(previo)
                r = th.cmd_registrar(str(self.log), fila(1))
                self.assertTrue(r["ok"], r)
                self.assertEqual(self.leer()[0], ids + ["f-1@example.invalid"])
                self.assertTrue(self.log.read_bytes().startswith(previo + b"\n"))
                # `bytes` sigue siendo lo que ocupa la línea registrada.
                self.assertEqual(r["bytes"], len(self.log.read_bytes()) - len(previo) - 1)

    def test_sin_linea_a_medias_no_se_anade_nada(self):
        for previo in (b"", PREVIA, PREVIA + b"\n"):
            with self.subTest(previo=previo):
                self.log.write_bytes(previo)
                r = th.cmd_registrar(str(self.log), fila(1))
                self.assertEqual(self.log.stat().st_size, len(previo) + r["bytes"])

    def test_el_lote_se_puede_cerrar_tras_una_linea_a_medias(self):
        self.log.write_bytes(b'{"session_id":"20261228-')
        self.assertTrue(th.cmd_registrar(str(self.log), fila(1))["ok"])
        recibo = {"lote_id": LOTE, "mail_account_id": "CUENTA-1", "resultados": [
            {"message_id": "f-1@example.invalid", "mail_id": 1, "from_folder": "INBOX",
             "to_folder": "Revisar", "estado": "confirmado", "mail_id_destino": 9}]}
        r = th.cmd_cerrar_lote(str(self.log), {"session_id": SID, "salida": json.dumps(recibo)})
        self.assertTrue(r["ok"], r)
        self.assertEqual(th.cmd_estado_log(str(self.log), SID)["deshacibles"], 1)

    def test_escritura_a_medias_no_se_da_por_buena(self):
        real = os.write
        for previo in (b"", PREVIA, PREVIA[:-1]):
            for corte in (0, 1, 40, -1):
                with self.subTest(previo=previo, corte=corte):
                    self.log.write_bytes(previo)
                    with mock.patch.object(th.os, "write",
                                           lambda fd, d, c=corte: real(fd, d[:c])):
                        r = th.cmd_registrar(str(self.log), fila(1))
                    self.assertIs(r["ok"], False)
                    self.assertIn("error", r)
                    self.assertEqual(self.log.read_bytes(), previo, "queda como estaba")
                    self.assertTrue(th.cmd_registrar(str(self.log), fila(2))["ok"])
                    self.assertEqual(self.leer()[0][-1], "f-2@example.invalid")

    def test_no_recorta_lo_que_anadio_otro(self):
        """Un `echo >>` no respeta el bloqueo: si escribió entre medias, volver
        al tamaño previo borraría su línea. Queda la mitad y el siguiente
        registro empieza en una línea nueva."""
        real, ajena = os.write, b'\n{"message_id":"ajena@example.invalid"}\n'

        def corta(fd, datos):
            k = real(fd, datos[:40])
            with open(self.log, "ab") as f:
                f.write(ajena)
            return k
        self.log.write_bytes(PREVIA)
        with mock.patch.object(th.os, "write", corta):
            self.assertIs(th.cmd_registrar(str(self.log), fila(1))["ok"], False)
        self.assertEqual(self.leer(), (["previa@example.invalid", "ajena@example.invalid"], 1))

    def test_si_no_se_puede_recortar_tampoco_miente(self):
        real = os.write
        self.log.write_bytes(PREVIA)
        with mock.patch.object(th.os, "write", lambda fd, d: real(fd, d[:40])), \
                mock.patch.object(th.os, "ftruncate", side_effect=OSError("no")):
            self.assertIs(th.cmd_registrar(str(self.log), fila(1))["ok"], False)
        self.assertTrue(th.cmd_registrar(str(self.log), fila(2))["ok"])
        self.assertEqual(self.leer(), (["previa@example.invalid", "f-2@example.invalid"], 1))

    def test_limite_real_de_tamano(self):
        self.log.write_bytes(PREVIA)
        r = subprocess.run([sys.executable, "-c", LIMITE, DIR_SCRIPTS, str(self.log),
                            str(len(PREVIA) + 20)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIs(json.loads(r.stderr)["ok"], False)
        self.assertEqual(self.log.read_bytes(), PREVIA)

    def test_dos_procesos_a_la_vez(self):
        ps = [subprocess.Popen([sys.executable, "-c", PROCESO, DIR_SCRIPTS, str(self.log), p, c],
                               stdout=subprocess.PIPE, text=True)
              for p, c in (("a", "1"), ("b", "0"), ("c", "1"))]
        filas = [f for p in ps for f in json.loads(p.communicate(timeout=60)[0])]
        buenas, malas = self.leer()
        self.assertEqual(malas, 0)
        self.assertEqual(sorted(buenas), sorted(m for m, ok in filas if ok))
        self.assertEqual(sum(ok for _, ok in filas), 120)


if __name__ == "__main__":
    unittest.main()
