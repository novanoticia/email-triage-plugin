"""Huecos que encontró la mutación en el saneado y en `limpiar-tmp`.

Cada test fija una frontera que se podía mover sin que fallara nada: qué se
quita como firma o cita (y, sobre todo, qué se conserva) y qué se borra de
tmp/. Correos inventados, tempfiles y sin red.
"""
import os
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock

from tests import DIR_SCRIPTS  # noqa: F401  (pone scripts/ en sys.path)
import triage_helpers as th

CUERPO = "Hola, necesito el informe firmado antes del viernes a mediodía"


def _tipos(texto, **kw):
    return th.cmd_sanitizar(texto, **kw)["cortes"]["tipos"]


class TestFirmaTrasGuiones(unittest.TestCase):
    def _es_firma(self, *lineas):
        r = th.cmd_sanitizar("\n".join((CUERPO, "--") + lineas))
        cortada = "firma" in r["cortes"]["tipos"]
        # O se va la firma entera, o no se pierde ni una línea.
        self.assertEqual(r["texto"], CUERPO if cortada else
                         "\n".join((CUERPO, "--") + lineas))
        self.assertEqual(r["cortes"]["caracteres"] > 0, cortada)
        return cortada

    def test_como_mucho_diez_lineas(self):
        datos = ["Puesto %s" % c for c in "ABCDEFGHIJ"]
        self.assertTrue(self._es_firma("Ana Prueba", *datos[:9]))
        self.assertFalse(self._es_firma("Ana Prueba", *datos))

    def test_el_nombre_tiene_como_mucho_seis_palabras(self):
        self.assertTrue(self._es_firma("Ana Prueba de la Torre Gil"))
        self.assertFalse(self._es_firma("Ana Prueba de la Torre Gil Ruiz"))

    def test_la_primera_linea_tiene_que_parecer_un_nombre(self):
        self.assertTrue(self._es_firma("Ana Prueba (Compras Norte)"))
        self.assertFalse(self._es_firma("Plazo: Martes"))
        self.assertFalse(self._es_firma("mañana cierra el plazo"))

    def test_una_pregunta_o_una_frase_no_son_firma(self):
        self.assertTrue(self._es_firma("Ana Prueba", "Grupo Inventado."))
        self.assertFalse(self._es_firma("Ana Prueba", "Llama mañana mismo."))
        self.assertFalse(self._es_firma("Ana Prueba", "¿Vienes el martes?"))

    def test_una_linea_de_mas_de_120_caracteres_no_es_firma(self):
        self.assertTrue(self._es_firma("Ana Prueba", "x" * 120))
        self.assertFalse(self._es_firma("Ana Prueba", "x" * 121))

    def test_un_reenvio_debajo_de_la_firma_se_conserva(self):
        self.assertFalse(self._es_firma(
            "Ana Prueba", "---------- Forwarded message ---------",
            "Reunión Anual"))


