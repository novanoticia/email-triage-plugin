"""Filtro de privacidad: separadores tipográficos y caracteres que no se ven (v3.28.24).

Con `datos_bancarios: true`, un IBAN o una tarjeta escritos con raya, puntos,
« - » o en ancho completo se enviaban a la capa externa; también un término
partido por un carácter que no se ve y no es de la categoría Cf. El filtro solo
puede retener más: lo que ya retenía la v3.28.23 se sigue reteniendo. Datos inventados.
"""
import random
import time
import unicodedata
import unittest

import clasificadores as nc
import leer_mailapp as lm
import triage_helpers as th

IBAN, TARJETA = "ES91 2100 0418 4502 0005 1332", "4111 1111 1111 1111"
TEXTO = "Nota de un taller ficticio del martes, con los datos que pediste: "
SEPARADORES = (" ", "-", "\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2212",
               ".", "\u00b7", " - ", " \u2013 ", "\u00a0\u2014\u00a0")
# No se ven y no son Cf. Los de HUECOS se ven como un espacio.
SIN_ANCHO = ("\u034f", "\u17b4", "\u180b", "\ufe0f", "\U000e0100")
HUECOS = ("\u115f", "\u1160", "\u2800", "\u3164", "\uffa0")


def ancho_completo(texto):
    return "".join(chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else c for c in texto)


def con_control(cifras):
    """Añade el dígito que cumple Luhn: así decide la forma, no el azar."""
    return next(cifras + c for c in "0123456789" if th._luhn(cifras + c))


def agrupar(cifras, grupos, sep):
    partes, i = [], 0
    for n in grupos:
        partes.append(cifras[i:i + n])
        i += n
    return sep.join(partes)


def bancario(texto):
    return th.contiene_dato_privado((texto,), (), True)


def con_termino(texto, termino="Lucía Ferrándiz"):
    terminos, _ = th.privacidad_externos(
        {"filtros": {"no_enviar_a_externos": {"terminos": [termino]}}})
    return th.contiene_dato_privado((texto,), terminos, False)


def retenido(asunto, cuerpo):
    """El camino real: lector, `preparar` y el filtro previo al envío."""
    limpio = lm._saneado([1, "a@example.invalid", "ana@example.invalid", asunto,
                          "2026-12-29", "cuerpo", cuerpo], 1500)
    estado = nc.preparar({"perfil_minimo": "Perfil ficticio.", "emails": [
        {"id": "1", "asunto": limpio["asunto"], "remitente": limpio["remitente"],
         "cuerpo": limpio["texto"]}]})["emails"][0]["estado"]
    return nc.privado(estado, ((), True))


