"""La frontera de lectura usa solo correo ficticio y subprocesos simulados."""

import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import leer_mailapp as lector


class CapturaMailApp(unittest.TestCase):
    def setUp(self):
        self.peticion = {"cuenta": "Cuenta de prueba", "origen": "Entrada"}
        sustituto = patch.object(lector.subprocess, "run")
        self.osa = sustituto.start()
        self.addCleanup(sustituto.stop)
        # v3.28.22: el lector lee scoring.bloques de la base; la suite no
        # depende del config real de quien la ejecuta.
        base = tempfile.TemporaryDirectory()
        self.addCleanup(base.cleanup)
        self.base = base.name
        entorno = patch.dict(os.environ, {"EMAIL_TRIAGE_HOME": base.name})
        entorno.start()
        self.addCleanup(entorno.stop)

    def poner_respuestas(self, *respuestas):
        self.osa.side_effect = [
            subprocess.CompletedProcess(["osascript"], 0, json.dumps(r).encode())
            for r in respuestas
        ]

    def fila(self, mail_id, mid, asunto, acceso="metadatos", cuerpo=""):
        return [
            mail_id, mid, "María <maria@example.invalid>",
            asunto, "domingo, 22 de noviembre de 2026", acceso, cuerpo,
        ]

    def cuerpo(self, *identidades, **opciones):
        return {
            **self.peticion,
            "operacion": "cuerpos",
            "mail_account_id": "cuenta-simulada",
            "correos": [
                {"mail_id": mail_id, "message_id": mid} for mail_id, mid in identidades
            ],
            **opciones,
        }

    def test_stdout_del_cli_solamente_incluye_resultado_saneado(self):
        fila = self.fila(
            31, "<m31@example.invalid>", "Factura   de noviembre", "cuerpo",
            "<p>Este texto es parte de una factura de muestra.</p>",
        )
        self.poner_respuestas(["ok", "cuenta-simulada", 1, [fila]])
        peticion = self.cuerpo((31, "<m31@example.invalid>"))
        stdout = io.StringIO()
        with patch.object(lector.sys, "stdin", io.StringIO(json.dumps(peticion))):
            with redirect_stdout(stdout):
                self.assertEqual(lector.main(), 0)
        respuesta = json.loads(stdout.getvalue())
        correo, = respuesta["correos"]
        self.assertEqual(correo["texto"], "Este texto es parte de una factura de muestra.")
        self.assertEqual(correo["asunto"], "Factura de noviembre")
        self.assertEqual(correo["mail_id"], 31)
        self.assertEqual(correo["message_id"], "<m31@example.invalid>")
        self.assertNotIn("<p>", stdout.getvalue())
        args, kwargs = self.osa.call_args
        self.assertEqual(args[0][-1], "31")
        self.assertNotIn("<m31@example.invalid>", args[0])
        self.assertEqual(kwargs["stdout"], subprocess.PIPE)
        self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)
        self.assertNotIn("shell", kwargs)

    def test_metadatos_pasan_por_s0_antes_de_salir(self):
        fila = self.fila(42, "m42@example.invalid", "Asunto de la prueba")
        self.poner_respuestas(["ok", "cuenta-simulada", 3, [fila]])
        with patch.object(lector.th, "_detectar_s0", side_effect=lambda texto: (
            ["deteccion_de_prueba"] if texto == fila[3] else []
        )):
            resultado = lector.leer({**self.peticion, "limite": 1, "ventana_horas": 72})
        correo, = resultado["correos"]
        self.assertTrue(correo["injection_asunto"])
        self.assertEqual(correo["asunto"], "")
        self.assertEqual(correo["asunto_evaluable"], "")
        self.assertNotIn(fila[3], json.dumps(resultado))
        self.assertEqual(self.osa.call_args.args[0][-2:], ["1", "72"])

    def test_respuestas_fuera_de_orden_se_asocian_por_identidad(self):
        primero = self.fila(91, "m91@example.invalid", "Primero", "cuerpo",
                            "Descripción de ejemplo del correo número noventa y uno.")
        segundo = self.fila(40, "m40@example.invalid", "Segundo", "sin_cuerpo")
        self.poner_respuestas(["ok", "cuenta-simulada", 2, [segundo, primero]])
        peticion = self.cuerpo((91, "m91@example.invalid"), (40, "m40@example.invalid"))
        resultado = lector.leer(peticion)
        self.assertEqual([c["mail_id"] for c in resultado["correos"]], [91, 40])
        self.assertEqual(resultado["correos"][0]["texto"], primero[-1])
        self.assertEqual(resultado["correos"][1]["etiqueta"], "[solo metadatos]")
        self.assertFalse(resultado["correos"][1]["cuerpo_leido"])

    def test_reintento_y_sublote_no_reutilizan_resultado_de_otra_identidad(self):
        filas = [
            self.fila(11, "m11@example.invalid", "Primero", "cuerpo",
                      "Descripción del correo número once."),
            self.fila(23, "m23@example.invalid", "Segundo", "cuerpo",
                      "Descripción del correo número veintitrés."),
            self.fila(23, "M23@example.invalid", "Buzón actualizado", "cuerpo",
                      "Descripción del mensaje que llegó después."),
        ]
        self.poner_respuestas(*(
            ["ok", "cuenta-simulada", 1, [fila]] for fila in filas
        ))
        peticion = self.cuerpo((11, "m11@example.invalid"),
                               (23, "m23@example.invalid"), sublote=1)
        primera = lector.leer(peticion)
        self.assertEqual([fila["texto"] for fila in primera["correos"]],
                         [filas[0][-1], filas[1][-1]])
        segunda = lector.leer(self.cuerpo((23, "m23@example.invalid")))
        self.assertEqual(segunda["correos"], [])
        self.assertEqual(segunda["mail_ids_no_disponibles"], [23])
        self.assertEqual([c.args[0][-1] for c in self.osa.call_args_list],
                         ["11", "23", "23"])

    def test_identidad_duplicada_en_respuesta_detiene_captura(self):
        fila = self.fila(1, "m1@example.invalid", "Mensaje", "cuerpo", "Texto")
        self.poner_respuestas(["ok", "cuenta-simulada", 2, [fila, fila]])
        with self.assertRaisesRegex(lector.ErrorCaptura, "respuesta_mail_invalida"):
            lector.leer(self.cuerpo((1, "m1@example.invalid"), (2, "m2@example.invalid")))

    def test_cuenta_distinta_detiene_captura(self):
        fila = self.fila(11, "m11@example.invalid", "Mensaje", "cuerpo", "Texto")
        self.poner_respuestas(["ok", "otra-cuenta", 1, [fila]])
        with self.assertRaisesRegex(lector.ErrorCaptura, "cuenta_cambiada"):
            lector.leer(self.cuerpo((11, "m11@example.invalid")))

    def test_id_rfc_no_compatible_queda_fuera_de_la_salida_y_de_cuerpos(self):
        fila = self.fila(17, "identidad no disponible", "Ejemplo")
        self.poner_respuestas(["ok", "cuenta-simulada", 1, [fila]])
        resultado = lector.leer(self.peticion)
        self.assertIsNone(resultado["correos"][0]["message_id"])
        self.assertNotIn(fila[1], json.dumps(resultado))
        with self.assertRaisesRegex(lector.ErrorCaptura, "identidad_invalida"):
            lector.leer(self.cuerpo((17, fila[1])))
        self.osa.assert_called_once()

    def test_error_del_subproceso_no_incluye_su_salida(self):
        self.osa.side_effect = subprocess.TimeoutExpired(
            ["osascript"], 180, output=b"salida parcial simulada"
        )
        stdout = io.StringIO()
        with patch.object(lector.sys, "stdin", io.StringIO(json.dumps(self.peticion))):
            with redirect_stdout(stdout):
                self.assertEqual(lector.main(), 1)
        self.assertEqual(json.loads(stdout.getvalue()),
                         {"ok": False, "error": "tiempo_agotado"})