class TestCitas(unittest.TestCase):
    def test_firma_movil_con_cita_pegada_se_cuenta_por_separado(self):
        cita = " On Mon, Ana Prueba wrote: texto citado"
        r = _tipos(CUERPO + ". Sent from my iPhone" + cita)
        self.assertEqual(r, {"cita_sin_marcar": len(cita),
                             "firma_movil": len("Sent from my iPhone")})

    def test_mensaje_original_sin_cabecera_debajo(self):
        r = th.cmd_sanitizar(CUERPO + "\n-----Mensaje original-----\nTexto viejo")
        self.assertEqual(r["texto"], CUERPO)

    def test_atribucion_partida_en_las_dos_ultimas_lineas(self):
        r = th.cmd_sanitizar(CUERPO + "\n\nEl lun, 2 nov 2026 a las 10:00, Ana Prueba\n"
                             "<ana@example.invalid> escribió:")
        self.assertEqual(r["texto"], CUERPO)

    def test_atribucion_sin_fecha_solo_vale_con_la_cita_debajo(self):
        r = th.cmd_sanitizar(CUERPO + "\nEl lunes Ana escribió:\n> ¿Te viene bien?")
        self.assertEqual(r["texto"], CUERPO)
        for propio in ("El director escribió:\nNo se amplía el plazo",
                       "El director escribió: venid ya\n> llevad el informe"):
            with self.subTest(propio):
                r = th.cmd_sanitizar(CUERPO + "\n" + propio)
                self.assertEqual(r["texto"], CUERPO + "\n" + propio)
                self.assertEqual(r["cortes"]["caracteres"], 0)

    def _conserva(self, *lineas):
        r = th.cmd_sanitizar("\n".join((CUERPO,) + lineas))
        self.assertEqual(r["texto"], "\n".join((CUERPO,) + lineas))
        self.assertEqual(r["cortes"]["caracteres"], 0)

    def _corta(self, *lineas):
        self.assertEqual(th.cmd_sanitizar("\n".join((CUERPO,) + lineas))["texto"], CUERPO)

    def test_una_frase_partida_que_acaba_en_escribio_es_texto_propio(self):
        self._conserva("El 3 de mayo cierra el plazo", "y el director escribió:",
                       "No hay prórroga")

    def test_un_correo_que_solo_es_cita_no_se_vacia(self):
        texto = "-----Mensaje original-----\n    > Falta el informe firmado"
        r = th.cmd_sanitizar(texto)
        self.assertEqual(r["texto"].split(), texto.split())
        self.assertEqual(r["cortes"]["caracteres"], 0)

    def test_una_raya_sin_de_debajo_no_corta_lo_propio(self):
        self._conserva("______", "Asunto: presupuesto", "Fecha: 3 may 2026")

    def test_de_con_guion_bajo_al_final_no_es_una_raya(self):
        self._conserva("De: ana_", "Asunto: presupuesto", "Para: b@example.invalid", "Gracias")

    def test_dos_cabeceras_incompletas_no_suman_una(self):
        de, para, enviado = "De: Ana", "Para: b@example.invalid", "Enviado: 3 may 2026"
        self._corta(de, enviado, para, "Asunto: presupuesto", "Texto viejo")
        self._conserva(de, enviado, para, "De: Luis", "Asunto: presupuesto", "Gracias")

    def test_la_cabecera_llega_a_nueve_lineas(self):
        fin = ("Enviado: 3 may 2026", "Para: b@example.invalid", "Asunto: presupuesto", "Texto")
        cc = ("Cc: c@example.invalid",)
        self._corta("De: Ana", *cc * 5, *fin)
        self._conserva("De: Ana", *cc * 6, *fin)

    def test_un_reenvio_citado_es_parte_de_la_cita(self):
        self._corta("> ---------- Mensaje reenviado ---------", "> uno", "> dos", "> tres")

    def test_cita_justo_debajo_de_mensaje_original(self):
        r = _tipos("hola\n-----Mensaje original-----\n    > cita\nhola")
        self.assertEqual(list(r), ["cita_marcada"])


class TestFronterasSanitizar(unittest.TestCase):
    def test_presupuesto_por_defecto_y_valores_invalidos(self):
        largo = "palabra " * 300
        for kw in ({}, {"max_chars": True}, {"max_chars": "20"}, {"max_chars": 0}):
            with self.subTest(kw):
                r = th.cmd_sanitizar(largo.replace(" ", "-"), **kw)
                self.assertEqual(r["longitud_final"], 1500)
        self.assertEqual(th.cmd_sanitizar(largo, max_chars=1)["texto"], "")

    def test_solo_se_marca_recortado_lo_que_no_cabe(self):
        self.assertEqual(th.cmd_sanitizar("a" * 40, max_chars=40)["texto"], "a" * 40)
        self.assertEqual(th.cmd_sanitizar("a" * 41, max_chars=40)["texto"],
                         "a" * 40 + " [truncado]")

    def test_el_tope_de_entrada_es_inclusivo(self):
        justo = "a" * th.MAX_ENTRADA_SANITIZAR
        r = th.cmd_sanitizar(justo, asunto=justo, remitente=justo)
        self.assertFalse(r["entrada_recortada"])

    def test_cuerpo_minimo_legible(self):
        self.assertEqual(th.cmd_sanitizar("a" * 30)["etiqueta"], "[texto limpio]")
        self.assertEqual(th.cmd_sanitizar("a" * 29)["etiqueta"], "[cuerpo no legible]")

    def test_cuerpo_corrupto_por_encima_del_40_por_ciento(self):
        self.assertEqual(th.cmd_sanitizar("a" * 60 + "#" * 40)["etiqueta"], "[texto limpio]")
        self.assertEqual(th.cmd_sanitizar("a" * 59 + "#" * 41)["etiqueta"], "[cuerpo corrupto]")

    def test_el_ancla_son_seis_palabras_por_extremo(self):
        r = th.cmd_sanitizar("uno dos tres cuatro cinco seis siete ocho nueve")
        self.assertEqual(r["ancla_extracto"], {
            "inicio": "uno dos tres cuatro cinco seis",
            "fin": "cuatro cinco seis siete ocho nueve"})