class TestDatosBancarios(unittest.TestCase):
    def test_se_retiene_con_cualquier_separador_habitual(self):
        for sep in SEPARADORES:
            for nombre, dato in (("IBAN", IBAN), ("tarjeta", TARJETA)):
                with self.subTest(separador=ascii(sep), dato=nombre):
                    d = dato.replace(" ", sep)
                    self.assertTrue(retenido("Datos", TEXTO + d), "cuerpo")
                    self.assertTrue(retenido("Pago " + d, TEXTO), "asunto")

    def test_separadores_mezclados_y_texto_pegado(self):
        for dato in ("ES91 2100\u20130418.4502 - 0005 1332",
                     "(4111\u20131111\u20131111\u20131111)", "4111.1111.1111.1111.",
                     "4111\u20131111\u20131111\u20131111 \u2013 12/30",
                     "ref. 30\u20134111\u20131111\u20131111\u20131111"):
            with self.subTest(dato=dato):
                self.assertTrue(bancario("Pago " + dato + " gracias"))

    def test_cada_red_con_su_agrupacion_impresa(self):
        """Prefijos y grupos de baymard.com/checkout-usability/credit-card-patterns;
        los de Mir (2200) y las longitudes, de «Payment card number» (Wikipedia)."""
        for grupos, prefijos in (
                ((4, 4, 4, 4), ("4000", "5100", "5599", "5018", "5893", "6011", "6759", "6200",
                                "3528", "3589", "2221", "2720", "2200")),
                ((4, 4, 4, 4, 3), ("4000", "5018", "6759", "6200")),
                ((4, 4, 5), ("5018", "6759")), ((4, 6, 5), ("3400", "3782", "5018", "6759")),
                ((4, 6, 4), ("3000", "3056", "3095", "3600", "3800", "3900")),
                ((6, 13), ("6200",))):
            for prefijo in prefijos:
                cifras = con_control(prefijo + "0" * (sum(grupos) - 5))
                for sep in SEPARADORES:
                    with self.subTest(prefijo=prefijo, grupos=grupos, separador=ascii(sep)):
                        self.assertTrue(bancario("Pago %s." % agrupar(cifras, grupos, sep)))

    def test_control_referencias_con_forma_de_tarjeta(self):
        """Cumplen Luhn y se agrupan como una tarjeta, pero empiezan por un año
        o por un prefijo que no va con esa agrupación."""
        casos = [(str(a), g) for a in range(2020, 2030) for g in (
            (4, 6, 4), (4, 6, 5), (4, 4, 4, 4), (4, 4, 5), (4, 4, 4, 2), (4, 4, 4, 4, 2),
            (4, 4, 4, 4, 3))]
        casos += [("4000", (4, 6, 4)), ("4000", (4, 6, 5)), ("4000", (4, 4, 5)),
                  ("4000", (4, 4, 4, 2)), ("3700", (4, 4, 4, 4)), ("4000", (6, 13))]
        for prefijo, grupos in casos:
            cifras = con_control(prefijo + "0" * (sum(grupos) - 5))
            for sep in (".", "\u00b7", "\u2013", "\u2014", " - "):
                if grupos == (6, 13) and bancario(cifras[6:]):
                    continue
                with self.subTest(prefijo=prefijo, grupos=grupos, separador=ascii(sep)):
                    self.assertFalse(bancario("Ref. %s." % agrupar(cifras, grupos, sep)))

    def test_se_retiene_en_ancho_completo(self):
        for dato in (IBAN, TARJETA, IBAN.replace(" ", ""), TARJETA.replace(" ", "-"),
                     TARJETA.replace(" ", ".")):
            with self.subTest(dato=dato):
                self.assertTrue(retenido("Datos", TEXTO + ancho_completo(dato)))

    def test_se_retiene_partido_por_lo_que_no_se_ve(self):
        for ch in SIN_ANCHO + HUECOS:
            for dato in (IBAN.replace(" ", ch), TARJETA.replace(" ", ch),
                         "41" + ch + "11 1111 1111 1111"):
                with self.subTest(caracter=ascii(ch), dato=ascii(dato)):
                    self.assertTrue(bancario(dato))
                    self.assertTrue(bancario(dato + "\u00b2"))

    def test_control_los_numeros_corrientes_no_se_retienen(self):
        """Los primeros cumplen Luhn al juntar las cifras: los salva la
        agrupación, no el azar."""
        casi = ("29.12.2026 \u2013 31.12.2020", "2.345.678.901.239",
                "600123456 \u2013 600123452", "600.123.456 - 600.123.452",
                "34.600.123.456.789.00", "2026-0001 \u2013 2026-0001",
                "2023\u20132024 \u2013 2024\u20132027", "2234-5678 - 2234-5676")
        for dato in casi:
            self.assertTrue(th._luhn("".join(c for c in dato if c.isdigit())), dato)
        for dato in casi + ("29.12.2026 a las 10.30", "1.234.567,89 euros", "192.0.2.15",
                            "2024\u20132026", IBAN[:-1] + "3", TARJETA[:-1] + "2"):
            for forma in (dato, dato.replace(" ", "\u00a0")):
                with self.subTest(dato=ascii(forma)):
                    self.assertFalse(retenido("Datos", TEXTO + forma))

    def test_lo_que_ya_se_retenia_se_sigue_reteniendo(self):
        """NFKC pega «ª», «²» o «№» al número; por eso se suma y no sustituye."""
        for dato in ("\u00aa" + IBAN, "\u2116" + IBAN, IBAN + "\u00b2", TARJETA + "\u00b2",
                     "\u2460" + TARJETA, "41 11 11 11 11 11 11 11"):
            with self.subTest(dato=dato):
                self.assertTrue(bancario(dato))