class LecturaOrdenada(CapturaMailApp):
    """v3.28.20 (prueba real 2026-11-29): para «los 50 más antiguos» el modelo
    salió del lector con un AppleScript propio. Con `orden` o `desde`, Mail
    solo da id y antigüedad de cada correo; el lector ordena y lee los
    elegidos con la misma verificación de identidad."""

    def indice(self, *pares):
        return ["ok", "cuenta-simulada", len(pares), [list(p) for p in pares]]

    def lectura(self, *filas):
        return ["ok", "cuenta-simulada", len(filas), list(filas)]

    def test_antiguos_lee_primero_los_de_fecha_mas_lejana(self):
        self.poner_respuestas(
            self.indice((1, -10), (2, -900), (3, -50), (4, "")),
            self.lectura(self.fila(2, "m2@example.invalid", "Viejo"),
                         self.fila(3, "m3@example.invalid", "Medio")),
        )
        r = lector.leer({**self.peticion, "orden": "antiguos", "limite": 2})
        self.assertEqual([c["mail_id"] for c in r["correos"]], [2, 3])
        self.assertEqual((r["orden"], r["desde"], r["total"]), ("antiguos", 1, 4))
        primera, segunda = (c.args[0] for c in self.osa.call_args_list)
        self.assertEqual(primera[2:6], ["indice", "Cuenta de prueba", "Entrada",
                                        str(lector.th.MAX_ENTRADA_SANITIZAR)])
        # La segunda llamada es la lectura verificada, sin cuerpo y atada a la cuenta.
        self.assertEqual(segunda[2], "cuerpos")
        self.assertEqual(segunda[6:], ["cuenta-simulada", "0", "2", "3"])

    def test_desde_salta_posiciones_en_el_orden_pedido(self):
        self.poner_respuestas(
            self.indice((1, -10), (2, -900), (3, -50)),
            self.lectura(self.fila(3, "m3@example.invalid", "Medio")),
        )
        r = lector.leer({**self.peticion, "desde": 2, "limite": 1})
        self.assertEqual([c["mail_id"] for c in r["correos"]], [3])
        self.assertEqual(r["orden"], "recientes")

    def test_desde_mas_alla_del_final_no_lee_nada(self):
        self.poner_respuestas(self.indice((1, -10)))
        r = lector.leer({**self.peticion, "orden": "antiguos", "desde": 5})
        self.assertEqual(r["correos"], [])
        self.osa.assert_called_once()

    def test_ventana_filtra_por_antiguedad_y_descarta_sin_fecha(self):
        self.poner_respuestas(
            self.indice((1, -3600), (2, -7 * 3600), (3, "")),
            self.lectura(self.fila(1, "m1@example.invalid", "Reciente")),
        )
        r = lector.leer({**self.peticion, "orden": "antiguos", "ventana_horas": 2})
        self.assertEqual(r["total"], 1)
        self.assertEqual([c["mail_id"] for c in r["correos"]], [1])

    def test_la_lectura_se_parte_en_sublotes(self):
        pares = [(i, -i) for i in range(1, 251)]
        elegidos = list(range(250, 0, -1))
        self.poner_respuestas(self.indice(*pares), *(
            self.lectura(*(self.fila(i, "m%d@example.invalid" % i, "A") for i in elegidos[k:k + 100]))
            for k in range(0, 250, 100)))
        r = lector.leer({**self.peticion, "orden": "antiguos", "limite": 250})
        self.assertEqual([c["mail_id"] for c in r["correos"]], elegidos)
        self.assertEqual(self.osa.call_count, 4)

    def test_parametros_invalidos(self):
        for malo in ({"orden": "fecha"}, {"desde": 0}, {"desde": "2"},
                     {"desde": True}, {"orden": None}):
            with self.assertRaisesRegex(lector.ErrorCaptura, "orden_o_desde_invalido"):
                lector.leer({**self.peticion, **malo})
        self.osa.assert_not_called()

    def test_indice_malformado_detiene_la_captura(self):
        for malo in (self.indice((1, -10), (1, -20)),          # id repetido
                     self.indice((1, "ayer")),                 # antigüedad no entera
                     ["ok", "cuenta-simulada", 3, [[1, -10]]]):  # total no cuadra
            self.poner_respuestas(malo)
            with self.assertRaisesRegex(lector.ErrorCaptura, "respuesta_mail_invalida"):
                lector.leer({**self.peticion, "orden": "antiguos"})

    def test_una_fecha_futura_no_bloquea_el_buzon(self):
        # Revisión Codex (PR #240): con un tope de +24 h, este índice abortaba
        # la lectura entera aunque el correo 2 no estuviera entre los pedidos.
        self.poner_respuestas(
            self.indice((1, -3600), (2, 86401)),
            self.lectura(self.fila(1, "m1@example.invalid", "Antiguo")),
        )
        r = lector.leer({**self.peticion, "orden": "antiguos", "limite": 1})
        self.assertEqual([c["mail_id"] for c in r["correos"]], [1])
        self.assertEqual(r["total"], 2)

    def test_una_fecha_futura_cuenta_como_la_mas_reciente(self):
        self.poner_respuestas(
            self.indice((1, -3600), (2, 10 * 86400)),
            self.lectura(self.fila(2, "m2@example.invalid", "Futuro")),
        )
        r = lector.leer({**self.peticion, "orden": "recientes", "limite": 1})
        self.assertEqual([c["mail_id"] for c in r["correos"]], [2])

    def test_cuenta_distinta_entre_indice_y_lectura_detiene(self):
        self.poner_respuestas(
            self.indice((1, -10)),
            ["ok", "otra-cuenta", 1, [self.fila(1, "m1@example.invalid", "A")]])
        with self.assertRaisesRegex(lector.ErrorCaptura, "cuenta_cambiada"):
            lector.leer({**self.peticion, "orden": "antiguos"})

    def test_sin_orden_ni_desde_la_lectura_es_la_de_siempre(self):
        self.poner_respuestas(self.lectura(self.fila(5, "m5@example.invalid", "A")))
        r = lector.leer({**self.peticion, "limite": 1})
        self.assertNotIn("orden", r)
        self.assertEqual(self.osa.call_args.args[0][2], "metadatos")

    def test_el_indice_no_pide_asunto_remitente_ni_cuerpo(self):
        script = lector._SCRIPT.read_text(encoding="utf-8")
        rama = script[script.index('else if operacion is "indice" then'):]
        rama = rama[:rama.index("\t\telse\n")]
        self.assertIn("id of every message of buzonElegido", rama)
        self.assertIn("date received of every message of buzonElegido", rama)
        for campo in ("sender", "subject", "content", "message id"):
            self.assertNotIn(campo, rama)

    def test_el_indice_no_empareja_si_el_buzon_cambia_entre_medias(self):
        # Revisión Codex (PR #240): ids y fechas se piden por separado y se
        # emparejan por posición; con un correo que sale y otro que entra, el
        # recuento cuadra pero las fechas no. Los ids se piden antes y después.
        script = lector._SCRIPT.read_text(encoding="utf-8")
        rama = script[script.index('else if operacion is "indice" then'):]
        rama = rama[:rama.index("\t\telse\n")]
        antes = rama.index("set idsBuzon to id of every message of buzonElegido")
        fechas = rama.index("set fechasBuzon to date received of every message of buzonElegido")
        despues = rama.index("set idsDespues to id of every message of buzonElegido")
        self.assertLess(antes, fechas)
        self.assertLess(fechas, despues)
        self.assertIn('idsDespues is not idsBuzon then return my codificar({"buzon_cambiado"})', rama)
        self.assertLess(rama.index("buzon_cambiado"), rama.index("repeat with i from 1 to total"))

    def test_buzon_cambiado_es_un_error_estable(self):
        self.poner_respuestas(["buzon_cambiado"])
        with self.assertRaisesRegex(lector.ErrorCaptura, "buzon_cambiado"):
            lector.leer({**self.peticion, "orden": "antiguos"})


