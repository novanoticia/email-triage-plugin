"""Si el `config.yaml` de la base existe pero no se puede leer, no sale nada (v3.28.24).

Con un enlace roto (la carpeta sincronizada no está montada), un directorio o
una base sin permiso, `privacidad_de_base` lo tomaba por ausente: el filtro de
la persona se ignoraba sin avisar. Datos inventados.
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
from tests.test_privacidad_externos import ACTIVO, con_filtro, lote_mixto, NOMBRE
import clasificadores as nc


class TestBaseIlegible(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.ruta = str(self.base / "config.yaml")

    def detenido(self):
        with self.assertRaisesRegex(nc.ErrorCapaDisco, "^privacidad_base_invalida$"):
            nc.privacidad_de_base({}, ruta=self.ruta)

    def test_control_sin_config_en_la_base(self):
        cfg = {}
        self.assertIs(nc.privacidad_de_base(cfg, ruta=self.ruta), cfg)
        self.assertIs(nc.privacidad_de_base(cfg, ruta=str(self.base / "no" / "config.yaml")), cfg)

    def test_control_un_enlace_bueno_se_lee(self):
        real = self.base / "otro.yaml"
        real.write_text(json.dumps(con_filtro({}, [NOMBRE])), encoding="utf-8")
        os.symlink(real, self.ruta)
        cfg = nc.privacidad_de_base({}, ruta=self.ruta)
        self.assertEqual(cfg["filtros"]["no_enviar_a_externos"]["terminos"],
                         ["lucia ferrandiz olmo"])

    def test_enlace_roto(self):
        os.symlink(self.ruta + ".no-existe", self.ruta)
        self.detenido()

    def test_enlace_a_si_mismo(self):
        os.symlink(self.ruta, self.ruta)
        self.detenido()

    def test_carpeta_de_la_base_con_un_enlace_roto(self):
        """El volumen no está montado: la base, o una carpeta por encima."""
        os.symlink(str(self.base / "sin-montar"), str(self.base / "enlace"))
        for partes in (("enlace",), ("enlace", "sub", "triaje")):
            with self.subTest(partes=partes):
                self.ruta = str(self.base.joinpath(*partes, "config.yaml"))
                self.detenido()
                with mock.patch.dict(os.environ, EMAIL_TRIAGE_HOME=os.path.dirname(self.ruta)):
                    with self.assertRaisesRegex(nc.ErrorCapaDisco, "^privacidad_base_invalida$"):
                        nc.privacidad_de_base({})

    def test_control_una_carpeta_enlazada_y_sin_config(self):
        os.mkdir(str(self.base / "real"))
        os.symlink(str(self.base / "real"), str(self.base / "enlace"))
        cfg = {}
        self.assertIs(nc.privacidad_de_base(
            cfg, ruta=str(self.base / "enlace" / "nueva" / "config.yaml")), cfg)

    def test_directorio(self):
        os.mkdir(self.ruta)
        self.detenido()

    def test_tuberia(self):
        """Tampoco se queda esperando: abrirla bloquearía el proceso."""
        os.mkfifo(self.ruta)
        self.detenido()

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root lee todo")
    def test_base_sin_permiso(self):
        Path(self.ruta).write_text("filtros: {}\n", encoding="utf-8")
        os.chmod(self.base, 0)
        self.addCleanup(os.chmod, self.base, 0o700)
        self.detenido()

    def test_cli_no_envia_nada(self):
        p, cfg = lote_mixto()
        (self.base / "config-evaluadores.yaml").write_text(json.dumps(ACTIVO))
        os.symlink(self.ruta + ".no-existe", self.ruta)
        copia = self.base / "copia.yaml"
        copia.write_text(json.dumps(cfg))
        r = subprocess.run(
            [sys.executable, os.path.join(DIR_SCRIPTS, "evaluadores.py"), "comparar",
             "--config", str(copia)], input=json.dumps(p), text=True, capture_output=True,
            env=dict(os.environ, EMAIL_TRIAGE_HOME=str(self.base), OPENAI_API_KEY=""))
        out = json.loads(r.stdout)
        self.assertEqual((out["ok"], out.get("motivo")), (False, "privacidad_base_invalida"), out)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
