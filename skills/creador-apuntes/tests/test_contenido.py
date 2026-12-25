"""Elementos de contenido: Practica tú, procedencia, qué pide el examen, bien/mal y diagramas técnicos.

También comprueba que ninguna etiqueta de las gráficas ni de los diagramas pisa una línea.
Los que dibujan necesitan node (sin DOM); el resto, solo python-docx.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from docx import Document

RAIZ = Path(__file__).resolve().parents[1]
EJEMPLOS = sorted((RAIZ / "examples").glob("apuntes-*.html"))
CON_EXAMENES = {"apuntes-biblioteca"}
PLANTILLAS = [RAIZ / "assets" / f"plantilla-{n}.html" for n in ("base", "problemas")]
ESTRUCTURAS = RAIZ / "references" / "estructuras.md"
MOTOR = RAIZ / "assets" / "diagramas.js"
TIPOS = {"componentes", "despliegue", "clases", "er", "flujo"}


def _modulo(nombre: str):
    spec = importlib.util.spec_from_file_location(nombre, RAIZ / "scripts" / f"{nombre}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


revisor = _modulo("revisar_apuntes")
insertador = _modulo("insertar_diagramas")
conversor = _modulo("html_a_docx")


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def biblioteca() -> str:
    return leer(RAIZ / "examples" / "apuntes-biblioteca.html")


def a_docx(html: str):
    with tempfile.TemporaryDirectory() as tmp:
        origen, destino = Path(tmp) / "a.html", Path(tmp) / "a.docx"
        origen.write_text(html, encoding="utf-8")
        conversor.convertir(origen, destino)
        return Document(str(destino))


def texto_docx(doc) -> list[str]:
    """Los párrafos en orden, también los de las celdas."""
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    return ["".join(t.text or "" for t in p.iter(f"{w}t")) for p in doc.element.body.iter(f"{w}p")]


class Base(unittest.TestCase):
    def falla(self, html: str, patron: str, examenes: bool = True) -> None:
        fallos = revisor.revisar(html, examenes)
        self.assertTrue(any(re.search(patron, f) for f in fallos), f"se esperaba «{patron}» en {fallos}")

    def cambiar(self, html: str, antes: str, despues: str) -> str:
        self.assertIn(antes, html)
        return html.replace(antes, despues, 1)


class TestEjemplosYPlantillas(Base):
    def test_pasan_el_revisor(self):
        for ruta in [*EJEMPLOS, *PLANTILLAS]:
            with self.subTest(ruta.name):
                self.assertEqual(revisor.revisar(leer(ruta), ruta.stem in CON_EXAMENES), [])

    def test_biblioteca_usa_los_cinco_elementos(self):
        raiz = revisor.leer(biblioteca())
        for clase in ("practica", "examen", "bien-mal", "diagrama"):
            self.assertTrue(raiz.todos(clase=clase), clase)
        usadas = set().union(*(n.clases for n in raiz.todos(clase="procedencia")))
        self.assertLessEqual(set(revisor.PROCEDENCIAS), usadas)

    def test_codigo_de_salida(self):
        def ejecutar(*args):
            return subprocess.run([sys.executable, str(RAIZ / "scripts" / "revisar_apuntes.py"), *args],
                                  capture_output=True, text=True, encoding="utf-8").returncode
        ruta = str(RAIZ / "examples" / "apuntes-biblioteca.html")
        self.assertEqual([ejecutar(ruta, "--examenes"), ejecutar(ruta), ejecutar()], [0, 1, 2])


class TestPracticaTu(Base):
    def test_de_dos_a_cuatro_y_plegada(self):
        for ruta in EJEMPLOS:
            with self.subTest(ruta.name):
                raiz = revisor.leer(leer(ruta))
                retos = raiz.todos(clase="reto")
                self.assertIn(len(retos), (2, 3, 4))
                self.assertEqual(len(raiz.todos("section", "soluciones")), 1)
                self.assertNotIn("<details open", leer(ruta))

    def test_el_revisor_detecta_los_fallos(self):
        html = biblioteca()
        self.falla(re.sub(r'<section class="practica".*?</section>', "", html, flags=re.S), "falta la sección «Practica tú»")
        self.falla(self.cambiar(html, "<details><summary>Ver", "<details open><summary>Ver"), "tiene que estar cerrada")
        self.falla(self.cambiar(html, '<section class="soluciones"><h2>Soluciones</h2></section>', ""), "section class=.soluciones")
        uno = re.sub(r'<div class="reto">.*?</details>\n  </div>\n', "", html, count=2, flags=re.S)
        self.falla(uno, "de 2 a 4")

    def test_word_soluciones_al_final_en_seccion_aparte(self):
        for ruta in EJEMPLOS:
            with self.subTest(ruta.name):
                raiz = revisor.leer(leer(ruta))
                doc = a_docx(leer(ruta))
                parrafos = texto_docx(doc)
                corte = parrafos.index("Soluciones")
                for reto in raiz.todos(clase="reto"):
                    titulo = reto.todos("h3")[0].texto()
                    self.assertEqual([i > corte for i, p in enumerate(parrafos) if p == titulo], [False, True], titulo)
                    solucion = next(h for h in reto.hijos if isinstance(h, revisor.Nodo) and h.tag == "details")
                    ultimo = [n for n in solucion.todos() if n.tag in ("p", "li")][-1].texto()
                    donde = [i for i, p in enumerate(parrafos) if re.sub(r"\s+", " ", p).strip() == ultimo]
                    self.assertTrue(donde and all(i > corte for i in donde), ultimo)
                self.assertEqual(parrafos.count("Solución: al final, en «Soluciones»."), len(raiz.todos(clase="reto")))
                titulo = next(p for p in doc.paragraphs if p.text == "Soluciones")
                self.assertTrue(titulo.paragraph_format.page_break_before)

    def test_word_sin_seccion_de_soluciones_no_las_pierde(self):
        html = self.cambiar(biblioteca(), '<section class="soluciones"><h2>Soluciones</h2></section>', "")
        self.assertIn("Soluciones", texto_docx(a_docx(html)))

    def test_impresion_y_script_en_las_plantillas(self):
        for ruta in PLANTILLAS:
            with self.subTest(ruta.name):
                html = leer(ruta)
                impresion = html[html.index("@media print"):html.index("</style>")]
                self.assertIn("section.soluciones:has(.solucion) { display: block; break-before: page; }", impresion)
                self.assertIn("body:has(.solucion) .reto > details { display: none; }", impresion)
                self.assertIn('copia.className = "solucion"', html)
        copias = {re.search(r"<script>\n/\* Practica tú.*?</script>", leer(r), re.S).group(0) for r in [*PLANTILLAS, *EJEMPLOS]}
        self.assertEqual(len(copias), 1, "el script de soluciones es el mismo en todas partes")


class TestProcedencia(Base):
    def test_ninguna_solucion_ni_ejemplo_sin_etiqueta(self):
        """Quitar cualquiera de las etiquetas, una a una, hace fallar la revisión."""
        for ruta in EJEMPLOS:
            html = leer(ruta)
            etiquetas = list(re.finditer(r'<span class="procedencia [^>]*>.*?</span>', html))
            self.assertGreaterEqual(len(etiquetas), 4)
            for m in etiquetas:
                with self.subTest(ruta.name, donde=m.start()):
                    self.falla(html[:m.start()] + html[m.end():], "falta la etiqueta de procedencia", ruta.stem in CON_EXAMENES)

    def test_oficial_dice_de_donde_sale(self):
        html = biblioteca()
        self.falla(self.cambiar(html, "Solución oficial · examen de junio de 2024", "Solución oficial"), "falta decir de qué examen")

    def test_oficial_solo_lo_que_publico_el_profesor(self):
        oficiales = [n for n in revisor.leer(biblioteca()).todos(clase="procedencia") if "oficial" in n.clases]
        self.assertEqual([n.texto() for n in oficiales], ["Solución oficial · examen de junio de 2024"])
        self.assertIn("Solución publicada por el profesor", leer(RAIZ / "examples" / "fuente-biblioteca.md"))
        for ruta in EJEMPLOS:
            if ruta.stem not in CON_EXAMENES:
                self.assertNotIn('class="procedencia oficial"', leer(ruta), ruta.name)

    def test_solucion_suelta_tambien_la_necesita(self):
        html = self.cambiar(biblioteca(), "</main>", "<details><summary>Ver solución</summary><p>42</p></details></main>")
        self.falla(html, "solución plegada")

    def test_llega_a_word(self):
        parrafos = texto_docx(a_docx(biblioteca()))
        for texto in ("Solución oficial · examen de junio de 2024", "Del material", "Propuesta (no está en el material)", "Ejemplo añadido"):
            self.assertIn(texto, parrafos)


class TestQuePideElExamen(Base):
    def test_sin_examenes_no_aparece(self):
        for ruta in [*EJEMPLOS, *PLANTILLAS]:
            if ruta.stem in CON_EXAMENES:
                continue
            with self.subTest(ruta.name):
                visible = re.sub(r"<!--.*?-->", "", leer(ruta), flags=re.S)
                self.assertNotIn('class="caja examen"', visible)

    def test_el_revisor_la_rechaza_sin_examenes(self):
        self.assertEqual(revisor.revisar(biblioteca(), examenes=True), [])
        self.falla(biblioteca(), "no ha aportado exámenes", examenes=False)

    def test_frecuencia_sin_examenes(self):
        html = self.cambiar(leer(RAIZ / "examples" / "apuntes-cinematica.html"), "ejercicio de ejemplo de la fuente", "cae en 3 de 4 exámenes")
        self.falla(html, "frecuencia sin exámenes", examenes=False)
        self.assertEqual(revisor.revisar(html, examenes=True), [])

    def test_va_al_principio_y_con_los_datos_de_la_fuente(self):
        html, fuente = biblioteca(), leer(RAIZ / "examples" / "fuente-biblioteca.md")
        self.assertLess(html.index('class="caja examen"'), html.index("<h2 id="))
        caja = revisor.leer(html).todos(clase="examen")[0]
        for fila in caja.todos("tbody")[0].todos("tr"):
            examen = fila.todos("th")[0].texto()
            linea = next(l for l in fuente.splitlines() if l.startswith(f"- {examen}"))
            puntos = re.findall(r"\d puntos", fila.texto())
            self.assertTrue(puntos and all(p in linea for p in puntos), examen)

    def test_word(self):
        doc = a_docx(biblioteca())
        celda = next(t.cell(0, 0) for t in doc.tables if t.cell(0, 0).paragraphs[0].text == "QUÉ PIDE EL EXAMEN")
        self.assertEqual(len(celda.tables), 1)


class TestBienMal(Base):
    def test_columnas(self):
        html = biblioteca()
        self.falla(self.cambiar(html, "<th>Bien</th><th>Mal</th>", "<th>Mal</th><th>Bien</th>"), "Regla \\| Bien \\| Mal")
        self.falla(re.sub(r"(<td[^>]*>)GET /verLibros", r"\1", html), "celdas vacías")

    def test_word(self):
        tabla = next(t for t in a_docx(biblioteca()).tables if [c.text for c in t.rows[0].cells] == ["Regla", "Bien", "Mal"])
        self.assertEqual(len(tabla.rows), 6)

    def test_las_reglas_salen_de_la_fuente(self):
        fuente = leer(RAIZ / "examples" / "fuente-biblioteca.md")
        for fila in revisor.leer(biblioteca()).todos("table", "bien-mal")[0].todos("tbody")[0].todos("tr")[:4]:
            for celda in fila.todos("td"):
                self.assertIn(celda.texto(), fuente)


def figuras_documentadas() -> str:
    return "\n".join(b for b in re.findall(r"```html\n(.*?)```", leer(ESTRUCTURAS), re.S) if '"diagrama"' in b)


class TestDiagramas(Base):
    def test_los_cinco_tipos_estan_documentados_y_son_validos(self):
        figuras = figuras_documentadas()
        self.assertEqual({f.attrs["data-tipo"] for f in revisor.leer(figuras).todos("figure", "diagrama")}, TIPOS)
        fallos = [f for f in revisor.revisar(figuras) if f.startswith("diagrama")]
        self.assertEqual(fallos, [])

    def test_el_revisor_detecta_los_fallos(self):
        html = biblioteca()
        for antes, despues, patron in (
            ('data-tipo="clases"', 'data-tipo="uml"', "data-tipo tiene que ser"),
            ('"de": "app"', '"de": "nadie"', "el nodo «nadie» no existe"),
            ("<li><strong>Catálogo</strong>: ofrece Disponibilidad.</li>", "", "no nombra «Catálogo»"),
            ("<figcaption>Clases de un préstamo.</figcaption>", "", "sin figcaption"),
            ('"nodos": [', '"nodos": ', "no es válido"),
            ('<script id="diagramas">', "<script>", "sin motor"),
        ):
            with self.subTest(patron):
                self.falla(self.cambiar(html, antes, despues), patron)

    def test_insertar_es_idempotente_y_solo_si_hace_falta(self):
        js = leer(MOTOR)
        self.assertEqual(insertador.insertar(biblioteca(), js), biblioteca(), "motor del ejemplo desactualizado: insertar_diagramas.py")
        for ruta in PLANTILLAS:
            self.assertEqual(insertador.insertar(leer(ruta), js), leer(ruta))
        sin = re.sub(r'<figure class="diagrama".*?</figure>', "", biblioteca(), flags=re.S)
        self.assertNotIn('id="diagramas"', insertador.insertar(sin, js))

    def test_sin_dependencias(self):
        self.assertNotRegex(leer(MOTOR), r"https?://|\bimport\b|\brequire\(")

    def test_word_lleva_el_pie_y_la_version_en_texto(self):
        parrafos = texto_docx(a_docx(biblioteca()))
        for fig in revisor.leer(biblioteca()).todos("figure", "diagrama"):
            for n in [*fig.todos("figcaption"), *fig.todos("li")]:
                self.assertTrue(any(n.texto() in p for p in parrafos), n.texto())


# ---- Dibujo: se ejecuta el JS en node y se mide el SVG ----

def dibujar(html: str) -> list[tuple[str, ET.Element]]:
    """(pie, svg) de cada gráfica y diagrama del HTML."""
    raiz = revisor.leer(html)
    figs = []
    for f in raiz.todos("figure"):
        if f.clases & {"grafica", "diagrama"}:
            datos = {k[5:]: v for k, v in f.attrs.items() if k.startswith("data-")}
            figs.append({"clase": "diagrama" if "diagrama" in f.clases else "grafica", "ds": datos,
                         "pie": f.todos("figcaption")[0].texto()})
    graficas = re.search(r"<script>(.*?)</script>", leer(PLANTILLAS[1]), re.S).group(1)
    codigo = (graficas + "\n" + leer(MOTOR) + "\nvar figs = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n"
              "process.stdout.write(JSON.stringify(figs.map(function (f) { return f.clase === 'diagrama' ?"
              " Diagramas.dibujar(JSON.parse(f.ds.diagrama), f.ds.tipo, f.pie) :"
              " Graficas[f.ds.tipo || 'lineas'](Graficas.configurar(f.ds, f.pie)); })));")
    with tempfile.TemporaryDirectory() as tmp:
        js = Path(tmp) / "dibujar.js"
        js.write_text(codigo, encoding="utf-8")
        r = subprocess.run([shutil.which("node") or "node", str(js)], input=json.dumps(figs), capture_output=True,
                           text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise AssertionError(r.stderr)
    return [(f["pie"], heredar(ET.fromstring(s))) for f, s in zip(figs, json.loads(r.stdout))]


def heredar(nodo: ET.Element, previos: dict | None = None) -> ET.Element:
    """Escribe en cada elemento los atributos que hereda de su grupo."""
    propios = {**(previos or {}), **{k: nodo.get(k) for k in ("stroke", "font-size", "text-anchor") if nodo.get(k)}}
    for k, v in propios.items():
        nodo.set(k, v)
    for h in nodo:
        heredar(h, propios)
    return nodo


def caja_de(t: ET.Element) -> tuple[float, float, float, float]:
    """Caja de un texto. Anchos por carácter medidos en el navegador, algo por encima del real."""
    tam, x, y = float(t.get("font-size")), float(t.get("x")), float(t.get("y"))
    ancho = tam * sum(0.36 if c in "ilI.,:;'|!()[]jtfr " else 0.92 if c in "mwMW@%…—→" else 0.68 if c.isupper() or c.isdigit() else 0.6
                      for c in t.text or "")
    x -= {"end": ancho, "middle": ancho / 2}.get(t.get("text-anchor"), 0)
    return x, y - 0.75 * tam, x + ancho, y + 0.2 * tam


def _arco(a, b, r):
    """Puntos del arco menor de a a b, en sentido antihorario en pantalla (A r r 0 0 0)."""
    mx, my, dx, dy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    h = math.sqrt(max(0, r * r - d * d / 4))
    cx, cy = mx + dy / d * h, my - dx / d * h
    t0, t1 = math.atan2(a[1] - cy, a[0] - cx), math.atan2(b[1] - cy, b[0] - cx)
    if t1 > t0:
        t1 -= 2 * math.pi
    return [(cx + r * math.cos(t0 + (t1 - t0) * k / 12), cy + r * math.sin(t0 + (t1 - t0) * k / 12)) for k in range(13)]


def trazos_de(svg: ET.Element) -> list[tuple]:
    """Todas las líneas del dibujo como segmentos. Los rellenos sin borde (zonas sombreadas) no cuentan."""
    segs = []

    def unir(pts, cerrado=False):
        pts = [*pts, pts[0]] if cerrado else pts
        segs.extend((*a, *b) for a, b in zip(pts, pts[1:]))

    diagrama = not any(e.get("stroke") for e in svg.iter())
    for e in svg.iter():
        n = {k: float(v) for k, v in e.attrib.items() if k in ("x", "y", "width", "height", "x1", "x2", "y1", "y2", "cx", "cy", "r")}
        if e.tag not in ("line", "rect", "circle", "path", "polyline") or not (diagrama or e.get("stroke") or e.tag == "circle"):
            continue
        if e.get("stroke") == "none":
            continue
        if e.tag == "line":
            segs.append((n["x1"], n["y1"], n["x2"], n["y2"]))
        elif e.tag == "rect":
            x, y, w, h = n["x"], n["y"], n["width"], n["height"]
            unir([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)
        elif e.tag == "circle":
            unir([(n["cx"] + n["r"] * math.cos(k / 8 * math.pi), n["cy"] + n["r"] * math.sin(k / 8 * math.pi)) for k in range(16)], True)
        elif e.tag == "polyline":
            v = list(map(float, re.findall(r"-?[\d.]+", e.get("points"))))
            unir(list(zip(v[::2], v[1::2])))
        else:
            d = e.get("d")
            if set(re.findall(r"[A-Za-z]", d)) - set("MLAZ"):
                raise AssertionError(f"orden de path que el test no sabe medir: {d[:60]}")
            pts = []
            for orden, resto in re.findall(r"([MLA])([^MLAZ]*)", d):
                v = list(map(float, re.findall(r"-?[\d.]+", resto)))
                if orden == "A":
                    pts += _arco(pts[-1], (v[5], v[6]), v[0])
                else:
                    pts += list(zip(v[::2], v[1::2]))
            unir(pts, d.rstrip().endswith("Z"))
    return segs


def corta(s, caja) -> bool:
    x0, y0, x1, y1 = caja
    t0, t1, dx, dy = 0.0, 1.0, s[2] - s[0], s[3] - s[1]
    for p, q in ((-dx, s[0] - x0), (dx, x1 - s[0]), (-dy, s[1] - y0), (dy, y1 - s[1])):
        if p == 0:
            if q < 0:
                return False
        elif p < 0:
            t0 = max(t0, q / p)
        else:
            t1 = min(t1, q / p)
    return t0 <= t1


class TestEtiquetasSinSolapes(Base):
    def comprobar(self, html: str) -> int:
        dibujos = dibujar(html)
        for pie, svg in dibujos:
            with self.subTest(pie):
                self.assertEqual(svg.get("role"), "img")
                self.assertEqual(svg.get("aria-label"), pie)
                trazos, cajas = trazos_de(svg), [(t.text, caja_de(t)) for t in svg.iter("text")]
                self.assertTrue(trazos and cajas)
                x, y, w, h = map(float, svg.get("viewBox").split())
                for i, (texto, c) in enumerate(cajas):
                    self.assertFalse([s for s in trazos if corta(s, c)], f"«{texto}» pisa una línea")
                    self.assertTrue(x <= c[0] and y <= c[1] and c[2] <= x + w and c[3] <= y + h, f"«{texto}» se sale del dibujo")
                    for otro, o in cajas[i + 1:]:
                        self.assertFalse(c[0] < o[2] and o[0] < c[2] and c[1] < o[3] and o[1] < c[3], f"«{texto}» pisa «{otro}»")
        return len(dibujos)

    def test_ejemplos(self):
        self.assertEqual(sum(self.comprobar(leer(r)) for r in EJEMPLOS), 6)

    def test_diagramas_documentados(self):
        self.assertEqual(self.comprobar(figuras_documentadas()), 5)

    def test_graficas_dificiles(self):
        """Casos con poco sitio: curvas que se cruzan, marca pegada al borde, campana con dos colas."""
        self.assertEqual(self.comprobar("""
