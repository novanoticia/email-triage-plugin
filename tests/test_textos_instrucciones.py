"""Instrucciones que las sesiones simuladas leyeron de dos maneras (v3.28.26).

32 sesiones ficticias, 2026-12: `gate-cuerpo` «preferente» que nadie ejecutó,
la ficha completa «reservada» que se tomó por permiso y «dejar en» una carpeta
donde el correo no estaba. Es doctrina, no mecanismo: el test fija que la
redacción ambigua no vuelva.
"""
import glob
import os
import re
import unittest

from tests import DIR_SCRIPTS

SKILL = os.path.dirname(DIR_SCRIPTS)


def leer(*p):
    with open(os.path.join(SKILL, *p), encoding="utf-8") as f:
        return f.read()


def plano(t):
    return " ".join(t.split())


class TestTextosInstrucciones(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = leer("SKILL.md")
        cls.p = plano(cls.skill)
        i = cls.skill.index("### 4.D")
        cls.d = plano(cls.skill[i:cls.skill.index("### 4.E", i)])

    def fila(self, inicio):
        return next(l for l in self.skill.splitlines() if l.startswith(inicio))

    def test_gate_cuerpo_es_opcional_y_sigue_documentado(self):
        self.assertIn("**Opcional**: `gate-cuerpo`", self.d)
        self.assertNotIn("Vía preferente", self.d)
        self.assertIn('triage_helpers.py" gate-cuerpo <', self.d)
        self.assertIn("`umbral_min_cuerpo` es informativo", self.d)
        self.assertNotIn("Pasa `umbral_review`", self.d)

    def test_no_se_lee_el_cuerpo_de_los_ignorados(self):
        self.assertIn("**Remitente en `remitentes_ignorar`**: no leas su cuerpo", self.d)

    def test_un_ignorado_solo_se_mueve_si_la_persona_lo_pide(self):
        ign = self.d[self.d.index("- **Remitente en"):self.d.index("- **Los demás**")]
        for trozo in ("se queda donde está", "en una línea aparte",
                      "fuera de las preguntas por nivel", "un «sí a todo» no lo mueve",
                      "solo una petición expresa", "como regla manual (4.I)"):
            self.assertIn(trozo, ign)

    def test_el_cuerpo_solo_se_lee_si_la_config_lo_permite(self):
        self.assertIn("**Qué cuerpos se leen:**", self.d)
        demas = self.d[self.d.index("- **Los demás**"):self.d.index("**Opcional**")]
        condicion, orden = demas.split("léelo", 1)
        self.assertIn("si `puntuacion.leer_cuerpo: true` y hay extracto saneado", condicion)
        self.assertIn("4.H", orden)
        self.assertIn("Si no, usa solo asunto y remitente", orden)
        self.assertIn("no mira `puntuacion.leer_cuerpo`", self.d)

    def test_una_sola_regla_de_cobertura(self):
        self.assertIn("en cada correo, evalúa todos los que tengan `activo: true`", self.p)
        self.assertIn("Evalúa **todos** los criterios activos", self.p)
        for t in (self.p, plano(leer("references", "criterios-catalogo.md"))):
            self.assertNotIn("cuando el correo lo amerita", t)
        self.assertNotIn("el resto contextual", self.p)
        self.assertNotIn("Evaluar todos los que tengan", self.p)
        self.assertIn("Excepciones: el modo veloz", self.p)
        self.assertIn("los correos sin cuerpo evaluable", self.p)
        self.assertNotIn("13 criterios core", self.d)

    def test_el_comentario_del_config_dice_la_misma_regla(self):
        cfg = plano(leer("config.yaml").replace("\n#", "\n"))
        self.assertNotIn("contexto lo amerita", cfg)
        self.assertIn('Se evalúan todos los que tengan "activo: true"', cfg)
        self.assertIn("en modo veloz, solo los 13", cfg)

    # Criterio del mantenedor (PR 252): la ficha no sale sola en ningún tier.
    def test_la_ficha_completa_solo_con_detalle(self):
        ref = plano(leer("references", "interfaz-revision.md"))
        self.assertIn("`REPLY_NEEDED` va en la tabla como los demás", ref)
        self.assertIn("la ficha completa de 4.F sale solo si la persona pide `detalle #N`", ref)
        self.assertIn("**ficha completa**, solo con `detalle #N`", ref)
        k = plano(self.skill[self.skill.index("### 4.K"):self.skill.index("### 4.J")])
        self.assertIn("4.F: esa ficha sale solo con `detalle #N`, también en `REPLY_NEEDED`", k)
        g = plano(self.skill[self.skill.index("### 4.G"):self.skill.index("### 4.K")])
        self.assertIn("Un correo a la vez, con su fila de 4.K", g)
        for t in (ref, k):
            self.assertNotIn("siempre con la ficha", t)
            self.assertNotIn("la lleva siempre", t)
            self.assertNotIn("modo veloz", t)
            self.assertNotIn("se reserva para `REPLY_NEEDED`", t)

    def test_en_rutina_lectura_aplicada_no_se_mueve(self):
        t = leer("references", "modo-rutina.md")
        i = t.index("- **Mover**")
        mover = plano(t[i:t.index("**Nota de diseño**", i)])
        self.assertIn("`score_final >= rutina.umbral_mover`", mover)
        self.assertIn("con `lectura_aplicada` no se mueve, aunque lo supere", mover)

    def test_reading_later_no_se_mueve(self):
        fila = self.fila("| **READING_LATER** |")
        self.assertIn("**No se mueve**: se queda donde está", fila)
        self.assertNotIn("carpetas.pendiente", fila)

    def test_cuerpo_no_legible_incluye_los_textos_cortos(self):
        fila = self.fila("| `[cuerpo no legible]` |")
        self.assertIn("Menos de 30 caracteres útiles, salvo tres o más palabras", fila)
        self.assertIn("sin HTML ni etiquetas", fila)
        self.assertIn("`[cuerpo no legible — HTML sin texto plano]`", fila)

    def test_ruta_del_desglose_con_su_condicion(self):
        i = self.skill.index("**Ruta del desglose**")
        regla = plano(self.skill[i:self.skill.index("**Bloques**", i)])
        cabecera, conservado, temporal, resto = regla.split(" - ")
        self.assertIn("siempre con `--desglose-append`", cabecera)
        self.assertIn("también en simulación", conservado)
        self.assertIn("en ejecución real", temporal)
        self.assertIn("`telemetria.guardar_desglose: true` o `scoring.bloques: true`", conservado)
        self.assertIn("~/.email-triage/desgloses/<session_id>.jsonl", conservado)
        self.assertIn("Solo `telemetria.guardar_vector: true`", temporal)
        self.assertIn("~/.email-triage/tmp/desglose-<session_id>.jsonl", temporal)
        self.assertIn("lo barre `limpiar-tmp`", temporal)
        self.assertIn("no hace falta", resto)

    def test_las_referencias_remiten_a_la_regla_del_desglose(self):
        ref = plano(leer("references", "paso-5b-telemetria.md"))
        self.assertIn("Vale solo cuando el PASO 4 no pide desglose", ref)
        self.assertIn("en la ruta que fija el PASO 4", ref)
        self.assertIn("lo barre `limpiar-tmp`", ref)
        self.assertNotIn("desglose-<session_id>", ref)
        self.assertNotIn("desgloses/<session_id>", ref)

    def test_la_excepcion_de_simulacion_nombra_los_dos_casos(self):
        linea = self.fila("- En modo simulación, NUNCA")
        self.assertIn("`guardar_desglose` o `bloques`", linea)
        self.assertIn("`telemetria.guardar_desglose` o `scoring.bloques`",
                      plano(leer("references", "modo-simulacion.md")))

    def test_nadie_manda_borrar_el_desglose_a_mano(self):
        rutas = [os.path.join(SKILL, "SKILL.md")]
        rutas += sorted(glob.glob(os.path.join(SKILL, "references", "*.md")))
        for ruta in rutas:
            for frase in re.split(r"[.;:]\s", plano(leer(ruta))):
                with self.subTest(fichero=os.path.basename(ruta), frase=frase[:80]):
                    self.assertNotRegex(
                        frase, r"(?i)\b(borra|borrar|bórral[oa]|elimina|eliminar|rm)\b.*desglose")


class TestVersion32828(unittest.TestCase):
    """v3.28.28: cuatro textos que ya no eran ciertos y la regla del nombre."""

    @classmethod
    def setUpClass(cls):
        cls.skill = leer("SKILL.md")
        cls.sim = leer("references", "salidas-por-modo.md")

    def test_reading_later_no_dice_que_se_dejan_en_pendiente(self):
        for t in (self.skill, self.sim):
            linea = next(l for l in t.splitlines() if l.startswith("   🔵 READING_LATER: N correos →"))
            self.assertNotIn("[pendiente]", linea)
            self.assertIn("donde están", linea)

    def test_los_catalogos_dicen_lo_mismo(self):
        for idioma, prohibido in (("es", "[pendiente]"), ("en", "[pending]"), ("fr", "[en attente]")):
            lineas = [l for l in leer("i18n", idioma + ".yaml").splitlines() if "🔵 READING_LATER" in l and "→" in l]
            self.assertEqual(len(lineas), 2, idioma)
            for l in lineas:
                self.assertNotIn(prohibido, l)

    def test_el_nombre_rellenado_en_un_masivo_no_suma(self):
        fila = next(l for l in self.skill.splitlines() if l.startswith("| `mencion_directa_boost`"))
        for trozo in ("| +3 |", "envío masivo", "saludo", "no cuenta", "`sender_bulk_penalizacion`",
                      "remitente está exento", "se dirige a esa persona en concreto"):
            self.assertIn(trozo, fila)

    def test_criterio_19_y_ensayo_p3_estan_al_dia(self):
        self.assertNotIn("pendiente de decisión", leer("references", "criterios-catalogo.md"))
        p3 = plano(leer("references", "ensayo-p3.md"))
        self.assertIn("empeora", p3)
        self.assertIn("No recomiendes activarlo", p3)


if __name__ == "__main__":
    unittest.main()