class TestTerminos(unittest.TestCase):
    def test_partido_por_un_caracter_que_no_se_ve(self):
        for ch in ("\u200b",) + SIN_ANCHO + HUECOS:
            with self.subTest(caracter=ascii(ch)):
                self.assertTrue(con_termino("Nota de Luc%sía Ferrándiz" % ch))
                self.assertTrue(con_termino("Nota de Lucía Ferrándiz", "Luc%sía Ferrándiz" % ch))

    def test_hueco_en_lugar_del_espacio(self):
        for ch in HUECOS:
            with self.subTest(caracter=ascii(ch)):
                self.assertTrue(con_termino("Nota de Luc\ufe0fía%sFerrándiz" % ch))
                self.assertTrue(con_termino("Lucía Ferrándiz", "Lucía%sFerrándiz" % ch))

    def test_lo_que_ya_se_retenia_se_sigue_reteniendo(self):
        """Quitar el carácter sin más pegaría las palabras y soltaría el correo."""
        for ch in ("\u180b", "\u2800", "\ufe0f"):
            with self.subTest(caracter=ascii(ch)):
                self.assertTrue(con_termino("Para Lucía%sFerrándiz" % ch, "Lucía"))

    def test_control_sigue_siendo_palabra_completa(self):
        for texto in ("Lucianas del barrio", "Nota de Lucía\u3164Pérez", "\u3164\u2800\ufe0f"):
            with self.subTest(texto=ascii(texto)):
                self.assertFalse(con_termino(texto))
        self.assertFalse(con_termino("Un texto cualquiera", "\u3164\u3164\u3164"))


def sin_luhn(sep, cifras):
    """Cifras sueltas, sin repetición, en las que ninguna ventana de 13 a 19
    cumple Luhn: obliga a probarlas todas."""
    azar, v = random.Random(1), []
    while len(v) < cifras:
        for c in azar.sample("23456789", 8):
            cola = "".join(v[-18:]) + c
            if not any(th._luhn(cola[-n:]) for n in range(13, len(cola) + 1)):
                v.append(c)
                break
        else:
            del v[-5:]
    return sep.join(v)


class TestTiempo(unittest.TestCase):
    def test_100000_caracteres_con_0_1_y_10_terminos(self):
        """U+FDFA se expande a 18 caracteres al normalizar; las cifras sin Luhn
        obligan a probar todas las ventanas. Suele tardar 0,3 s o menos."""
        largo = 100_000
        trozos = ("2.2.\u3164", "4.4\u28004.", "2.2.", "4 - ", "4111\u2013", "4000.0000.",
                  "ES91 - ", "ES00.", "\uff25\uff33\uff19\uff11.", "4\u3164", "1.", "3 ", "4111 ", "a ",
                  "4" * 19 + ".", "\u0315\u0300", "\ufdfa", "\ufdfa\u3164")
        textos = {ascii(t): t * (largo // len(t)) for t in trozos}
        for inicio, resto in (("\uff12\u3164", "2.2."), ("\uff14\u3164", "\ufdfa"),
                              ("\ufdfa\u200b\u3164", "\ufdfa")):
            textos["revisor " + ascii(inicio + resto)] = (inicio + resto * largo)[:largo]
        textos["todos distintos"] = "\uff14\u3164" + "".join(map(chr, range(0x10000, 0x10000 + largo)))
        for sep in (" ", ".", "-"):
            textos["sin Luhn %r" % sep] = "\uff12\u3164\u00aa\ufe0f" + sin_luhn(sep, 49_990)
        # Trozos de U+FDFA que están miles de veces, nunca como palabra completa.
        trozo = unicodedata.normalize("NFKC", "\ufdfa")
        diez = ("lucia", "a a") + tuple(trozo[i:i + 6] for i in range(1, 9))
        for nombre, texto in textos.items():
            for terminos in ((), diez[:1], diez):
                with self.subTest(texto=nombre, terminos=len(terminos)):
                    tiempos = []
                    for _ in range(3):      # el mejor de tres: el equipo puede ir cargado
                        t = time.process_time()
                        th.contiene_dato_privado((texto,), terminos, True)
                        tiempos.append(time.process_time() - t)
                        if tiempos[-1] < 0.4:
                            break
                    self.assertLess(min(tiempos), 0.8)


if __name__ == "__main__":
    unittest.main()