class NombresConTilde(unittest.TestCase):
    """v3.28.9 (prueba real 2026-11-23): Mail guardaba «Leer Después» en NFD
    y el config lo trae en NFC; con `isEqualToString:` a secas el lector daba
    `sin_buzon`. El AppleScript no corre fuera de macOS, así que se fija su
    texto: nombres de cuenta y buzón en NFC por los dos lados, identificadores
    sin normalizar."""

    def setUp(self):
        self.script = lector._SCRIPT.read_text(encoding="utf-8")

    def handler(self, nombre):
        inicio = self.script.index("on %s(" % nombre)
        return self.script[inicio:self.script.index("end %s" % nombre, inicio)]

    def test_premisa_nfc_y_nfd_son_el_mismo_texto_y_cadenas_distintas(self):
        import unicodedata
        nfc = unicodedata.normalize("NFC", "Leer Después")
        nfd = unicodedata.normalize("NFD", "Leer Después")
        self.assertNotEqual(nfc, nfd)
        self.assertEqual(unicodedata.normalize("NFC", nfd), nfc)

    def test_cuenta_y_buzon_se_comparan_en_forma_canonica(self):
        self.assertIn("my mismoNombre((name of unaCuenta) as text, nombreCuenta)",
                      self.script)
        self.assertIn("my mismoNombre((name of unBuzon) as text, nombreBuzon)",
                      self.script)
        self.assertNotIn("my exacto((name of", self.script)

    def test_mismo_nombre_solo_normaliza_nfc_en_los_dos_lados(self):
        cuerpo = self.handler("mismoNombre")
        self.assertEqual(cuerpo.count("precomposedStringWithCanonicalMapping()"), 2)
        self.assertIn("isEqualToString:", cuerpo)
        # Nada de comparaciones laxas: ni mayúsculas, ni NFKC, ni diacríticos.
        for laxo in ("caseInsensitive", "compare:", "Compatibility",
                     "DiacriticInsensitive", "localized"):
            self.assertNotIn(laxo, cuerpo)

    def test_identificadores_siguen_siendo_exactos(self):
        self.assertIn("my exacto(idCuenta, idCuentaEsperado)", self.script)
        self.assertIn("my exacto(inicioMid, finMid)", self.script)
        self.assertNotIn("precomposed", self.handler("exacto"))


