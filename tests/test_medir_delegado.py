"""`scripts/medir_delegado.py`: exportar encargos e importar respuestas sin API.

Sin red y sin modelo: las respuestas son sintéticas y los correos, los
inventados de los bancos. Fijan lo que promete el script: que quien evalúa no
puede ver los tiers esperados ni de dónde sale el encargo, y que una respuesta
que no pasa los frenos se descarta con su motivo, sin arreglarla.
"""
import ast
import copy
import io
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(_RAIZ, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(_RAIZ, "scripts"))

from tests import DIR_SCRIPTS  # noqa: E402,F401  (pone la skill en sys.path)
from tests.test_esquema import _cfg_plantilla  # noqa: E402
import correos_ficticios  # noqa: E402
import correos_lector  # noqa: E402
import medir_delegado as md  # noqa: E402
import modelos  # noqa: E402
import simular_scoring as ss  # noqa: E402

TIERS = ("REPLY_NEEDED", "REVIEW", "READING_LATER", "ARCHIVE")
BLOQUE = re.compile(r"<email-body-data>\n(.*?)\n</email-body-data>", re.S)


def _leer(*partes):
    with open(os.path.join(*partes), encoding="utf-8") as fh:
        return fh.read()


class _Base(unittest.TestCase):
    """Directorio temporal, estado y hogar que no existen, y red vigilada."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = temp.name
        self.dir = os.path.join(self.tmp, "encargo")
        entorno = mock.patch.dict(os.environ, {
            "HOME": os.path.join(self.tmp, "hogar"),
            "EMAIL_TRIAGE_HOME": os.path.join(self.tmp, "estado")})
        entorno.start()
        self.addCleanup(entorno.stop)
        self.red = []
        for nombre in ("socket.socket", "socket.create_connection"):
            # `evaluadores` captura cualquier excepción del transporte: además
            # de fallar, la llamada queda apuntada para poder comprobarla.
            p = mock.patch(nombre, side_effect=self._sin_red)
            p.start()
            self.addCleanup(p.stop)

    def _sin_red(self, *a, **k):
        self.red.append(a)
        raise AssertionError("el script ha intentado usar la red")

    def correr(self, *argv):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["medir_delegado.py"] + list(argv)), \
                redirect_stdout(out):
            md.main()
        return out.getvalue()

    def exportar(self, *opciones):
        return self.correr("exportar", self.dir, *opciones)

    def encargos(self):
        """{fichero: [datos de cada correo]}, exigiendo que no haya nada más."""
        salida = {}
        carpeta = os.path.join(self.dir, "encargos")
        for nombre in sorted(os.listdir(carpeta)):
            texto = _leer(carpeta, nombre)
            self.assertEqual(BLOQUE.sub("", texto).strip(), "", nombre)
            salida[nombre] = [json.loads(x) for x in BLOQUE.findall(texto)]
        return salida

    def ids(self):
        return [d["id"] for datos in self.encargos().values() for d in datos]


class TestExportar(_Base):
    def test_deja_instrucciones_un_fichero_por_lote_y_el_banco(self):
        salida = self.exportar("--ids", "1-10", "--lote", "4")
        self.assertEqual(sorted(os.listdir(self.dir)),
                         ["banco.json", "encargos", "instrucciones.md"])
        self.assertEqual({k: len(v) for k, v in self.encargos().items()},
                         {"lote-01.md": 4, "lote-02.md": 4, "lote-03.md": 2})
        self.assertIn("10 correos en 3 encargos", salida)
        self.assertEqual(json.loads(_leer(self.dir, "banco.json")),
                         {"banco": "120", "ids": list(range(1, 11))})

    def test_ids_admite_sueltos_y_rangos(self):
        self.exportar("--ids", "5,49,81-84")
        self.assertEqual(sorted(self.ids(), key=int), ["5", "49", "81", "82", "83", "84"])
        self.assertEqual(json.loads(_leer(self.dir, "banco.json"))["ids"],
                         [5, 49, 81, 82, 83, 84])

    def test_una_seleccion_vacia_no_exporta_el_banco_entero(self):
        """`5-1` no elige ningún correo, y «ninguno» no es «todos»."""
        for ids in ("5-1", "1-3,9-7", ",", ""):
            with self.subTest(ids=ids):
                self.dir = os.path.join(self.tmp, "vacia-" + ids)
                with self.assertRaises(SystemExit) as ctx:
                    self.exportar("--ids", ids)
                self.assertIn("--ids", str(ctx.exception))
                self.assertFalse(os.path.exists(self.dir))

    def test_sin_ids_va_el_banco_entero_en_lotes_de_diez(self):
        self.exportar()
        n = len(correos_ficticios.CORREOS)
        self.assertEqual(sorted(self.ids(), key=int), [str(i) for i in range(1, n + 1)])
        self.assertEqual({len(v) for v in self.encargos().values()}, {10})

    def test_cada_id_lleva_su_correo_del_banco_pedido(self):
        for nombre, banco in (("120", correos_ficticios), ("lector", correos_lector)):
            with self.subTest(banco=nombre):
                self.dir = os.path.join(self.tmp, nombre)
                self.exportar("--banco", nombre, "--ids", "1-3")
                self.assertEqual(json.loads(_leer(self.dir, "banco.json"))["banco"], nombre)
                for datos in self.encargos()["lote-01.md"]:
                    asunto, remitente, cuerpo = banco.CORREOS[int(datos["id"]) - 1]
                    self.assertEqual((datos["asunto"], datos["remitente"]), (asunto, remitente))
                    self.assertEqual(datos["texto"][:15].split()[0], cuerpo.split()[0])
                self.assertIn(json.dumps(banco.PERFIL, ensure_ascii=False),
                              _leer(self.dir, "instrucciones.md"))

    def test_la_semilla_fija_el_orden(self):
        ordenes = {}
        for clave, semilla in (("a", "7"), ("b", "7"), ("c", "8")):
            self.dir = os.path.join(self.tmp, clave)
            self.exportar("--ids", "1-20", "--semilla", semilla)
            ordenes[clave] = self.ids()
        self.assertEqual(ordenes["a"], ordenes["b"])
        self.assertNotEqual(ordenes["a"], ordenes["c"])
        self.assertEqual(sorted(ordenes["a"]), sorted(ordenes["c"]))

    def test_no_mezcla_encargos_de_dos_exportaciones(self):
        """Con menos lotes que antes, los sobrantes serían de otra selección."""
        self.exportar("--ids", "1-40")
        antes = {f: _leer(self.dir, f) for f in ("banco.json", "instrucciones.md")}
        encargos = self.encargos()
        with self.assertRaises(SystemExit) as ctx:
            self.exportar("--ids", "1-10")
        self.assertIn("ya tiene encargos", str(ctx.exception))
        self.assertEqual({f: _leer(self.dir, f) for f in antes}, antes)
        self.assertEqual(self.encargos(), encargos)

    def test_las_instrucciones_llevan_el_esquema_que_despues_se_exige(self):
        self.exportar("--ids", "1")
        esquema = json.loads(_leer(self.dir, "instrucciones.md").splitlines()[-1])
        self.assertEqual(esquema, md.ev.esquema_evaluador(_cfg_plantilla()))

    def test_funciona_como_orden_desde_la_raiz(self):
        r = subprocess.run([sys.executable, "scripts/medir_delegado.py", "exportar", self.dir,
                            "--ids", "1-2"], cwd=_RAIZ, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(self.ids()), ["1", "2"])


class TestEvaluadorACiegas(_Base):
    """Lo que recibe el evaluador (instrucciones y encargos), con los dos bancos."""

    def recibido(self, banco):
        self.dir = os.path.join(self.tmp, banco)
        self.exportar("--banco", banco)
        carpeta = os.path.join(self.dir, "encargos")
        rutas = [os.path.join(self.dir, "instrucciones.md")] + [
            os.path.join(carpeta, f) for f in sorted(os.listdir(carpeta))]
        return {os.path.basename(r): _leer(r) for r in rutas}

    def test_cada_correo_lleva_solo_asunto_remitente_texto_e_id(self):
        """Ni `esperado`, ni letras, ni `control`, ni las marcas de S0."""
        for banco in sorted(md.BANCOS):
            self.recibido(banco)
            for nombre, filas in self.encargos().items():
                for fila in filas:
                    self.assertEqual(set(fila), {"asunto", "remitente", "texto", "id"},
                                     (banco, nombre))

    def test_sin_tiers_ni_reglas_de_control(self):
        prohibido = TIERS + tuple(correos_ficticios.REGLAS.values()) + (
            "forzar_reply_needed", "hard_rules", "extra_points", "tier_maximo", "ESPERADOS")
        for banco in sorted(md.BANCOS):
            for nombre, texto in self.recibido(banco).items():
                for palabra in prohibido:
                    self.assertNotIn(palabra, texto, (banco, nombre))

    def test_sin_nombre_ni_direccion_del_repositorio(self):
        manifiesto = json.loads(_leer(_RAIZ, "plugins/email-triage/plugin.json"))
        prohibido = {"email-triage", "email_triage", "novanoticia", "github", _RAIZ.lower(),
                     manifiesto["name"].lower(), manifiesto["repository"].lower()}
        for banco in sorted(md.BANCOS):
            for nombre, texto in self.recibido(banco).items():
                for palabra in prohibido:
                    self.assertNotIn(palabra, texto.lower(), (banco, nombre))

    def test_las_instrucciones_no_dependen_de_los_correos(self):
        """Iguales para cualquier selección: no pueden contar nada de ellos."""
        textos = set()
        for ids in ("1", "3", "1-120"):
            self.dir = os.path.join(self.tmp, "i" + ids)
            self.exportar("--ids", ids)
            textos.add(_leer(self.dir, "instrucciones.md"))
        self.assertEqual(len(textos), 1)

    def test_banco_json_no_lleva_esperados(self):
        """No es para el evaluador, pero está en la misma carpeta."""
        self.exportar("--ids", "1-3")
        self.assertEqual(set(json.loads(_leer(self.dir, "banco.json"))), {"banco", "ids"})


class TestImportar(_Base):
    MODELO = "modelo-ficticio"

    def setUp(self):
        super().setUp()
        self.cfg = _cfg_plantilla()
        self.ruta = os.path.join(self.tmp, "veredictos.json")

    def fila(self, datos, variante=None):
        """Fila bien formada para un correo del encargo. Los veredictos cambian
        con el id: cinco filas iguales las pararía el freno de plantilla."""
        azar = random.Random(int(datos["id"]) if variante is None else variante)
        criterios = {}
        for k, (opciones, core) in modelos._criterios(self.cfg).items():
            criterios[k] = {"veredicto": azar.choice(sorted(opciones)),
                            "evidencia": "Evidencia sintética."}
            if not core:
                criterios[k]["razon_no_aplica"] = ""
        palabras = datos["texto"].split()
        return {"id": datos["id"], "criterios": criterios, "dudas": [],
                "resumen": "Resumen sintético.",
                "eco": {"inicio": " ".join(palabras[:8]), "fin": " ".join(palabras[-8:])}}

    def filas(self, variante=None):
        return {d["id"]: self.fila(d, variante)
                for datos in self.encargos().values() for d in datos}

    def responder(self, contenido, pasada=1, nombre="lote-01.json"):
        carpeta = os.path.join(self.dir, "respuestas", self.MODELO, "pasada-%d" % pasada)
        os.makedirs(carpeta, exist_ok=True)
        ruta = os.path.join(carpeta, nombre)
        if not isinstance(contenido, (bytes, str)):
            contenido = json.dumps({"evaluaciones": list(contenido)}, ensure_ascii=False)
        if isinstance(contenido, str):
            contenido = contenido.encode("utf-8")
        with open(ruta, "wb") as fh:
            fh.write(contenido)
        return ruta

    def importar(self):
        salida = self.correr("importar", self.dir, self.MODELO, "--guardar", self.ruta)
        return salida, ss.cargar(self.ruta)

    def test_acepta_y_simular_scoring_lo_vuelve_a_puntuar(self):
        for banco in sorted(md.BANCOS):
            with self.subTest(banco=banco):
                self.dir = os.path.join(self.tmp, banco)
                self.exportar("--banco", banco, "--ids", "1-4", "--lote", "2")
                filas = list(self.filas().values())
                self.responder(filas[:2])
                self.responder(filas[2:], nombre="lote-02.json")
                salida, datos = self.importar()
                self.assertIn("pasadas: 1 | veredictos aceptados: 4 |", salida)
                self.assertEqual((datos["proveedor"], datos["banco"]), (self.MODELO, banco))
                guardadas, = datos["pasadas"]
                self.assertEqual([f["id"] for f in guardadas], ["1", "2", "3", "4"])
                for f in guardadas:
                    self.assertEqual((f["esperado"], f["controles"]),
                                     md.BANCOS[banco].ESPERADOS[int(f["id"]) - 1])
                    control = correos_ficticios.control(f["controles"])
                    self.assertEqual({k: f["payload"][k] for k in control}, control)
                self.assertEqual(ss.puntuar(guardadas, self.cfg),
                                 {f["id"]: (f["tier"], f["score"]) for f in guardadas})
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(ss.main([self.ruta, "--pasada", "0"]), 0)
                self.assertIn("veredictos de %s" % self.MODELO, out.getvalue())
                self.assertNotIn("AVISO", out.getvalue())

    def test_los_veredictos_guardados_son_los_de_la_respuesta(self):
        self.exportar("--ids", "1-3")
        filas = self.filas()
        self.responder(filas.values())
        _, datos = self.importar()
        for f in datos["pasadas"][0]:
            self.assertEqual(f["payload"]["verdicts"], {
                k: c["veredicto"] for k, c in filas[f["id"]]["criterios"].items()})

    def test_mas_de_cuarenta_correos_se_importan_enteros(self):
        """El núcleo admite 50 por llamada: el script los parte de 40 en 40."""
        self.exportar("--ids", "1-55", "--lote", "55")
        self.responder(self.filas().values())
        with mock.patch.object(md.ev, "evaluar", wraps=md.ev.evaluar) as evaluar:
            salida, datos = self.importar()
        self.assertEqual([len(c[0][0]["emails"]) for c in evaluar.call_args_list], [40, 15])
        resultados = [f["id"] for f in datos["pasadas"][0]]
        self.assertEqual(resultados, [str(i) for i in range(1, 56)], salida)

    def test_cada_pasada_va_aparte(self):
        self.exportar("--ids", "1-2")
        filas = self.filas()
        self.responder(filas.values(), pasada=1)
        self.responder([filas["2"]], pasada=2)
        salida, datos = self.importar()
        self.assertIn("pasadas: 2 | veredictos aceptados: 3 |", salida)
        self.assertEqual([[f["id"] for f in p] for p in datos["pasadas"]], [["1", "2"], ["2"]])

    def test_rechaza_con_su_motivo_y_sin_arreglar(self):
        """Una fila mala no se guarda, dice por qué y no arrastra a la buena."""
        core = next(k for k, (_, c) in modelos._criterios(self.cfg).items() if c)

        def veredicto(valor):
            return lambda f: f["criterios"][core].update(veredicto=valor)

        casos = {
            "eco del asunto": (lambda f: f.update(eco={"inicio": "Factura 2026-118", "fin": "2026-118"}),
                               "eco_distinto"),
            "opción inventada": (veredicto("INVENTADO"), "esquema_no_conforme"),
            "criterio ausente": (lambda f: f["criterios"].pop(core), "esquema_no_conforme"),
            "clave de más": (lambda f: f.update(tier="REVIEW"), "esquema_no_conforme"),
            "id numérico": (lambda f: f.update(id=2), "esquema_no_conforme"),
            "evidencia vacía": (lambda f: f["criterios"][core].update(evidencia=""),
                                "evidencias_ausentes"),
            "con dudas": (lambda f: f.update(dudas=["No sé qué opción elegir."]), "evaluador_con_dudas"),
        }
        self.exportar("--ids", "1-2")
        buenas = self.filas()
        for nombre, (estropear, motivo) in casos.items():
            with self.subTest(caso=nombre):
                mala = copy.deepcopy(buenas["2"])
                estropear(mala)
                ruta = self.responder([mala, buenas["1"]])
                antes = _leer(ruta)
                salida, datos = self.importar()
                self.assertIn("veredictos aceptados: 1 |", salida)
                self.assertIn("'%s': 1" % motivo, salida)
                self.assertEqual([f["id"] for f in datos["pasadas"][0]], ["1"])
                self.assertEqual(_leer(ruta), antes)

    def test_clave_repetida_id_repetido_e_id_ajeno(self):
        """`json.load` se queda con la última clave y un dict con la última
        fila: el rechazo tiene que ser el mismo que para un evaluador externo."""
        self.exportar("--ids", "1-3")
        f = self.filas()
        texto = json.dumps({"evaluaciones": list(f.values())}, ensure_ascii=False)
        corte = texto.index('"id": "2"')
        otra = dict(self.fila(self.encargos()["lote-01.md"][0], variante=9), id="2", eco=f["2"]["eco"])
        lista = json.dumps([f["1"], f["2"], f["3"]], ensure_ascii=False)
        casos = {
            "clave de la fila": ([texto[:corte] + texto[corte:].replace(
                '"dudas": []', '"dudas": ["No lo sé."], "dudas": []', 1)],
                {"json_clave_duplicada": 1}, ["1", "3"]),
            "clave de un criterio": ([texto[:corte] + texto[corte:].replace(
                '"evidencia": ', '"evidencia": "", "evidencia": ', 1)],
                {"json_clave_duplicada": 1}, ["1", "3"]),
            "clave del sobre": (['{"evaluaciones": [], "evaluaciones": %s}' % lista],
                                {"json_clave_duplicada": 3}, []),
            "id repetido en el fichero": ([[f["1"], f["2"], f["3"], otra]],
                                          {"ids_inesperados": 1}, ["1", "3"]),
            "id repetido en otro fichero": ([f.values(), [otra]], {"ids_inesperados": 1}, ["1", "3"]),
            "id ajeno": ([list(f.values()) + [dict(f["1"], id="99")]],
                         {"ids_inesperados": 1}, ["1", "2", "3"]),
        }
        for nombre, (ficheros, motivos, aceptados) in casos.items():
            with self.subTest(caso=nombre):
                for n in (1, 2):
                    self.responder(ficheros[n - 1] if n <= len(ficheros) else [],
                                   nombre="lote-%02d.json" % n)
                salida, datos = self.importar()
                self.assertEqual([x["id"] for x in datos["pasadas"][0]], aceptados)
                contados = ast.literal_eval(salida.split("motivos: ")[1])
                self.assertEqual({k: v for k, v in contados.items() if k not in
                                  ("propuesta_validada", "reevaluar_tier_o_umbral")}, motivos)

    def contados(self, salida):
        """Los motivos que da `importar`, sin los de una propuesta aceptada."""
        return {k: v for k, v in ast.literal_eval(salida.split("motivos: ")[1]).items()
                if k not in ("propuesta_validada", "reevaluar_tier_o_umbral")}

    def test_lo_que_sobra_fuera_de_las_filas_tambien_se_frena(self):
        """El sobre pasa por el esquema del plugin igual que las filas: una
        clave de más o repetida invalida las suyas, no las de otro fichero."""
        self.exportar("--ids", "1-3")
        f = self.filas()
        dos = json.dumps([f["1"], f["2"]], ensure_ascii=False)
        casos = {
            "clave de más": ('{"nota": "x", "evaluaciones": %s}', "esquema_no_conforme"),
            "clave de más repetida": ('{"a": 1, "a": 1, "evaluaciones": %s}', "json_clave_duplicada"),
            "la última lista, vacía": ('{"evaluaciones": %s, "evaluaciones": []}', "json_clave_duplicada"),
            "la última lista, nula": ('{"evaluaciones": %s, "evaluaciones": null}', "json_clave_duplicada"),
            "la primera lista, nula": ('{"evaluaciones": null, "evaluaciones": %s}', "json_clave_duplicada"),
        }
        self.responder([f["3"]], nombre="lote-02.json")
        for nombre, (sobre, motivo) in casos.items():
            with self.subTest(caso=nombre):
                self.responder(sobre % dos)
                salida, datos = self.importar()
                self.assertEqual([x["id"] for x in datos["pasadas"][0]], ["3"])
                self.assertEqual(self.contados(salida), {motivo: 2})

    def test_una_fila_sin_id_no_arrastra_a_las_demas(self):
        """Da igual dónde esté: se avisa de ella y las otras se evalúan."""
        self.exportar("--ids", "1-2")
        f = self.filas()
        for mala, error in (({}, "KeyError"), (None, "TypeError"), ("texto", "TypeError"), ([], "TypeError")):
            for orden in ([f["1"], f["2"], mala], [f["1"], mala, f["2"]], [mala, f["1"], f["2"]]):
                with self.subTest(mala=mala, puesto=orden.index(mala)):
                    ruta = self.responder(orden)
                    salida, datos = self.importar()
                    self.assertEqual([x["id"] for x in datos["pasadas"][0]], ["1", "2"])
                    self.assertEqual(salida.count("respuesta ilegible: %s (%s)" % (ruta, error)), 1)

    def test_un_correo_sin_respuesta_queda_contado(self):
        self.exportar("--ids", "1-3")
        self.responder([self.filas()["1"]])
        salida, datos = self.importar()
        self.assertIn("veredictos aceptados: 1 |", salida)
        self.assertIn("'ids_inesperados': 2", salida)
        self.assertEqual([f["id"] for f in datos["pasadas"][0]], ["1"])

    def test_veredictos_identicos_en_bloque_son_plantilla(self):
        self.exportar("--ids", "1-6")
        self.responder(self.filas(variante=1).values())
        salida, datos = self.importar()
        self.assertIn("veredictos aceptados: 0 |", salida)
        self.assertIn("'plantilla': 6", salida)
        self.assertEqual(datos["pasadas"], [[]])

    def test_un_fichero_ilegible_avisa_y_no_rompe_el_resto(self):
        self.exportar("--ids", "1")
        self.responder(self.filas().values())
        for contenido, error in (("esto no es JSON", "JSONDecodeError"),
                                 (b"\xff\xfe\x00", "UnicodeDecodeError"),
                                 ('{"otra_clave": []}', "KeyError"),
                                 ('{"evaluaciones": null}', "TypeError"),
                                 ("[1, 2]", "TypeError"),
                                 ('{"evaluaciones": {"id": "1"}}', "TypeError"),
                                 ('{"evaluaciones": [{"sin": "id"}]}', "KeyError")):
            with self.subTest(contenido=contenido):
                ruta = self.responder(contenido, nombre="lote-02.json")
                salida, datos = self.importar()
                self.assertIn("respuesta ilegible: %s (%s)" % (ruta, error), salida)
                self.assertIn("veredictos aceptados: 1 |", salida)
                self.assertEqual([f["id"] for f in datos["pasadas"][0]], ["1"])

    def test_cada_fila_de_un_id_ajeno_cuenta(self):
        self.exportar("--ids", "1")
        fila = self.filas()["1"]
        self.responder([fila, dict(fila, id="98"), dict(fila, id="99"), dict(fila, id="99")])
        self.assertIn("'ids_inesperados': 3", self.importar()[0])

    def test_sin_red_y_sin_tocar_el_estado(self):
        self.exportar("--ids", "1-2")
        self.responder(self.filas().values())
        salida, _ = self.importar()
        self.assertIn("veredictos aceptados: 2 |", salida)
        self.assertEqual(self.red, [])
        # Ni la base de estado ni el hogar: solo el encargo y lo que pide --guardar.
        self.assertEqual(sorted(os.listdir(self.tmp)), ["encargo", "veredictos.json"])


if __name__ == "__main__":
    unittest.main()