class TestEco(unittest.TestCase):
    ANCLA = {"inicio": "a b c d e f", "fin": "u v w x y z"}

    def _eco(self, ancla=None, **eco):
        return th.eco_coincide({**self.ANCLA, **eco}, {**self.ANCLA, **(ancla or {})})

    def test_ventana_de_dos_palabras_de_margen(self):
        self.assertTrue(self._eco(inicio="1 2 3 4 a b c d"))
        self.assertFalse(self._eco(inicio="1 2 3 4 5 a b c d"))

    def test_las_tres_ultimas_exactas_solo_valen_al_final(self):
        self.assertTrue(self._eco(fin="1 2 x y z"))
        self.assertFalse(self._eco(fin="1 2 3 y z"))
        self.assertFalse(self._eco(inicio="1 2 d e f"))

    def test_dos_palabras_y_la_marca_solo_valen_al_final(self):
        marcada = {k: v + " [truncado]" for k, v in self.ANCLA.items()}
        self.assertTrue(self._eco(marcada, fin="1 2 3 y z [truncado]"))
        self.assertFalse(self._eco(marcada, inicio="1 2 3 e f [truncado]"))

    def test_un_extremo_que_no_es_texto_no_coincide(self):
        self.assertFalse(self._eco({"inicio": None}, inicio=""))
        self.assertFalse(self._eco({"inicio": ""}, inicio=None))


class TestLimpiarTmp(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = os.path.join(d.name, "tmp")
        os.mkdir(self.tmp, 0o700)
        # Reloj parado: el resultado no depende de lo que tarde el test.
        self.ahora = datetime(2026, 11, 22, 10, 15, tzinfo=timezone.utc)
        reloj = mock.Mock(wraps=datetime)
        reloj.now.return_value = self.ahora
        for p in (mock.patch.dict(os.environ, {th.ENV_BASE_ESTADO: d.name}),
                  mock.patch.object(th, "datetime", reloj)):
            p.start()
            self.addCleanup(p.stop)

    def _entrada(self, nombre, edad, carpeta=False):
        ruta = os.path.join(self.tmp, nombre)
        os.mkdir(ruta) if carpeta else open(ruta, "w").close()
        os.utime(ruta, (self.ahora.timestamp() - edad,) * 2)
        return ruta

    def test_el_margen_se_mide_en_horas_exactas(self):
        viejo = self._entrada("viejo", 1000 * 3600 + 1)
        nuevo = self._entrada("nuevo", 1000 * 3600 - 1)
        r = th.cmd_limpiar_tmp(1000)
        self.assertEqual((r["borrados"], r["recientes"]), (1, 1))
        self.assertFalse(os.path.exists(viejo))
        self.assertTrue(os.path.exists(nuevo))

    def test_el_margen_maximo_es_un_ano(self):
        self.assertTrue(th.cmd_limpiar_tmp(8760)["ok"])
        self.assertFalse(th.cmd_limpiar_tmp(8761)["ok"])

    def test_dry_run_no_quita_una_carpeta_vacia(self):
        carpeta = self._entrada("vacia", 48 * 3600, carpeta=True)
        th.cmd_limpiar_tmp(12, dry_run=True)
        self.assertTrue(os.path.isdir(carpeta))
        th.cmd_limpiar_tmp(12)
        self.assertFalse(os.path.exists(carpeta))

    def test_no_entra_en_una_carpeta_cambiada_a_mitad(self):
        carpeta = self._entrada("c", 0, carpeta=True)
        dentro = self._entrada("c/viejo", 48 * 3600)
        otra = os.stat(self.tmp)      # otro inodo que el de la carpeta
        with mock.patch.object(th.os, "fstat", return_value=otra):
            r = th.cmd_limpiar_tmp(12)
        self.assertTrue(os.path.exists(dentro))
        self.assertEqual([e["ruta"] for e in r["errores"]], [carpeta])

    def test_un_estado_inseguro_es_un_error_y_no_una_excepcion(self):
        with mock.patch.object(th, "ruta_estado",
                               side_effect=th.EstadoTemporalInseguro("no es tuyo")):
            r = th.cmd_limpiar_tmp()
        self.assertIs(r["ok"], False)
        self.assertIn("no es tuyo", r["error"])


if __name__ == "__main__":
    unittest.main()