class AvisoBloques(CapturaMailApp):
    """v3.28.22. Prueba real 2026-11-29: con scoring.bloques activo se leyeron
    los 401 cuerpos antes de puntuar el primer bloque. El lector no frena
    (un bloque puede traer hilos largos), pero avisa en la salida."""

    def config(self, texto):
        with open(os.path.join(self.base, "config.yaml"), "w", encoding="utf-8") as f:
            f.write(texto)

    def leer_cuerpos(self, n):
        filas = [self.fila(i, "<m%d@example.invalid>" % i, "Asunto %d" % i,
                           "cuerpo", "Texto de prueba del correo %d." % i)
                 for i in range(1, n + 1)]
        self.poner_respuestas(["ok", "cuenta-simulada", n, filas])
        return lector.leer(self.cuerpo(
            *[(i, "<m%d@example.invalid>" % i) for i in range(1, n + 1)]))

    @unittest.skipUnless(importlib.util.find_spec("yaml"),
                         "sin PyYAML no hay modo bloques: scoring lo exige")
    def test_avisa_si_se_piden_mas_cuerpos_que_el_bloque(self):
        self.config("scoring:\n  bloques: true\n  tamano_bloque: 2\n")
        r = self.leer_cuerpos(3)
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["correos"]), 3)
        self.assertEqual(r["aviso_bloques"]["cuerpos_pedidos"], 3)
        self.assertEqual(r["aviso_bloques"]["tamano_bloque"], 2)

    def test_sin_aviso_dentro_del_bloque_o_sin_bloques(self):
        for texto in ("scoring:\n  bloques: true\n  tamano_bloque: 3\n",
                      "scoring:\n  bloques: false\n  tamano_bloque: 2\n",
                      "scoring: [\n"):
            with self.subTest(texto=texto):
                self.config(texto)
                r = self.leer_cuerpos(3)
                self.assertTrue(r["ok"])
                self.assertNotIn("aviso_bloques", r)

    def test_sin_config_en_la_base_no_avisa(self):
        r = self.leer_cuerpos(12)
        self.assertTrue(r["ok"])
        self.assertNotIn("aviso_bloques", r)


if __name__ == "__main__":
    unittest.main()