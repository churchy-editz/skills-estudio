"""Tests de scripts/html_a_docx.py con los dos ejemplos de examples/.

Ejecutar desde la carpeta creador-apuntes (o la raíz del repo):
    python -m unittest discover -s skills/creador-apuntes/tests -v
También funcionan con pytest.
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from docx import Document

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "html_a_docx.py"
EJEMPLOS = sorted((RAIZ / "examples").glob("apuntes-*.html"))
ETIQUETAS = {"DEFINICIÓN": "def", "EJEMPLO": "ejemplo", "OJO": "ojo", "DATO CLAVE": "clave", "LA IDEA": "idea"}
PLANTILLA_PROBLEMAS = RAIZ / "assets" / "plantilla-problemas.html"

_spec = importlib.util.spec_from_file_location("html_a_docx", SCRIPT)
html_a_docx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(html_a_docx)


def _relleno(celda) -> str | None:
    valores = celda._tc.xpath("./w:tcPr/w:shd/@w:fill")
    return valores[0].upper() if valores else None


def _cajas(doc) -> list:
    """Tablas de una celda cuya primera línea es una etiqueta de caja."""
    cajas = []
    for tabla in doc.tables:
        if len(tabla.rows) == 1 and len(tabla.columns) == 1:
            celda = tabla.cell(0, 0)
            etiqueta = celda.paragraphs[0].text.strip()
            if etiqueta in ETIQUETAS:
                cajas.append((ETIQUETAS[etiqueta], celda))
    return cajas


class TestEjemplos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.docs = {}
        cls.htmls = {}
        for html in EJEMPLOS:
            salida = Path(cls.tmp.name) / f"{html.stem}.docx"
            html_a_docx.convertir(html, salida)
            cls.docs[html.stem] = Document(str(salida))
            cls.htmls[html.stem] = html.read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_hay_tres_ejemplos(self):
        self.assertEqual(len(EJEMPLOS), 3, EJEMPLOS)

    def test_titulos_con_estilo_de_word(self):
        for nombre, doc in self.docs.items():
            with self.subTest(ejemplo=nombre):
                estilos = [p.style.name for p in doc.paragraphs if p.text.strip()]
                self.assertEqual(estilos.count("Heading 1"), 1)
                self.assertGreaterEqual(estilos.count("Heading 2"), 1)
                h2_html = len(re.findall(r"<h2\b", self.htmls[nombre]))
                self.assertEqual(estilos.count("Heading 2"), h2_html)

    def test_hay_tablas_de_contenido(self):
        for nombre, doc in self.docs.items():
            with self.subTest(ejemplo=nombre):
                multicelda = [t for t in doc.tables if len(t.rows) * len(t.columns) > 1]
                self.assertGreaterEqual(len(multicelda), 1)

    def test_cajas_con_etiqueta_y_color_de_la_paleta(self):
        for nombre, doc in self.docs.items():
            with self.subTest(ejemplo=nombre):
                html = self.htmls[nombre]
                cajas_html = re.findall(r'class="caja (def|ejemplo|ojo|clave|idea)"', html)
                cajas_docx = _cajas(doc)
                self.assertEqual(sorted(t for t, _ in cajas_docx), sorted(cajas_html))
                paleta = html_a_docx.leer_paleta(html)
                for tipo, celda in cajas_docx:
                    color = paleta[html_a_docx.COLOR_CAJA.get(tipo, tipo)]
                    esperado = html_a_docx.mezcla(color, paleta["fondo"])
                    self.assertEqual(_relleno(celda), esperado, f"caja {tipo}")
                    self.assertGreater(len(celda.paragraphs), 1, f"caja {tipo} sin contenido")

    def test_no_se_pierde_texto(self):
        for nombre, doc in self.docs.items():
            with self.subTest(ejemplo=nombre):
                texto = " ".join(p.text for p in doc.paragraphs)
                for tabla in doc.tables:
                    for fila in tabla.rows:
                        texto += " " + " ".join(c.text for c in fila.cells)
                texto = re.sub(r"\s+", " ", texto)
                for frase in re.findall(r"<p>([^<]{20,})</p>", self.htmls[nombre]):
                    self.assertIn(re.sub(r"\s+", " ", frase.strip()), texto)

    def test_listas_numeradas_reinician(self):
        doc = self.docs["apuntes-hemostasia"]
        num_ids = {
            p._p.xpath("./w:pPr/w:numPr/w:numId/@w:val")[0]
            for p in doc.paragraphs
            if p.style.name == "List Number" and p._p.xpath("./w:pPr/w:numPr/w:numId/@w:val")
        }
        self.assertEqual(len(num_ids), 2, "pasos y cadena deben numerarse por separado")

    def test_linea_de_tiempo_es_tabla(self):
        doc = self.docs["apuntes-transicion"]
        hitos = len(re.findall(r'class="fecha"', self.htmls["apuntes-transicion"]))
        tablas = [t for t in doc.tables if t.cell(0, 0).text == "Fecha"]
        self.assertEqual(len(tablas), 1)
        self.assertEqual(len(tablas[0].rows), hitos + 1)

    def test_ejemplos_con_paleta_y_estructura_distintas(self):
        a = html_a_docx.leer_paleta(self.htmls["apuntes-hemostasia"])
        b = html_a_docx.leer_paleta(self.htmls["apuntes-transicion"])
        self.assertNotEqual(a["def"], b["def"])
        self.assertNotEqual(a["fuente"], b["fuente"])
        self.assertIn('class="pasos"', self.htmls["apuntes-hemostasia"])
        self.assertIn('class="linea-tiempo"', self.htmls["apuntes-transicion"])



def _texto_docx(doc) -> str:
    """Texto de párrafos y tablas, también de las tablas anidadas en celdas."""
    partes = [p.text for p in doc.paragraphs]

    def tablas(contenedor):
        for t in contenedor.tables:
            for fila in t.rows:
                for celda in fila.cells:
                    partes.append(celda.text)
                    tablas(celda)
    tablas(doc)
    return re.sub(r"\s+", " ", " ".join(partes))


class TestFormatoProblemas(unittest.TestCase):
    """Formato "examen de problemas": plantilla, ejemplo de cinemática y su DOCX."""

    @classmethod
    def setUpClass(cls):
        cls.html = (RAIZ / "examples" / "apuntes-cinematica.html").read_text(encoding="utf-8")
        cls.plantilla = PLANTILLA_PROBLEMAS.read_text(encoding="utf-8")
        cls.tmp = tempfile.TemporaryDirectory()
        salida = Path(cls.tmp.name) / "c.docx"
        html_a_docx.convertir(RAIZ / "examples" / "apuntes-cinematica.html", salida)
        cls.doc = Document(str(salida))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_sin_dependencias_externas(self):
        for nombre, html in (("plantilla", self.plantilla), ("ejemplo", self.html)):
            with self.subTest(nombre):
                self.assertNotIn("fonts.googleapis", html)
                self.assertNotRegex(html, r'(src|href)="https?://')
                self.assertNotRegex(html, r"@import|<link\b")

    def test_estructura_en_orden(self):
        """Decisión → navegación por tipo → teoría → ejercicios → antes de entregar."""
        marcas = ['class="decision"', 'class="tipos"', 'id="teoria"', 'class="ejercicio"', 'id="entregar"']
        for nombre, html in (("plantilla", self.plantilla), ("ejemplo", self.html)):
            with self.subTest(nombre):
                posiciones = [html.find(m) for m in marcas]
                self.assertTrue(all(p > 0 for p in posiciones), posiciones)
                self.assertEqual(posiciones, sorted(posiciones))

    def test_cabecera_de_la_tabla_de_decision(self):
        m = re.search(r'<table class="decision">\s*<thead><tr>(.*?)</tr>', self.html, re.S)
        cabeceras = re.findall(r"<th>(.*?)</th>", m.group(1))
        self.assertEqual(len(cabeceras), 4)
        self.assertTrue(cabeceras[0].startswith("Te preguntan por"))

    def test_navegacion_por_tipo_de_ejercicio(self):
        nav = re.search(r'<nav class="tipos".*?</nav>', self.html, re.S).group(0)
        ids = re.findall(r'<article class="ejercicio" id="(\w+)"', self.html)
        self.assertEqual(len(ids), 3)
        for i in ids:
            self.assertIn(f'href="#{i}"', nav)

    def test_cada_tema_sigue_el_orden(self):
        temas = re.findall(r'<div class="tema".*?(?=<div class="tema"|</section>)', self.html, re.S)
        self.assertEqual(len(temas), 3)
        for tema in temas:
            orden = [tema.find(m) for m in ('class="caja idea"', 'class="analogia"', 'class="porque"',
                                            'class="formula"', 'class="caja ejemplo"', 'class="resumen"')]
            self.assertTrue(all(p > 0 for p in orden), orden)
            self.assertEqual(orden, sorted(orden))

    def test_cada_ejercicio_completo(self):
        for art in re.findall(r'<article class="ejercicio".*?</article>', self.html, re.S):
            with self.subTest(art[:60]):
                for m in ('class="etiqueta-ej"', 'class="enunciado"', 'class="hoja"', 'class="resultado"',
                          'class="conclusion"', 'class="caja ojo"'):
                    self.assertIn(m, art)

    def test_sin_examenes_no_hay_frecuencias_inventadas(self):
        etiquetas = re.findall(r'<span class="etiqueta-ej">(.*?)</span>', self.html)
        for e in etiquetas:
            self.assertIn("ejercicio de ejemplo", e)
            self.assertNotRegex(e, r"cae en|puntos")

    def test_resultados_recalculados(self):
        """Las cifras de las soluciones salen de recalcular los enunciados."""
        import math
        t1 = 1400 / (20 + 15)
        v = 108 / 3.6
        d = v * 0.8 + v ** 2 / (2 * 6)
        t3 = math.sqrt(2 * 20 / 9.8)
        vy = 9.8 * t3
        esperados = {
            f"{t1:.0f} s": t1, f"{20 * t1:.0f} m de A": 0,
            f"{d:.0f} m": d, f"{v / 6:.0f} s": 0,
            f"{t3:.2f} s".replace(".", ","): t3, f"{8 * t3:.1f} m".replace(".", ","): 0,
            f"{math.hypot(8, vy):.1f} m/s".replace(".", ","): 0,
            f"θ = {math.degrees(math.atan(vy / 8)):.1f}°".replace(".", ","): 0,
        }
        resultados = re.findall(r'<span class="resultado">(.*?)</span>', self.html)
        for texto in esperados:
            self.assertIn(texto, resultados)

    def test_graficas_svg_propias_y_datos(self):
        figuras = re.findall(r'<figure class="grafica".*?</figure>', self.html, re.S)
        self.assertEqual(len(figuras), 3)
        for f in figuras:
            self.assertIn("<table>", f)  # datos visibles: accesibilidad, impresión y Word
            series = re.search(r"data-series='([^']*)'", f).group(1)
            import json
            self.assertTrue(json.loads(series)[0]["puntos"])
        self.assertIn("createElementNS", self.html)
        self.assertNotRegex(self.html, r"<script[^>]+src=")

    def test_plan_de_hoy_con_localstorage_protegido(self):
        for llamada in ("localStorage.getItem", "localStorage.setItem"):
            self.assertRegex(self.plantilla, r"try \{[^}]*" + re.escape(llamada))
        self.assertIn('class="plan-hoy"', self.html)
        self.assertGreaterEqual(len(re.findall(r'class="duracion"', self.html)), 3)

    def test_docx_degrada_hoja_y_graficas(self):
        cajas = {}
        for t in self.doc.tables:
            if len(t.rows) == 1 and len(t.columns) == 1:
                cajas.setdefault(t.cell(0, 0).paragraphs[0].text.strip(), []).append(t.cell(0, 0))
        self.assertEqual(len(cajas.get("SOLUCIÓN", [])), 3)
        self.assertEqual(len(cajas.get("ENUNCIADO", [])), 3)
        for celda in cajas["SOLUCIÓN"]:
            self.assertEqual(len(celda.tables), 1, "cada gráfica pasa a su tabla de datos")
        texto = _texto_docx(self.doc)
        self.assertIn("☐", texto)
        self.assertIn("x = x₀ + v·t", texto)
        self.assertNotIn("createElementNS", texto)
        decision = [t for t in self.doc.tables if t.cell(0, 0).text.startswith("Te preguntan por")]
        self.assertEqual(len(decision), 1)
        self.assertEqual(len(decision[0].columns), 4)


class TestEleccionDeFormato(unittest.TestCase):
    """El formato de problemas es una opción según la asignatura, no el predeterminado."""

    def test_skill_md_no_lo_presenta_como_predeterminado(self):
        skill = (RAIZ / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("plantilla-base.html", skill)
        self.assertIn("¿Es más de teoría, de problemas o mixta?", skill)
        for linea in skill.splitlines():
            if "problemas" in linea.lower():
                self.assertNotRegex(linea.lower(), r"por defecto|predeterminad|siempre")
        self.assertLess(skill.find("plantilla-base.html"), skill.find("plantilla-problemas.html"))

    def test_estructuras_tiene_tabla_de_eleccion(self):
        texto = (RAIZ / "references" / "estructuras.md").read_text(encoding="utf-8")
        self.assertIn("| Tipo de asignatura | Formato recomendado | Por qué | Ejemplos |", texto)
        for tipo in ("De teoría o memoria", "De problemas o cálculo", "Mixta"):
            self.assertIn(f"| {tipo} |", texto)


class TestLineaDeComandos(unittest.TestCase):
    def test_sin_argumentos_muestra_uso(self):
        r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Uso:", r.stderr)

    def test_convierte_por_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            salida = Path(tmp) / "salida.docx"
            r = subprocess.run([sys.executable, str(SCRIPT), str(EJEMPLOS[0]), str(salida)],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(salida.is_file())


if __name__ == "__main__":
    unittest.main()