<figure class="grafica" data-x="t" data-y="x" data-series='[{"nombre":"Tren A","puntos":[[0,0],[10,100]]},{"nombre":"Tren B","puntos":[[0,100],[10,0]]},{"nombre":"Tren C","puntos":[[0,50],[10,50]]}]'><figcaption>a</figcaption></figure>
<figure class="grafica" data-tipo="region" data-x="z" data-y="densidad" data-f="Math.exp(-x*x/2)" data-desde="-3.5" data-hasta="3.5" data-regiones='[[-3.5,-1.96],[1.96,3.5]]' data-marca='{"x":-0.89,"texto":"z = −0,89"}'><figcaption>b</figcaption></figure>
<figure class="grafica" data-tipo="region" data-x="t (s)" data-y="v (m/s)" data-puntos='[[0,0],[4,20],[9,20]]' data-regiones='[[0,4]]' data-marca='{"x":8.5,"texto":"deja de acelerar"}'><figcaption>c</figcaption></figure>
"""), 3)

    def test_la_prueba_detecta_un_solape(self):
        """Si la etiqueta estuviera sobre la curva, el test tiene que verlo."""
        svg = ET.fromstring('<svg><path d="M0 0L100 0" stroke="red"/><text x="50" y="4" font-size="12" text-anchor="middle">hola</text></svg>')
        self.assertTrue(any(corta(s, caja_de(svg.find("text"))) for s in trazos_de(svg)))


if __name__ == "__main__":
    unittest.main()
