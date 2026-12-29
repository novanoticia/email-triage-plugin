"""El CI prueba lo que el plugin declara: macOS y Python 3.9 o superior.

Los checks obligatorios de `main` se llaman `unittest (3.12)`, `unittest (3.13)`,
`i18n` y `sincronia-con-release`. GitHub forma ese nombre con el id del trabajo y
los valores de la matriz: un `name:` propio o una clave de matriz de más los
cambiaría, y `main` se quedaría esperando un check que ya no llega.
"""
import os
import re
import unittest

import yaml

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOWS = os.path.join(RAIZ, ".github", "workflows")


def _leer(nombre):
    with open(os.path.join(WORKFLOWS, nombre), encoding="utf-8") as f:
        return f.read()


def nombres_de_checks(workflow):
    """Nombres que GitHub da a los checks de un workflow (matriz de una sola clave)."""
    nombres = []
    for ident, trabajo in workflow["jobs"].items():
        base = trabajo.get("name", ident)
        matriz = (trabajo.get("strategy") or {}).get("matrix")
        if not matriz:
            nombres.append(base)
            continue
        assert len(matriz) == 1, "la matriz de %s cambia el nombre del check" % ident
        nombres += ["%s (%s)" % (base, v) for v in next(iter(matriz.values()))]
    return nombres


class TestMatrizDePython(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wf = yaml.safe_load(_leer("tests.yml"))
        cls.job = cls.wf["jobs"]["unittest"]

    def test_los_checks_obligatorios_conservan_su_nombre_y_se_suma_el_de_39(self):
        self.assertEqual(sorted(nombres_de_checks(self.wf)),
                         ["i18n", "sincronia-con-release", "unittest (3.12)",
                          "unittest (3.13)", "unittest (3.9)"])

    def test_sin_permisos_propios_un_trabajo_solo_puede_leer(self):
        # CodeQL, actions/missing-workflow-permissions: sin bloque en la raíz, los
        # trabajos que no declaran permisos heredan los del repositorio.
        self.assertEqual(self.wf.get("permissions"), {"contents": "read"})
        for ident, trabajo in self.wf["jobs"].items():
            self.assertEqual(trabajo.get("permissions", {"contents": "read"}),
                             {"contents": "read"}, ident)

    def test_un_fallo_en_39_no_cancela_los_checks_obligatorios(self):
        # Con fail-fast (el valor por defecto) un fallo en 3.9 cancelaría 3.12 y
        # 3.13, que son obligatorios: 3.9 lo sería también por la puerta de atrás.
        self.assertIs(self.job["strategy"].get("fail-fast"), False)

    def test_39_corre_en_un_ubuntu_que_lo_tiene(self):
        # setup-python no ofrece 3.9 para Ubuntu 26.04 (ubuntu-latest).
        self.assertEqual(
            self.job["runs-on"],
            "${{ matrix.python-version == '3.9' && 'ubuntu-24.04' || 'ubuntu-latest' }}")


class TestTrabajoDeMacos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = _leer("macos.yml")
        cls.wf = yaml.safe_load(cls.texto)
        cls.job = cls.wf["jobs"]["macos"]
        cls.pasos = cls.job["steps"]

    def _paso(self, trozo):
        return next(p for p in self.pasos if trozo in p.get("run", ""))

    def test_es_un_check_nuevo_que_no_pisa_a_los_existentes(self):
        self.assertEqual(nombres_de_checks(self.wf), ["macos"])

    def test_corre_en_macos_con_permisos_de_lectura_y_un_tope_de_tiempo(self):
        self.assertTrue(self.job["runs-on"].startswith("macos-"))
        self.assertEqual(self.wf.get("permissions"), {"contents": "read"})
        self.assertLessEqual(self.job["timeout-minutes"], 30)

    def test_salta_con_los_mismos_eventos_que_la_suite_de_linux(self):
        # yaml 1.1 lee la clave `on` como True.
        self.assertEqual(self.wf[True], yaml.safe_load(_leer("tests.yml"))[True])

    def test_pasa_la_suite_y_compila_los_applescript(self):
        self._paso("python3 -m unittest discover -s tests -t .")
        self._paso("python3 scripts/compilar_applescript.py")

    def test_compila_aunque_la_suite_falle(self):
        # Son dos hallazgos distintos: uno no debe tapar al otro.
        self.assertIn("!cancelled()", self._paso("compilar_applescript.py")["if"])

    def test_ningun_fallo_se_esconde_ni_se_ejecuta_un_applescript(self):
        self.assertNotIn("continue-on-error", self.texto)
        ordenes = "\n".join(p.get("run", "") for p in self.pasos)
        self.assertIsNone(re.search(r"\bosascript\b|\|\|\s*true", ordenes))


if __name__ == "__main__":
    unittest.main()
