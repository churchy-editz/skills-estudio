"""Tests de los scripts de creador-tests.

Ejecutar desde la raíz del repo (o desde creador-tests):
    python -m unittest discover -s skills/creador-tests/tests -v
También funcionan con pytest.
"""
from __future__ import annotations

import contextlib
import copy
import csv
import html
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPTS = RAIZ / "scripts"
DATOS = Path(__file__).resolve().parent / "datos"
MOLDE = DATOS / "molde.json"
CORRECTO = DATOS / "correcto.json"
EJEMPLO = RAIZ / "examples" / "test-hemostasia.json"


def cargar_modulo(nombre: str):
    spec = importlib.util.spec_from_file_location(nombre, SCRIPTS / f"{nombre}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


validar = cargar_modulo("validar")
generar_html = cargar_modulo("generar_html")
exportar = cargar_modulo("exportar")


def leer(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


def ejecutar(script: str, *args) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8",
    )


class TestValidar(unittest.TestCase):
    def test_molde_dispara_todos_los_avisos(self):
        errores, avisos, nota, _ = validar.analizar(leer(MOLDE))
        self.assertEqual(errores, [])
        todas = {c for c, _ in validar.CATEGORIAS}
        self.assertEqual(set(avisos), todas, f"faltan: {todas - set(avisos)}")
        self.assertEqual(nota, 0)

    def test_molde_identifica_ids(self):
        _, avisos, _, _ = validar.analizar(leer(MOLDE))
        self.assertIn("m01, m02, m03", avisos["inicio_enunciado"][0])
        self.assertIn("m01 y m03", avisos["similitud"][0])
        self.assertTrue(any("m06" in a for a in avisos["pista_gramatical"]))
        self.assertTrue(any("m05" in a and "mayúsculas" in a for a in avisos["negativas"]))

    def test_correcto_sin_avisos(self):
        errores, avisos, nota, _ = validar.analizar(leer(CORRECTO))
        self.assertEqual((errores, avisos, nota), ([], {}, 10.0))

    def test_ejemplo_sin_avisos(self):
        errores, avisos, nota, _ = validar.analizar(leer(EJEMPLO))
        self.assertEqual((errores, avisos, nota), ([], {}, 10.0))

    def _posicion_con(self, correctas: list[int]) -> list[str]:
        datos = copy.deepcopy(leer(CORRECTO))
        base = next(p for p in datos["preguntas"] if p["tipo"] in ("multiple", "caso"))
        datos["preguntas"] = []
        for i, c in enumerate(correctas):
            p = copy.deepcopy(base)
            p["id"] = f"u{i:02d}"
            opciones = p["opciones"][:]
            buena = opciones.pop(p["correcta"])
            opciones.insert(c, buena)
            p["opciones"], p["correcta"] = opciones, c
            datos["preguntas"].append(p)
        return validar.avisos_patron(datos).get("posicion", [])

    def test_aviso_reparto_uniforme(self):
        uniforme = self._posicion_con([0, 1, 2, 3, 1, 0, 3, 2])
        self.assertTrue(any("uniforme" in a for a in uniforme), uniforme)

    def test_reparto_irregular_sin_aviso_uniforme(self):
        irregular = self._posicion_con([0, 1, 2, 3, 1, 0, 3, 1])
        self.assertFalse(any("uniforme" in a for a in irregular), irregular)
        pocas = self._posicion_con([0, 1, 2, 3])
        self.assertFalse(any("uniforme" in a for a in pocas), pocas)

    def _errores_con(self, cambio) -> list[str]:
        datos = copy.deepcopy(leer(CORRECTO))
        cambio(datos["preguntas"])
        return validar.errores_esquema(datos)

    def test_error_todas_las_anteriores(self):
        err = self._errores_con(lambda ps: ps[0]["opciones"].__setitem__(3, "Todas las anteriores"))
        self.assertTrue(any("prohibida" in e for e in err))

    def test_error_ninguna_de_las_anteriores(self):
        err = self._errores_con(lambda ps: ps[0]["opciones"].__setitem__(0, "Ninguna de las anteriores"))
        self.assertTrue(any("prohibida" in e for e in err))

    def test_error_numero_de_opciones(self):
        err = self._errores_con(lambda ps: ps[0]["opciones"].pop())
        self.assertTrue(any("exactamente 4" in e for e in err))

    def test_error_opciones_repetidas(self):
        err = self._errores_con(lambda ps: ps[0]["opciones"].__setitem__(3, "condensación"))
        self.assertTrue(any("repetidas" in e for e in err))

    def test_error_mas_de_una_correcta(self):
        err = self._errores_con(lambda ps: ps[0].__setitem__("correcta", [0, 1]))
        self.assertTrue(any("UN índice" in e for e in err))

    def test_error_esquema(self):
        def romper(ps):
            del ps[1]["explicacion"]
            ps[2]["tipo"] = "abierta"
            ps[4].pop("contexto")
        err = self._errores_con(romper)
        self.assertTrue(any("explicacion" in e for e in err))
        self.assertTrue(any("'tipo'" in e for e in err))
        self.assertTrue(any("contexto" in e for e in err))

    def test_codigos_de_salida(self):
        self.assertEqual(ejecutar("validar.py", CORRECTO).returncode, 0)
        r = ejecutar("validar.py", MOLDE)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Variedad: 0/10", r.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            malo = Path(tmp) / "malo.json"
            datos = leer(CORRECTO)
            datos["preguntas"][0]["opciones"][2] = "Ninguna de las anteriores"
            malo.write_text(json.dumps(datos), encoding="utf-8")
            self.assertEqual(ejecutar("validar.py", malo).returncode, 1)


def datos_incrustados(html_texto: str) -> dict:
    m = re.search(r'<script type="application/json" id="datos-test">(.*?)</script>', html_texto, re.S)
    return json.loads(m.group(1))


class TestGenerarHtml(unittest.TestCase):
    def test_incluye_todas_las_preguntas(self):
        for fuente in (EJEMPLO, CORRECTO, MOLDE):
            with self.subTest(fuente=fuente.name), tempfile.TemporaryDirectory() as tmp:
                salida = generar_html.generar(fuente, Path(tmp) / "t.html", "ciencias")
                texto = salida.read_text(encoding="utf-8")
                original = leer(fuente)
                incrustado = datos_incrustados(texto)
                self.assertEqual(incrustado, original)
                self.assertEqual([p["id"] for p in incrustado["preguntas"]], [p["id"] for p in original["preguntas"]])

    def test_paleta_y_autocontenido(self):
        with tempfile.TemporaryDirectory() as tmp:
            texto = generar_html.generar(EJEMPLO, Path(tmp) / "t.html", "Biología").read_text(encoding="utf-8")
        self.assertIn("--def: #0b6e69;", texto)
        self.assertNotIn("/*PALETA*/", texto)
        self.assertNotIn("/*DATOS*/", texto)
        self.assertIsNone(re.search(r'(src|href)="https?:', texto))
        self.assertIn("@media print", texto)

    def test_no_rompe_script_con_etiquetas(self):
        datos = leer(CORRECTO)
        datos["preguntas"][0]["explicacion"] = "Ojo con </script><b>esto</b>."
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "x.json"
            entrada.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
            texto = generar_html.generar(entrada, Path(tmp) / "x.html").read_text(encoding="utf-8")
        self.assertEqual(datos_incrustados(texto)["preguntas"][0]["explicacion"], "Ojo con </script><b>esto</b>.")

    def test_paleta_desconocida_y_json_con_errores(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(ejecutar("generar_html.py", EJEMPLO, Path(tmp) / "t.html", "--paleta", "neon").returncode, 2)
            datos = leer(CORRECTO)
            datos["preguntas"][0]["opciones"].pop()
            malo = Path(tmp) / "malo.json"
            malo.write_text(json.dumps(datos), encoding="utf-8")
            self.assertEqual(ejecutar("generar_html.py", malo, Path(tmp) / "m.html").returncode, 1)


class TestExportar(unittest.TestCase):
    def test_cada_formato(self):
        formatos = ["gift", "kahoot", "anki", "quizlet"]
        try:
            import docx  # noqa: F401
            formatos.append("docx")
        except ImportError:
            pass
        with tempfile.TemporaryDirectory() as tmp:
            for formato in formatos:
                with self.subTest(formato=formato):
                    salida = Path(tmp) / f"t.{formato}"
                    r = ejecutar("exportar.py", EJEMPLO, "--formato", formato, "-o", salida)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertGreater(salida.stat().st_size, 0)

    def test_gift_escapa_caracteres_especiales(self):
        self.assertEqual(exportar.gift_escapar("a~b=c#d{e}f:g\\h"), "a\\~b\\=c\\#d\\{e\\}f\\:g\\\\h")
        datos = leer(CORRECTO)
        datos["preguntas"][0]["enunciado"] = "¿Cuánto es 2+2=? {nota: #1 ~ aprox}"
        gift = exportar.a_gift(datos)
        self.assertIn("2+2\\=? \\{nota\\: \\#1 \\~ aprox\\}", gift)
        self.assertIn("~%-33.33333%Condensación", gift)  # penalización 1/3
        self.assertIn("{=precipitación =lluvia", gift)
        self.assertIn("{TRUE####", gift)

    def test_gift_todas_las_preguntas(self):
        gift = exportar.a_gift(leer(EJEMPLO))
        for p in leer(EJEMPLO)["preguntas"]:
            self.assertIn(f"::{p['id']}::", gift)

    def test_kahoot_respeta_plantilla_y_limites(self):
        avisos = io.StringIO()
        with contextlib.redirect_stderr(avisos):
            texto = exportar.a_kahoot(leer(EJEMPLO))
        self.assertIn("p11: pregunta de", avisos.getvalue())
        self.assertIn("p06: opción A de", avisos.getvalue())
        self.assertIn("Kahoot: exportadas 7 de 12; omitidas 2 de huecos, que Kahoot no admite (p03, p08); "
                      "omitidas 3 por superar los límites (p06, p10, p11).", avisos.getvalue())
        filas = list(csv.reader(io.StringIO(texto)))
        self.assertEqual(filas[0], exportar.KAHOOT_CABECERA)
        for fila in filas[1:]:
            self.assertLessEqual(len(fila[0]), 120)
            self.assertTrue(all(len(c) <= 75 for c in fila[1:5]))
            self.assertIn(fila[6], {"1", "2", "3", "4"})
        self.assertNotIn("___", texto)  # los huecos se omiten

    def test_anki_y_quizlet_una_linea_por_pregunta(self):
        datos = leer(EJEMPLO)
        anki = [l for l in exportar.a_anki(datos).splitlines() if not l.startswith("#")]
        quizlet = exportar.a_quizlet(datos).splitlines()
        for lineas in (anki, quizlet):
            self.assertEqual(len(lineas), len(datos["preguntas"]))
            self.assertTrue(all(l.count("\t") == 1 for l in lineas))

    @unittest.skipUnless(importlib.util.find_spec("docx"), "python-docx no instalado")
    def test_docx_con_soluciones(self):
        from docx import Document
        with tempfile.TemporaryDirectory() as tmp:
            salida = exportar.exportar(EJEMPLO, "docx", Path(tmp) / "t.docx")
            texto = "\n".join(p.text for p in Document(str(salida)).paragraphs)
        self.assertIn("Soluciones", texto)
        self.assertIn("von Willebrand", texto)


# --- Pantalla final: revisión y exportaciones ---------------------------------------------

HARNESS = Path(__file__).resolve().parent / "exportar_intento.js"
NAVEGADORES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def navegador() -> str | None:
    for c in [os.environ.get("CHROME")] + NAVEGADORES:
        if c and Path(c).is_file():
            return c
    for nombre in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(nombre):
            return shutil.which(nombre)
    return None


def exigir(disponible, que: str) -> None:
    """Sin la herramienta, el test se salta en local y falla si REQUIRE_BROWSER_TESTS=1 (el CI lo pone)."""
    if disponible:
        return
    if os.environ.get("REQUIRE_BROWSER_TESTS") == "1":
        raise AssertionError(f"REQUIRE_BROWSER_TESTS=1, pero falta {que}: el CI tiene que instalarlo")
    raise unittest.SkipTest(f"hace falta {que}")


def estado_esperado(i: int) -> str:
    """El mismo patrón que exportar_intento.js, por posición en el intento."""
    return "blanco" if i % 5 == 2 else "fallo" if i % 4 == 3 else "acierto"


# Responde el test en el navegador con el patrón de estado_esperado() y deja en
# <body data-elegidas> lo que contestó. Con #repetir, después repite los fallos
# acertándolos todos.
CONDUCTOR = """<script>
(function () {
  var datos = JSON.parse(document.getElementById("datos-test").textContent);
  var porEnunciado = {};
  datos.preguntas.forEach(function (p) { porEnunciado[p.enunciado.replace(/_{3,}/g, "").replace(/\\s+/g, " ").trim()] = p; });
  function actual() {
    return porEnunciado[document.getElementById("enunciado").textContent.replace(/\\s+/g, " ").trim()];
  }
  function correcta(p) { return p.tipo === "vf" ? (p.correcta ? "Verdadero" : "Falso") : p.opciones[p.correcta]; }
  var elegidas = [];
  function responder(p, estado) {
    if (estado === "blanco") { document.getElementById("btn-blanco").click(); elegidas.push([p.id, null]); return; }
    if (p.tipo === "huecos") {
      var v = estado === "acierto" ? p.correcta[0] : "no lo sé";
      document.getElementById("campo-hueco").value = v;
      document.getElementById("btn-comprobar").click();
      elegidas.push([p.id, v]); return;
    }
    var botones = document.querySelectorAll("#respuestas .opcion");
    for (var i = 0; i < botones.length; i++) {
      var t = botones[i].querySelector(".texto").textContent;
      if ((t === correcta(p)) === (estado === "acierto")) { botones[i].click(); elegidas.push([p.id, t]); return; }
    }
  }
  function patron(i) { return i % 5 === 2 ? "blanco" : i % 4 === 3 ? "fallo" : "acierto"; }
  function jugar(todoBien) {
    var n = Number(document.getElementById("progreso").getAttribute("aria-valuemax"));
    for (var i = 0; i < n; i++) {
      responder(actual(), todoBien ? "acierto" : patron(i));
      document.getElementById("btn-siguiente").click();
    }
  }
  jugar(false);
  document.body.dataset.elegidas = JSON.stringify(elegidas);
  window.print = function () {
    document.body.dataset.alImprimir = document.body.className || "(ninguna)";
    window.dispatchEvent(new Event("afterprint"));
  };
  document.getElementById("btn-papel").click();
  if (location.hash === "#repetir") { document.getElementById("btn-fallos").click(); jugar(true); }
})();
</script>"""


def dom_tras_intento(html: Path, ancla: str = "") -> str:
    texto = html.read_text(encoding="utf-8")
    cierre = texto.rfind("</body>")
    pagina = html.with_name("conducido.html")
    pagina.write_text(texto[:cierre] + CONDUCTOR + texto[cierre:], encoding="utf-8")
    with tempfile.TemporaryDirectory() as perfil:
        r = subprocess.run([navegador(), "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={perfil}",
                            "--virtual-time-budget=5000", "--dump-dom", pagina.resolve().as_uri() + ancla],
                           capture_output=True, timeout=120)
    return r.stdout.decode("utf-8", "replace")


def items_revision(dom: str) -> list[dict]:
    items = []
    for m in re.finditer(r'<li class="rev-item (\w+)" data-estado="(\w+)" data-id="(\w+)"( hidden="")?>(.*?)</li>', dom, re.S):
        cuerpo = m.group(5)
        filas = dict((html.unescape(dt), html.unescape(dd)) for dt, dd in
                     re.findall(r"<dt>(.*?)</dt><dd[^>]*>(.*?)</dd>", cuerpo, re.S))
        items.append({"clase": m.group(1), "estado": m.group(2), "id": m.group(3),
                      "expandido": 'aria-expanded="true"' in cuerpo,
                      "cuerpo_oculto": re.search(r'class="rev-cuerpo" id="[^"]+" hidden', cuerpo) is not None,
                      "estado_texto": html.unescape(re.search(r'class="rev-estado">(.*?)</span>\s*</?', cuerpo, re.S).group(0)),
                      "filas": filas})
    return items


class TestRevisionEnNavegador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        exigir(navegador(), "Chrome, Chromium o Edge (o la variable CHROME con su ruta)")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.html = generar_html.generar(EJEMPLO, Path(cls.tmp.name) / "t.html", "ciencias")
        cls.dom = dom_tras_intento(cls.html)
        cls.datos = {p["id"]: p for p in leer(EJEMPLO)["preguntas"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_todas_las_preguntas_con_su_estado(self):
        items = items_revision(self.dom)
        self.assertEqual(len(items), len(self.datos))
        self.assertEqual([i["estado"] for i in items], [estado_esperado(k) for k in range(len(items))])
        tipos = {self.datos[i["id"]]["tipo"] for i in items}
        self.assertTrue({"vf", "huecos", "multiple", "caso"} <= tipos)
        textos = {"acierto": "✓", "fallo": "✗", "blanco": "—"}
        nombres = {"acierto": "Correcta", "fallo": "Incorrecta", "blanco": "En blanco"}
        for i in items:
            with self.subTest(i["id"]):
                self.assertIn(textos[i["estado"]], i["estado_texto"])
                self.assertIn(nombres[i["estado"]], i["estado_texto"])  # texto, no solo color
                # Desplegadas las falladas y en blanco; plegadas las correctas.
                self.assertEqual(i["expandido"], i["estado"] != "acierto")
                self.assertEqual(i["cuerpo_oculto"], i["estado"] == "acierto")
                self.assertEqual(i["filas"]["Sección"], self.datos[i["id"]]["seccion"])
                self.assertEqual(i["filas"]["Explicación"], self.datos[i["id"]]["explicacion"])

    def test_respuesta_y_correcta_con_texto_completo(self):
        elegidas = dict(json.loads(html.unescape(re.search(r'data-elegidas="([^"]*)"', self.dom).group(1))))
        for i in items_revision(self.dom):
            p = self.datos[i["id"]]
            with self.subTest(i["id"]):
                if i["estado"] == "blanco":
                    self.assertEqual(i["filas"]["Tu respuesta"], "(en blanco)")
                else:
                    self.assertEqual(i["filas"]["Tu respuesta"], elegidas[i["id"]])
                if i["estado"] == "acierto":
                    self.assertNotIn("Correcta", i["filas"])
                else:
                    esperada = ("Verdadero" if p["correcta"] else "Falso") if p["tipo"] == "vf" else \
                        " / ".join(p["correcta"]) if p["tipo"] == "huecos" else p["opciones"][p["correcta"]]
                    self.assertEqual(i["filas"]["Correcta"], esperada)

    def test_resumen_filtros_y_exportar(self):
        n = len(self.datos)
        fallos = sum(estado_esperado(k) == "fallo" for k in range(n))
        blancos = sum(estado_esperado(k) == "blanco" for k in range(n))
        linea = re.search(r'id="resumen-linea">(.*?)<', self.dom).group(1)
        self.assertEqual(linea, f"{n - fallos - blancos} correctas · {fallos} incorrectas · {blancos} en blanco de {n}")
        for filtro in ("Todas", "Solo fallos", "Solo en blanco", "Solo correctas"):
            self.assertRegex(self.dom, rf'<button type="button" data-filtro="\w+" aria-pressed="(true|false)">{filtro} \(\d+\)</button>')
        self.assertIn('id="btn-docx"', self.dom)
        self.assertIn('id="btn-copiar"', self.dom)
        self.assertIn('class="terminado"', self.dom)  # para que al imprimir salga la revisión

    def test_boton_imprime_la_version_en_papel(self):
        # Al pulsarlo se quita «terminado» (el CSS de impresión saca el test en papel) y se repone después.
        self.assertIn('id="btn-papel"', self.dom)
        self.assertRegex(self.dom, r'data-al-imprimir="[^"]*papel[^"]*"')
        self.assertNotRegex(self.dom, r'data-al-imprimir="[^"]*terminado')
        self.assertRegex(self.dom, r'<body class="terminado"')

    def test_repetir_fallos_revisa_solo_esas(self):
        dom = dom_tras_intento(self.html, "#repetir")
        items = items_revision(dom)
        fallidas = sum(estado_esperado(k) != "acierto" for k in range(len(self.datos)))
        self.assertEqual(len(items), fallidas)
        self.assertTrue(all(i["estado"] == "acierto" for i in items))


class TestExportarResultados(unittest.TestCase):
    """El JS del HTML genera el DOCX y el Markdown; se ejecuta con Node y se valida con python-docx."""

    @classmethod
    def setUpClass(cls):
        exigir(shutil.which("node"), "Node.js")
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        html_test = generar_html.generar(EJEMPLO, tmp / "t.html", "ciencias")
        subprocess.run(["node", str(HARNESS), str(html_test), str(tmp), "r"], check=True, capture_output=True)
        cls.docx = tmp / "r.docx"
        cls.md = (tmp / "r.md").read_text(encoding="utf-8")
        cls.info = json.loads((tmp / "r.json").read_text(encoding="utf-8"))
        cls.datos = {p["id"]: p for p in leer(EJEMPLO)["preguntas"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_zip_valido(self):
        with zipfile.ZipFile(self.docx) as z:
            self.assertIsNone(z.testzip())  # CRC correctos
            nombres = set(z.namelist())
        self.assertTrue({"[Content_Types].xml", "_rels/.rels", "word/document.xml", "word/styles.xml"} <= nombres)
        self.assertRegex(self.info["nombre"], r"^resultados-hemostasia-[a-z0-9-]+-2026-12-09\.docx$")

    def test_docx_con_titulos_tabla_y_falladas(self):
        from docx import Document
        d = Document(str(self.docx))
        estilos = [(p.style.name, p.text) for p in d.paragraphs]
        h1 = [t for s, t in estilos if s == "Heading 1"]
        self.assertEqual(h1, ["Resumen pregunta a pregunta", "Lo que tengo que repasar",
                              "Preguntas que fallé o dejé en blanco", "Lo que ya domino", "Cómo usar este documento"])
        mal = [k for k, (_, _, e) in enumerate(self.info["estados"]) if e != "acierto"]
        h2 = [t for s, t in estilos if s == "Heading 2"]
        self.assertEqual(len(h2), len(mal))
        self.assertEqual(h2[0], f"Pregunta {mal[0] + 1} · {'— En blanco' if self.info['estados'][mal[0]][2] == 'blanco' else '✗ Incorrecta'}")
        tabla = d.tables[0]
        self.assertEqual(len(tabla.rows), len(self.datos) + 1)
        self.assertEqual([c.text for c in tabla.rows[0].cells], ["Nº", "Sección", "Estado"])
        estados = [r.cells[2].text for r in tabla.rows[1:]]
        self.assertEqual(sum(e == "✓ Correcta" for e in estados), self.info["cuenta"]["acierto"])
        self.assertEqual(sum(e == "✗ Incorrecta" for e in estados), self.info["cuenta"]["fallo"])
        self.assertEqual(sum(e == "— En blanco" for e in estados), self.info["cuenta"]["blanco"])
        texto = "\n".join(t for _, t in estilos)
        self.assertIn(self.info["mensaje"], texto)
        self.assertIn("Nota: " + self.info["nota"], texto)

    def test_markdown_para_el_chat(self):
        for pid, tipo, estado in self.info["estados"]:
            enunciado = re.sub(r"_{3,}", "[hueco]", self.datos[pid]["enunciado"])
            with self.subTest(pid):
                self.assertIn(enunciado, self.md)
        mal = self.md.split("## Preguntas que fallé o dejé en blanco")[1].split("## Lo que ya domino")[0]
        self.assertEqual(mal.count("\n### "), sum(e != "acierto" for _, _, e in self.info["estados"]))
        self.assertIn("## Lo que tengo que repasar\n- " + self.info["repasar"][0], self.md)
        self.assertTrue(self.md.rstrip().endswith(self.info["mensaje"]))
        self.assertIn("Te adjunto los resultados de mi test de", self.md)


# --- Varias correctas (multirrespuesta) ---------------------------------------------------

MULTIPLE = RAIZ / "examples" / "test-multiple.json"
PATRON = DATOS / "multirrespuesta-patron.json"   # 24/24 con 2 correctas, 19 en A,B, la A siempre


class TestMultirrespuesta(unittest.TestCase):
    def test_patron_de_la_usuaria_da_error(self):
        errores, avisos, _, _ = validar.analizar(leer(PATRON))
        texto = "\n".join(errores)
        self.assertIn("0 de 24 preguntas tienen 1", texto)
        self.assertIn("La A es correcta en 24 de 24", texto)
        self.assertIn("A, B en 19 de 24", texto)
        self.assertTrue(any("empiezan siempre por la A" in a for a in avisos["multirrespuesta"]))
        self.assertTrue(any('"A, B"' in a and "7,9/10" in a for a in avisos["estrategia_ciega"]), avisos["estrategia_ciega"])
        r = validar.reparto_multi(leer(PATRON))
        ciega = dict(r["ciega"])
        self.assertGreater(ciega["A, B"], 5)
        self.assertAlmostEqual(ciega["A, B"], 10 * 19 / 24)
        salida = ejecutar("validar.py", PATRON)
        self.assertEqual(salida.returncode, 1)
        self.assertIn("ERRORES (7)", salida.stdout)  # 4 de letras: la regla de 20-45 % con 12 o más preguntas
        self.assertIn('siempre "A, B" 7,9/10', salida.stdout)

    def test_enunciado_delata_el_numero_de_correctas(self):
        # Segunda prueba real: reparto bueno (11 con una, 13 con dos), pero las de dos correctas tienen
        # enunciados de dos partes y las de una, en singular; D en el 54 % y B en el 17 %.
        datos = leer(DATOS / "multirrespuesta-enunciado.json")
        errores, avisos, _, _ = validar.analizar(datos)
        self.assertFalse(any("[reparto]" in e for e in errores))
        self.assertTrue(any("La D es correcta en 13 de 24" in e for e in errores), errores)
        self.assertTrue(any("La B es correcta en 4 de 24" in e for e in errores), errores)
        self.assertFalse(any("La A" in e or "La C" in e for e in errores))
        aviso = [a for a in avisos["multirrespuesta"] if "gramática del enunciado" in a]
        self.assertEqual(len(aviso), 1, avisos["multirrespuesta"])
        self.assertIn("en el 100% de las preguntas", aviso[0])
        acierto, delatadas = validar.prediccion_por_enunciado(datos["preguntas"])
        self.assertEqual((acierto, len(delatadas)), (1.0, 24))

    def test_pistas_del_enunciado(self):
        pista = validar.pista_numero
        for texto in ("¿Qué dos estrategias regulan la glucólisis?", "Biosíntesis y función del colesterol:",
                      "¿Cómo se obtiene y se interconvierte la glucosa?", "¿Qué enzimas intervienen?", "¿Cuáles son ciertas?"):
            self.assertEqual(pista(texto), 2, texto)
        for texto in ("¿Qué enzima limita la velocidad?", "¿Qué fenotipo produce el déficit?", "¿Cuál es correcta?"):
            self.assertEqual(pista(texto), 1, texto)
        for texto in ("Sobre la glucólisis:", "Respecto al ciclo de Krebs, señala lo que corresponde.", "¿Qué ocurre después?",
                      "Las plaquetas liberan señales. ¿Qué liberan?", "¿A qué se debe?"):
            self.assertIsNone(pista(texto), texto)

    def test_enunciados_neutros_o_mezclados_no_avisan(self):
        datos = copy.deepcopy(leer(DATOS / "multirrespuesta-enunciado.json"))
        neutros = ["Sobre la {}:", "Respecto a la {}, señala lo que corresponde.", "En cuanto a la {}:"]
        for n, p in enumerate(datos["preguntas"]):
            p["enunciado"] = neutros[n % 3].format(f"vía número {n + 1}")
        self.assertEqual(validar.prediccion_por_enunciado(datos["preguntas"])[0], 0.0)
        self.assertFalse(any("gramática" in a for a in validar.avisos_patron(datos).get("multirrespuesta", [])))
        _, avisos, _, _ = validar.analizar(leer(MULTIPLE))   # el ejemplo mezcla: un plural con una correcta
        self.assertEqual(avisos, {})

    def test_letras_estricto_con_12_o_mas(self):
        datos = copy.deepcopy(leer(MULTIPLE))     # 12 preguntas: entre 3 y 5 por letra (20-45 %)
        errores = validar.errores_reparto(datos)
        self.assertEqual(errores, [])
        p = datos["preguntas"][0]                 # p01: B -> D sube a 5 (sigue valiendo) y B baja a 4
        p["correcta"], p["tecnica_distractor"] = [3], ["concepto_vecino", "dato_parcial", "funcion_opuesta", None]
        self.assertEqual(validar.errores_reparto(datos), [])
        q = datos["preguntas"][3]                 # p04: B,D -> A,D: D pasa a 5 y B a 3
        q["correcta"] = [0, 3]
        q["tecnica_distractor"] = [None, "dato_parcial", "funcion_opuesta", None]
        r = datos["preguntas"][4]                 # p05: A,B -> C,D: D a 6 (50 %): error
        r["correcta"] = [2, 3]
        r["tecnica_distractor"] = ["concepto_vecino", "inversion_causa_efecto", None, None]
        self.assertTrue(any("La D es correcta en 6 de 12" in e for e in validar.errores_reparto(datos)),
                        validar.errores_reparto(datos))

    def test_no_se_genera_html_con_el_patron(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(ejecutar("generar_html.py", PATRON, Path(tmp) / "p.html").returncode, 1)

    def test_ejemplo_bien_repartido_sin_avisos(self):
        errores, avisos, nota, cats = validar.analizar(leer(MULTIPLE))
        self.assertEqual((errores, avisos, nota), ([], {}, 10.0))
        self.assertIn("estrategia_ciega", cats)
        r = validar.reparto_multi(leer(MULTIPLE))
        self.assertEqual(r["n"], 12)
        self.assertTrue(4 <= r["por_k"][1] <= 8)
        self.assertTrue(all(nota <= 5 for _, nota in r["ciega"]))
        self.assertEqual(ejecutar("validar.py", MULTIPLE).returncode, 0)

    def test_puntuacion_todo_o_nada_y_parcial(self):
        p = validar.puntuar_multi
        self.assertEqual(p({0, 2}, {0, 2}, "todo_o_nada"), 1)
        self.assertEqual(p({0, 2}, {0}, "todo_o_nada"), 0)
        self.assertEqual(p({0, 2}, {0, 1, 2}, "todo_o_nada"), 0)
        self.assertEqual(p({0, 2}, {0}, "parcial"), 0.5)
        self.assertEqual(p({0, 2}, {0, 1, 2}, "parcial"), 0.5)
        self.assertEqual(p({0, 2}, {0, 1}, "parcial"), 0)       # +1/2 -1/2
        self.assertEqual(p({0, 2}, {1, 3}, "parcial"), 0)       # mínimo 0
        self.assertEqual(p({1}, {1, 2}, "parcial"), 0)
        self.assertAlmostEqual(p({0, 1, 3}, {0, 1}, "parcial"), 2 / 3)
        self.assertEqual(p({0, 2}, set(), "parcial"), 0)

    def _con(self, cambio) -> list[str]:
        datos = copy.deepcopy(leer(MULTIPLE))
        cambio(datos)
        return validar.errores_esquema(datos)

    def test_errores_de_esquema(self):
        def todas(d): d["preguntas"][1]["correcta"] = [0, 1, 2, 3]
        def fuera_de_rango(d): d["preguntas"][1]["correcta"] = [0, 1, 2]
        def sin_rango(d): del d["meta"]["correctas_por_pregunta"]
        def dice_cuantas(d): d["preguntas"][1]["enunciado"] = "Señala las dos respuestas correctas sobre el objetivo."
        def tecnica_mal(d): d["preguntas"][1]["tecnica_distractor"] = [None, "generalizacion", "dato_parcial", None]
        def lista_en_multiple(d): d["preguntas"][1]["tipo"] = "multiple"
        for cambio, texto in [(todas, "como mucho 3"), (fuera_de_rango, "fuera de meta.correctas_por_pregunta"),
                              (sin_rango, "correctas_por_pregunta es obligatoria"), (dice_cuantas, "cuántas correctas"),
                              (tecnica_mal, "null en la posición de cada correcta"),
                              (lista_en_multiple, "usa el tipo 'multirrespuesta'")]:
            with self.subTest(cambio.__name__):
                self.assertTrue(any(texto in e for e in self._con(cambio)), self._con(cambio))

    def test_reglas_antirrepeticion_tambien_aplican(self):
        datos = copy.deepcopy(leer(MULTIPLE))
        p = datos["preguntas"][1]                 # correctas A y C
        p["opciones"][3] = "Nunca"               # muy corta, y absoluta solo en un distractor
        avisos = validar.avisos_patron(datos)
        self.assertTrue(any("p02" in a for a in avisos.get("longitud_opciones", [])), avisos)
        self.assertTrue(any("p02" in a and "nunca" in a for a in avisos.get("absolutas", [])), avisos)

    def test_caso_gemini_sin_codigo_da_error(self):
        # Prueba real en Gemini sin código: 30 preguntas "1-3", 25 con A, B, C, una con las 4,
        # ninguna con 1 correcta, la D correcta solo una vez y el distractor D con "siempre".
        claves = [[0, 1, 2]] * 25 + [[0, 1, 2, 3], [0, 1], [1, 2], [0, 2], [0, 1]]
        preguntas = []
        for i, c in enumerate(claves, 1):
            preguntas.append({
                "id": f"p{i:02d}", "tipo": "multirrespuesta", "nivel_cognitivo": "recordar",
                "tecnica_distractor": [None if j in c else "concepto_vecino" for j in range(4)],
                "enunciado": f"Sobre el apartado {i} del tema:",
                "opciones": [f"Afirmación cierta {i}a", f"Afirmación cierta {i}b", f"Afirmación cierta {i}c",
                             f"La enzima {i} actúa siempre y exclusivamente así"],
                "correcta": c, "explicacion": f"Explicación {i}.", "dificultad": 1, "seccion": "S",
            })
        datos = {"meta": {"titulo": "Gemini", "asignatura": "x", "nivel": "universidad", "penalizacion": "ninguna",
                          "fuente": "x", "secciones": ["S"], "correctas_por_pregunta": "1-3",
                          "puntuacion_multirrespuesta": "todo_o_nada"}, "preguntas": preguntas}
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "gemini.json"
            ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
            salida = ejecutar("validar.py", ruta)
        self.assertEqual(salida.returncode, 1, salida.stdout)
        self.assertIn("ERRORES", salida.stdout)
        self.assertIn("4 opciones no pueden ser correctas", salida.stdout)
        # Sin la pregunta de 4 correctas, el reparto sigue dando error y la D absoluta, aviso.
        datos["preguntas"][25]["correcta"] = [0, 1, 3]
        datos["preguntas"][25]["tecnica_distractor"] = [None, None, "concepto_vecino", None]
        errores, avisos, _, _ = validar.analizar(datos)
        texto = "\n".join(errores)
        self.assertIn("0 de 30 preguntas tienen 1", texto)
        self.assertIn("A, B, C en 25 de 30", texto)
        self.assertIn("La D es correcta en 1 de 30", texto)
        self.assertTrue(any("siempre" in a and "exclusivamente" in a for a in avisos["absolutas"]), avisos)

    def test_tablas_de_claves_pasan_validar(self):
        spec = importlib.util.spec_from_file_location("generar_claves", RAIZ.parents[1] / "tools" / "generar_claves.py")
        claves_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(claves_mod)
        texto = (RAIZ / "references" / "claves.md").read_text(encoding="utf-8")
        tablas = claves_mod.leer_tablas(texto)
        self.assertEqual(len(tablas), 3 * 7 * 3)
        for rango, n, claves in tablas:
            with self.subTest(rango=rango, n=n):
                self.assertEqual(len(claves), n)
                datos = claves_mod.test_sintetico(rango, claves)
                with tempfile.TemporaryDirectory() as tmp:
                    ruta = Path(tmp) / "t.json"
                    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
                    salida = ejecutar("validar.py", ruta)
                self.assertNotEqual(salida.returncode, 1, salida.stdout)
                avisos = validar.avisos_patron(datos)
                for cat in ("posicion", "multirrespuesta", "estrategia_ciega"):
                    self.assertEqual(avisos.get(cat, []), [], (cat, avisos.get(cat)))
                self.assertEqual(claves_mod.problemas(rango, claves), [])

    def test_contiguas_siempre(self):
        datos = copy.deepcopy(leer(MULTIPLE))
        for p in datos["preguntas"]:
            if len(p["correcta"]) == 2:
                p["correcta"] = [1, 2]
                p["tecnica_distractor"] = ["concepto_vecino", None, None, "dato_parcial"]
        avisos = validar.avisos_patron(datos)
        self.assertTrue(any("letras seguidas" in a for a in avisos["multirrespuesta"]))

    def test_exportar(self):
        datos = leer(MULTIPLE)
        avisos = io.StringIO()
        with contextlib.redirect_stderr(avisos):
            gift = exportar.a_gift(datos)
            kahoot = exportar.a_kahoot(datos)
        self.assertIn("\t~%50%Tapar cuanto antes", gift)
        self.assertIn("\t~%-50%Impedir de forma definitiva", gift)
        self.assertIn("\t~%100%El músculo liso", gift)        # una correcta: casillas igualmente (sin "=")
        self.assertNotIn("\t=", gift)
        self.assertIn("(puede haber 1 o 2 correctas)", gift)
        self.assertIn("GIFT no admite \"todo o nada\"", avisos.getvalue())
        self.assertEqual(len(list(csv.reader(io.StringIO(kahoot)))), 1)  # solo la cabecera
        self.assertIn("omitidas 12 de varias correctas", avisos.getvalue())
        parcial = copy.deepcopy(datos)
        parcial["meta"]["puntuacion_multirrespuesta"] = "parcial"
        avisos = io.StringIO()
        with contextlib.redirect_stderr(avisos):
            exportar.a_gift(parcial)
        self.assertEqual(avisos.getvalue(), "")
        anki = exportar.a_anki(datos)
        self.assertIn("A) Tapar cuanto antes el agujero del vaso; C) Retirar el tapón", anki)
        quizlet = exportar.a_quizlet(datos).splitlines()
        self.assertEqual(len(quizlet), 12)
        self.assertTrue(all(l.count("\t") == 1 for l in quizlet))

    @unittest.skipUnless(importlib.util.find_spec("docx"), "python-docx no instalado")
    def test_exportar_docx(self):
        from docx import Document
        with tempfile.TemporaryDirectory() as tmp:
            salida = exportar.exportar(MULTIPLE, "docx", Path(tmp) / "t.docx")
            texto = "\n".join(p.text for p in Document(str(salida)).paragraphs)
        self.assertIn("(puede haber 1 o 2 correctas)", texto)
        self.assertIn("A) Factores II y VII; D) Factores IX y X", texto)


class TestPuntuacionMultiEnJs(unittest.TestCase):
    """La lógica del HTML (Node) puntúa igual que validar.py y resume bien el intento."""

    @classmethod
    def setUpClass(cls):
        exigir(shutil.which("node"), "Node.js")
        with tempfile.TemporaryDirectory() as tmp:
            html_test = generar_html.generar(MULTIPLE, Path(tmp) / "m.html", "ciencias")
            r = subprocess.run(["node", str(HARNESS.with_name("puntuar_multi.js")), str(html_test)],
                               check=True, capture_output=True, text=True, encoding="utf-8")
        cls.res = json.loads(r.stdout)

    def test_igual_que_python(self):
        for c in self.res["casos"]:
            with self.subTest(c):
                esperado = validar.puntuar_multi(set(c["correctas"]), set(c["marcadas"]), c["modo"])
                puntos = c["puntos"] if c["puntos"] is not None else 0
                self.assertAlmostEqual(puntos, esperado)
                if not c["marcadas"]:
                    self.assertEqual(c["estado"], "blanco")
                elif esperado == 1:
                    self.assertEqual(c["estado"], "acierto")
                elif esperado == 0:
                    self.assertEqual(c["estado"], "fallo")
                else:
                    self.assertEqual(c["estado"], "parcial")

    def test_nota_del_intento(self):
        # Parcial: (1 + 0,5 + 0 + 0) / 4; la penalización 1/3 no se aplica a estas preguntas.
        self.assertEqual(self.res["parcial"]["nota"], "3,75 / 10")
        self.assertEqual(self.res["parcial"]["linea"], "1 correcta · 1 parcial · 1 incorrecta · 1 en blanco de 4")
        # Todo o nada: (1 - 1/3 - 1/3 + 0) / 4.
        self.assertEqual(self.res["todo_o_nada"]["nota"], "0,83 / 10")
        self.assertIn("solo puntúan si marcas exactamente las correctas", self.res["todo_o_nada"]["penalizacion"])
        md = self.res["parcial"]["markdown"]
        self.assertIn("### 2. ◐ Parcial · S", md)
        self.assertIn("- Te faltó marcar: c\n- Puntos: 0,5 de 1", md)
        self.assertIn("- Marcaste de más: c", md)
        self.assertIn("[puede haber 1 o 2 correctas]", md)
        self.assertEqual(self.res["indicaciones"][0], "Marca 1 o 2 respuestas: puede haber una o dos correctas.")


# Responde las de varias correctas: i % 4 == 0 exactas con el teclado (1-4 y Enter); 1, todas las
# correctas y una incorrecta con clics; 2, en blanco con B; 3, solo la primera correcta. Guarda en
# <body data-multi> lo marcado y las marcas que pone cada opción tras comprobar.
CONDUCTOR_MULTI = """<script>
(function () {
  var datos = JSON.parse(document.getElementById("datos-test").textContent);
  var porEnunciado = {};
  datos.preguntas.forEach(function (p) { porEnunciado[p.enunciado.replace(/\\s+/g, " ").trim()] = p; });
  function tecla(k) { document.dispatchEvent(new KeyboardEvent("keydown", { key: k, bubbles: true })); }
  var registro = [];
  var n = Number(document.getElementById("progreso").getAttribute("aria-valuemax"));
  for (var i = 0; i < n; i++) {
    var p = porEnunciado[document.getElementById("enunciado").textContent.replace(/\\s+/g, " ").trim()];
    var botones = document.querySelectorAll("#respuestas .opcion");
    var orig = [];
    for (var k = 0; k < botones.length; k++) orig.push(p.opciones.indexOf(botones[k].querySelector(".texto").textContent));
    var indicacion = document.getElementById("indicacion").textContent;
    var casillas = Array.prototype.every.call(botones, function (b) { return b.getAttribute("role") === "checkbox"; });
    var quiero = [], modo = i % 4;
    if (modo === 0) quiero = p.correcta.slice();
    if (modo === 1) quiero = p.correcta.concat([[0, 1, 2, 3].filter(function (x) { return p.correcta.indexOf(x) < 0; })[0]]);
    if (modo === 3) quiero = [p.correcta[0]];
    var pos = quiero.map(function (o) { return orig.indexOf(o); });
    if (modo === 0) { pos.forEach(function (k) { tecla(String(k + 1)); }); tecla("Enter"); }
    else if (modo === 2) tecla("b");
    else { pos.forEach(function (k) { botones[k].click(); }); document.getElementById("btn-comprobar").click(); }
    var marcas = {};
    for (k = 0; k < botones.length; k++) {
      var c = ["es-correcta", "es-falta", "es-fallo"].filter(function (x) { return botones[k].classList.contains(x); });
      marcas[orig[k]] = [c[0] || "", botones[k].querySelector(".marca").textContent];
    }
    registro.push({ id: p.id, marcadas: quiero, marcas: marcas, indicacion: indicacion, casillas: casillas,
      veredicto: document.querySelector("#feedback .veredicto").textContent });
    document.getElementById("btn-siguiente").click();
  }
  document.body.dataset.multi = JSON.stringify(registro);
})();
</script>"""


class TestMultirrespuestaEnNavegador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        exigir(navegador(), "Chrome, Chromium o Edge (o la variable CHROME con su ruta)")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.datos = {p["id"]: p for p in leer(MULTIPLE)["preguntas"]}
        cls.doms = {}
        for modo in ("todo_o_nada", "parcial"):
            fuente = leer(MULTIPLE)
            fuente["meta"]["puntuacion_multirrespuesta"] = modo
            entrada = Path(cls.tmp.name) / f"{modo}.json"
            entrada.write_text(json.dumps(fuente, ensure_ascii=False), encoding="utf-8")
            pagina = generar_html.generar(entrada, Path(cls.tmp.name) / f"{modo}.html", "ciencias")
            texto = pagina.read_text(encoding="utf-8")
            cierre = texto.rfind("</body>")
            pagina.write_text(texto[:cierre] + CONDUCTOR_MULTI + texto[cierre:], encoding="utf-8")
            with tempfile.TemporaryDirectory() as perfil:
                r = subprocess.run([navegador(), "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={perfil}",
                                    "--virtual-time-budget=5000", "--dump-dom", pagina.resolve().as_uri()],
                                   capture_output=True, timeout=120)
            cls.doms[modo] = r.stdout.decode("utf-8", "replace")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def registro(self, modo):
        return json.loads(html.unescape(re.search(r'data-multi="([^"]*)"', self.doms[modo]).group(1)))

    def test_casillas_y_marcas_tras_comprobar(self):
        registro = self.registro("todo_o_nada")
        self.assertEqual(len(registro), 12)
        for r in registro:
            p = self.datos[r["id"]]
            with self.subTest(r["id"]):
                self.assertTrue(r["casillas"])
                self.assertEqual(r["indicacion"], "Marca 1 o 2 respuestas: puede haber una o dos correctas.")
                for o in range(4):
                    clase, texto = r["marcas"][str(o)]
                    buena, marcada = o in p["correcta"], o in r["marcadas"]
                    if buena and marcada:
                        self.assertEqual((clase, texto), ("es-correcta", "Correcta · la marcaste"))
                    elif buena:
                        self.assertEqual((clase, texto), ("es-falta", "Correcta · no la marcaste") if r["marcadas"]
                                         else ("es-correcta", "Correcta"))
                    elif marcada:
                        self.assertEqual((clase, texto), ("es-fallo", "Incorrecta · la marcaste"))
                    else:
                        self.assertEqual((clase, texto), ("", ""))

    def _estados(self, modo):
        esperados = []
        for r in self.registro(modo):
            p = self.datos[r["id"]]
            puntos = validar.puntuar_multi(set(p["correcta"]), set(r["marcadas"]), modo)
            esperados.append("blanco" if not r["marcadas"] else "acierto" if puntos == 1
                             else "fallo" if puntos == 0 else "parcial")
        return esperados

    def test_revision_y_nota(self):
        for modo in ("todo_o_nada", "parcial"):
            with self.subTest(modo):
                dom = self.doms[modo]
                items = items_revision(dom)
                esperados = self._estados(modo)
                self.assertEqual([i["estado"] for i in items], esperados)
                registro = self.registro(modo)
                veredictos = {"acierto": "Correcto.", "fallo": "Incorrecto.", "blanco": "En blanco."}
                for r, e in zip(registro, esperados):
                    self.assertEqual(r["veredicto"], veredictos.get(e, "Parcial: 0,5 de 1 punto."))
                puntos = [validar.puntuar_multi(set(self.datos[r["id"]]["correcta"]), set(r["marcadas"]), modo)
                          for r in registro]
                nota = re.search(r'id="nota">(.*?)<', dom).group(1)
                self.assertEqual(nota, f"{round(sum(puntos) / 12 * 10, 2):g}".replace(".", ",") + " / 10")
                for i in items:
                    if i["estado"] in ("fallo", "parcial"):
                        p = self.datos[i["id"]]
                        self.assertEqual(i["filas"]["Correctas"], " · ".join(p["opciones"][k] for k in sorted(p["correcta"])))
                        self.assertTrue("Te faltó marcar" in i["filas"] or "Marcaste de más" in i["filas"])
        self.assertIn("parcial", self._estados("parcial"))
        self.assertNotIn("parcial", self._estados("todo_o_nada"))
        self.assertRegex(self.doms["parcial"], r'data-filtro="parcial" aria-pressed="false">Solo parciales \(\d+\)')


# --- Solo huecos y respuesta corta -------------------------------------------------------

HUECOS = RAIZ / "examples" / "test-huecos.json"
CORTA = RAIZ / "examples" / "test-respuesta-corta.json"


class TestHuecosYCortaValidar(unittest.TestCase):
    def test_ejemplos_sin_avisos(self):
        for fuente in (HUECOS, CORTA):
            with self.subTest(fuente.name):
                errores, avisos, nota, cats = validar.analizar(leer(fuente))
                self.assertEqual((errores, avisos, nota), ([], {}, 10.0))
        self.assertIn("huecos", validar.analizar(leer(HUECOS))[3])
        self.assertIn("respuesta_corta", validar.analizar(leer(CORTA))[3])
        self.assertNotIn("tecnica_distractor", validar.analizar(leer(CORTA))[3])

    def _huecos(self, cambio):
        datos = copy.deepcopy(leer(HUECOS))
        cambio(datos)
        return validar.errores_esquema(datos), (validar.avisos_patron(datos) if not validar.errores_esquema(datos) else {})

    def test_errores_de_esquema_huecos(self):
        def pocos(d): d["preguntas"][1]["enunciado"] = "Solo ___ y ___ huecos."; d["preguntas"][1]["correcta"] = [["a"], ["b"]]
        def desalineada(d): d["preguntas"][1]["correcta"] = [["endotelio"], ["colágeno"]]
        def sin_distractores(d): del d["preguntas"][0]["distractores_banco"]
        def distractor_correcto(d): d["preguntas"][0]["distractores_banco"] = ["calibre"]
        def sin_banco(d): d["meta"]["banco_palabras"] = False; del d["preguntas"][0]["distractores_banco"]
        casos = [(pocos, "entre 3 y 6 huecos"), (desalineada, "una lista de respuestas aceptadas por hueco"),
                 (sin_distractores, "distractores_banco"), (distractor_correcto, "es una respuesta aceptada")]
        for cambio, texto in casos:
            with self.subTest(cambio.__name__):
                errores, _ = self._huecos(cambio)
                self.assertTrue(any(texto in e for e in errores), errores)
        self.assertEqual(self._huecos(sin_banco)[0], [])   # sin banco, los distractores no hacen falta

    def test_avisos_huecos(self):
        def trivial(d): d["preguntas"][0]["enunciado"] = "El músculo liso ___ contrae y reduce su diámetro."; d["preguntas"][0]["correcta"] = ["se"]
        def ya_escrito(d): d["preguntas"][4]["enunciado"] = "La trombina convierte el fibrinógeno en filamentos de ___, y la fibrina forma la red."
        def articulo(d): d["preguntas"][4]["enunciado"] = "La trombina convierte una proteína soluble en la ___."
        for cambio, texto in [(trivial, "no es un concepto clave"), (ya_escrito, "ya aparece escrito"),
                              (articulo, "justo delante")]:
            with self.subTest(cambio.__name__):
                errores, avisos = self._huecos(cambio)
                self.assertEqual(errores, [])
                self.assertTrue(any(texto in a for a in avisos.get("huecos", [])), avisos)
        # Sin banco de palabras, el artículo delante no permite elegir entre opciones: no avisa.
        def articulo_sin_banco(d):
            articulo(d)
            d["meta"]["banco_palabras"] = False
        self.assertNotIn("huecos", self._huecos(articulo_sin_banco)[1])

    def _corta(self, cambio):
        datos = copy.deepcopy(leer(CORTA))
        cambio(datos["preguntas"][0])
        errores = validar.errores_esquema(datos)
        return errores, ({} if errores else validar.avisos_patron(datos))

    def test_errores_y_avisos_respuesta_corta(self):
        def sin_modelo(q): del q["respuesta_modelo"]
        def un_punto(q): q["puntos_clave"] = ["Reduce el diámetro del vaso"]
        def cinco(q): q["puntos_clave"] = q["puntos_clave"] + ["Dura muy poco tiempo", "Es un espasmo vascular"]
        def fuera_del_modelo(q): q["puntos_clave"][1] = "Lo provoca la adrenalina"
        def con_correcta(q): q["correcta"] = ["x"]
        for cambio, texto in [(sin_modelo, "respuesta_modelo"), (un_punto, "de 2 a 4"), (cinco, "de 2 a 4"),
                              (fuera_del_modelo, "no está en la respuesta modelo"), (con_correcta, "no lleva 'correcta'")]:
            with self.subTest(cambio.__name__):
                self.assertTrue(any(texto in e for e in self._corta(cambio)[0]), self._corta(cambio)[0])
        def generico(q): q["puntos_clave"][0] = "Reduce el diámetro del vaso, etc."   # está en el modelo, pero es vago
        errores, avisos = self._corta(generico)
        self.assertEqual(errores, [])
        self.assertTrue(any("genérico" in a for a in avisos["respuesta_corta"]), avisos)

    def test_exportar(self):
        avisos = io.StringIO()
        with contextlib.redirect_stderr(avisos):
            gift_h = exportar.a_gift(leer(HUECOS))
            gift_c = exportar.a_gift(leer(CORTA))
            exportar.a_kahoot(leer(HUECOS))
            exportar.a_kahoot(leer(CORTA))
        for n in range(1, 5):
            self.assertIn(f"::h04-{n}::", gift_h)
        self.assertIn("se une al factor (1) {=VII =7 =siete####", gift_h)
        self.assertIn("se une al factor (1) …, y la intrínseca empieza con el factor (2) {=XII", gift_h)
        self.assertIn("::r01::¿Por qué la vasoconstricción no basta para detener la hemorragia? {####Respuesta modelo\\: ", gift_c)
        self.assertEqual(gift_c.count("::r0"), 6)
        self.assertIn("omitidas 8 de huecos", avisos.getvalue())
        self.assertIn("omitidas 6 de respuesta corta", avisos.getvalue())
        anki = exportar.a_anki(leer(HUECOS))
        self.assertIn("(1) _____", anki)
        self.assertIn("Banco de palabras: ", anki)
        self.assertIn("(1) endotelio · (2) colágeno · (3) von Willebrand / Willebrand", anki)
        quizlet = exportar.a_quizlet(leer(CORTA)).splitlines()
        self.assertEqual(len(quizlet), 6)
        self.assertIn("Puntos clave: Reduce el diámetro del vaso; Dura poco;", quizlet[0])

    @unittest.skipUnless(importlib.util.find_spec("docx"), "python-docx no instalado")
    def test_exportar_docx(self):
        from docx import Document
        with tempfile.TemporaryDirectory() as tmp:
            texto = "\n".join(p.text for p in Document(str(exportar.exportar(HUECOS, "docx", Path(tmp) / "h.docx"))).paragraphs)
            corta = "\n".join(p.text for p in Document(str(exportar.exportar(CORTA, "docx", Path(tmp) / "c.docx"))).paragraphs)
        self.assertIn("(1) ______________", texto)
        self.assertIn("Banco de palabras:", texto)
        self.assertIn("_" * 70, corta)
        self.assertIn("Puntos clave: Reduce el diámetro del vaso", corta)


class TestHuecosYCortaEnJs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        exigir(shutil.which("node"), "Node.js")
        with tempfile.TemporaryDirectory() as tmp:
            html_test = generar_html.generar(HUECOS, Path(tmp) / "h.html", "ciencias")
            r = subprocess.run(["node", str(HARNESS.with_name("puntuar_huecos_corta.js")), str(html_test)],
                               check=True, capture_output=True, text=True, encoding="utf-8")
        cls.res = json.loads(r.stdout)

    def test_correccion_de_huecos(self):
        h = {(c["valor"], c["aceptadas"][0]): c for c in self.res["huecos"]}
        self.assertTrue(h[("FIBRINOGENO", "fibrinógeno")]["ok"])                  # sin tildes ni mayúsculas
        self.assertTrue(h[("  fibrinógeno. ", "fibrinógeno")]["ok"])             # puntuación y espacios de los extremos
        self.assertTrue(h[("Tromboxano", "tromboxano A2")]["ok"])                # sinónimo de la lista
        self.assertTrue(h[("7", "VII")]["ok"])
        for valor in ("fibrinojeno", "plasminogenos"):                           # una letra: fallo con sugerencia
            c = next(x for x in self.res["huecos"] if x["valor"] == valor)
            self.assertFalse(c["ok"])
            self.assertEqual(c["sugerencia"], c["aceptadas"][0])
        self.assertIsNone(h[("trombina", "plasmina")]["sugerencia"])
        self.assertIsNone(h[("Y", "X")]["sugerencia"])                           # palabras de 1-2 letras: sin sugerencia
        self.assertTrue(h[("", "fibrina")]["vacio"])

    def test_texto_cada_hueco_puntua(self):
        t = self.res["texto"]
        self.assertEqual((t["estado"], t["peso"], t["aciertos"]), ("parcial", 4, 2))
        self.assertAlmostEqual(t["puntos"], 2 - 1 / 3)                            # el mal rellenado resta; el vacío no
        self.assertEqual(t["detalle"][2]["sugerencia"], "tres")

    def test_respuesta_corta_autoevaluacion(self):
        en_blanco, escrita = self.res["corta"]
        self.assertTrue(all(c["estado"] == "blanco" for c in en_blanco))
        self.assertEqual([c["estado"] for c in escrita], ["fallo", "parcial", "parcial", "acierto"])
        self.assertAlmostEqual(escrita[2]["puntos"], 2 / 3)

    def test_resumen_y_markdown(self):
        r = self.res["resumen"]
        # Pesos: texto 4 + corta 1 + corta 1 + hueco 1 = 7. Puntos: 2 - 1/3 + 2/3 + 0 - 1/3 = 2.
        self.assertEqual(r["nota"], "2,86 / 10")
        self.assertIn("cada hueco cuenta un punto", r["penalizacion"])
        self.assertIn("Corrige también mis respuestas escritas", r["mensaje"])
        md = self.res["markdown"]
        self.assertIn("## Mis respuestas escritas (para corregirlas)", md)
        self.assertIn("- Mi respuesta, tal cual la escribí:\n  > Porque A.\n  > Y también B, creo.", md)
        self.assertIn("- Puntos clave: ✓ A · ✓ B · ○ C", md)
        self.assertIn("a [hueco 1] b [hueco 2] c [hueco 3] d [hueco 4].", md)
        self.assertIn("- Hueco 3: ✗ tes → tres (¿quisiste decir «tres»?", md)
        self.assertIn("- Ojo: ¿quisiste decir «fibrinógeno»?", md)
        fallé = md.split("## Preguntas que fallé o dejé en blanco")[1].split("## Mis respuestas escritas")[0]
        self.assertNotIn("¿Por qué?", fallé)                                    # las escritas van aparte
        self.assertEqual(self.res["sinHuecos"], ["a [hueco] b", "a [hueco 1] b [hueco 2] c"])

    @unittest.skipUnless(importlib.util.find_spec("docx"), "python-docx no instalado")
    def test_docx(self):
        import base64
        from docx import Document
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "r.docx"
            ruta.write_bytes(base64.b64decode(self.res["docx"]))
            with zipfile.ZipFile(ruta) as z:
                self.assertIsNone(z.testzip())
            parrafos = [(p.style.name, p.text) for p in Document(str(ruta)).paragraphs]
        h1 = [t for s, t in parrafos if s == "Heading 1"]
        self.assertIn("Mis respuestas escritas (para corregirlas)", h1)
        textos = [t for _, t in parrafos]
        self.assertIn("Porque A.", textos)
        self.assertIn("Y también B, creo.", textos)                             # una línea por párrafo, tal cual


# Contesta el test de huecos: sueltos (i % 4) 0 bien escrito sin tildes y en mayúsculas, 1 con el banco,
# 2 con una letra mal, 3 en blanco; textos (i % 2) 0 todo bien con Enter entre huecos, 1 el primero con el
# banco, el segundo con una letra mal y el resto vacíos. Respuesta corta (i % 3): 0 escribe y marca todos los
# puntos con el teclado, 1 escribe y marca el primero con clic, 2 en blanco.
CONDUCTOR_HUECOS = """<script>
(function () {
  var datos = JSON.parse(document.getElementById("datos-test").textContent);
  var por = {};
  datos.preguntas.forEach(function (p) { por[p.id] = p; });
  function tecla(k, en) { (en || document).dispatchEvent(new KeyboardEvent("keydown", { key: k, bubbles: true })); }
  function sinTildes(s) { return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, ""); }
  function chip(palabra) {
    var c = Array.prototype.filter.call(document.querySelectorAll(".chip"), function (b) { return b.textContent === palabra; })[0];
    c.click();
  }
  function malUnaLetra(s) { return s.slice(0, -1) + (s.slice(-1) === "x" ? "y" : "x"); }
  var registro = [], cuentas = { huecos: 0, huecos_texto: 0, respuesta_corta: 0 };
  var n = Number(document.getElementById("progreso").getAttribute("aria-valuemax"));
  for (var k = 0; k < n; k++) {
    var p = por[document.getElementById("enunciado").dataset.id], i = cuentas[p.tipo]++, r = { id: p.id, tipo: p.tipo };
    if (p.tipo === "huecos") {
      var modo = i % 4; r.modo = modo;
      if (modo === 3) document.getElementById("btn-blanco").click();
      else {
        if (modo === 1) chip(p.correcta[0]);
        else document.getElementById("campo-hueco").value = modo === 0 ? sinTildes(p.correcta[0]).toUpperCase() : malUnaLetra(p.correcta[0]);
        document.getElementById("btn-comprobar").click();
      }
      r.banco = Array.prototype.map.call(document.querySelectorAll(".chip"), function (b) { return b.textContent; });
    } else if (p.tipo === "huecos_texto") {
      var campos = document.querySelectorAll(".hueco-campo");
      r.modo = i % 2;
      if (r.modo === 0) {
        for (var j = 0; j < campos.length; j++) { campos[j].focus(); campos[j].value = p.correcta[j][0]; tecla("Enter", campos[j]); }
        r.foco_tras_enter = document.activeElement && document.activeElement.className;
      } else {
        campos[0].focus(); chip(p.correcta[0][0]);
        campos[1].value = malUnaLetra(p.correcta[1][0]);
        document.getElementById("btn-comprobar").click();
      }
      r.soluciones = Array.prototype.map.call(document.querySelectorAll(".hueco-sol"), function (s) { return s.textContent; });
      r.valores = Array.prototype.map.call(campos, function (c) { return c.value; });
    } else {
      r.modo = i % 3;
      r.texto = r.modo === 2 ? "" : "Mi respuesta " + (k + 1) + ":\\nlínea dos.";
      document.getElementById("campo-corta").value = r.texto;
      document.getElementById("btn-ver").click();
      if (r.modo === 0) for (var m = 1; m <= p.puntos_clave.length; m++) tecla(String(m));
      if (r.modo === 1) document.querySelectorAll(".autoeval .punto")[0].click();
      r.cuenta = (document.getElementById("autoeval-cuenta") || {}).textContent || null;
    }
    r.feedback = document.getElementById("feedback").textContent;
    registro.push(r);
    document.getElementById("btn-siguiente").click();
  }
  document.body.dataset.registro = JSON.stringify(registro);
})();
</script>"""


def conducir(fuente: Path, carpeta: Path) -> str:
    pagina = generar_html.generar(fuente, carpeta / (fuente.stem + ".html"), "ciencias")
    texto = pagina.read_text(encoding="utf-8")
    cierre = texto.rfind("</body>")
    pagina.write_text(texto[:cierre] + CONDUCTOR_HUECOS + texto[cierre:], encoding="utf-8")
    with tempfile.TemporaryDirectory() as perfil:
        r = subprocess.run([navegador(), "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={perfil}",
                            "--virtual-time-budget=5000", "--dump-dom", pagina.resolve().as_uri()],
                           capture_output=True, timeout=120)
    return r.stdout.decode("utf-8", "replace")


class TestHuecosYCortaEnNavegador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        exigir(navegador(), "Chrome, Chromium o Edge (o la variable CHROME con su ruta)")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dom_h = conducir(HUECOS, Path(cls.tmp.name))
        cls.dom_c = conducir(CORTA, Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @staticmethod
    def registro(dom):
        return json.loads(html.unescape(re.search(r'data-registro="([^"]*)"', dom).group(1)))

    def test_huecos(self):
        datos = {p["id"]: p for p in leer(HUECOS)["preguntas"]}
        registro = self.registro(self.dom_h)
        self.assertEqual(len(registro), 8)
        esperado, puntos, pesos = {}, 0, 0
        for r in registro:
            p = datos[r["id"]]
            with self.subTest(r["id"]):
                if r["tipo"] == "huecos":
                    # Banco: la respuesta y sus distractores, sin nada más.
                    self.assertEqual(sorted(r["banco"]), sorted([p["correcta"][0]] + p["distractores_banco"]))
                    esperado[r["id"]] = ["acierto", "acierto", "fallo", "blanco"][r["modo"]]
                    puntos += r["modo"] in (0, 1)
                    pesos += 1
                    if r["modo"] == 2:
                        self.assertIn(f"¿Quisiste decir «{p['correcta'][0]}»?", r["feedback"])
                else:
                    k = len(p["correcta"])
                    pesos += k
                    if r["modo"] == 0:
                        esperado[r["id"]] = "acierto"
                        puntos += k
                        self.assertEqual(r["soluciones"], ["✓ Correcto"] * k)
                    else:
                        esperado[r["id"]] = "parcial"
                        puntos += 1
                        self.assertEqual(r["valores"][0], p["correcta"][0][0])   # puesto con el banco
                        self.assertEqual(r["soluciones"][0], "✓ Correcto")
                        self.assertEqual(r["soluciones"][1], f"✗ Era: {p['correcta'][1][0]} (por una letra)")
                        self.assertTrue(all(s.startswith("Era: ") for s in r["soluciones"][2:]))
                        self.assertIn(f"Parcial: 1 de {k} huecos.", r["feedback"])
                        self.assertIn(f"Hueco 2: ¿quisiste decir «{p['correcta'][1][0]}»?", r["feedback"])
        items = items_revision(self.dom_h)
        self.assertEqual({i["id"]: i["estado"] for i in items}, esperado)
        for i in items:
            if i["estado"] == "parcial":
                self.assertIn("Hueco 1", i["filas"])
                self.assertIn("Puntos", i["filas"])
        nota = re.search(r'id="nota">(.*?)<', self.dom_h).group(1)
        self.assertEqual(nota, f"{round(puntos / pesos * 10, 2):g}".replace(".", ",") + " / 10")

    def test_respuesta_corta(self):
        datos = {p["id"]: p for p in leer(CORTA)["preguntas"]}
        registro = self.registro(self.dom_c)
        self.assertEqual(len(registro), 6)
        items = {i["id"]: i for i in items_revision(self.dom_c)}
        puntos = 0
        for r in registro:
            p, i = datos[r["id"]], items[r["id"]]
            k = len(p["puntos_clave"])
            with self.subTest(r["id"]):
                self.assertEqual(i["filas"]["Respuesta modelo"], p["respuesta_modelo"])
                if r["modo"] == 2:
                    self.assertEqual(i["estado"], "blanco")
                    self.assertEqual(i["filas"]["Tu respuesta"], "(en blanco)")
                    continue
                self.assertIn(p["respuesta_modelo"], r["feedback"])
                # Tal cual, con su salto de línea (el volcado del DOM de Chrome en Windows lo da como CRLF).
                self.assertEqual(i["filas"]["Tu respuesta"].replace("\r\n", "\n"), r["texto"])
                marcados = k if r["modo"] == 0 else 1
                self.assertEqual(r["cuenta"], f"Autoevaluación: {marcados} de {k} puntos clave.")
                self.assertEqual(i["filas"]["Autoevaluación"], f"{marcados} de {k} puntos clave")
                self.assertEqual(i["estado"], "acierto" if marcados == k else "parcial")
                puntos += marcados / k
        nota = re.search(r'id="nota">(.*?)<', self.dom_c).group(1)
        self.assertEqual(nota, f"{round(puntos / 6 * 10, 2):g}".replace(".", ",") + " / 10")


class TestInsercionAMano(unittest.TestCase):
    """Sin poder ejecutar código, el HTML se hace leyendo la plantilla y cambiando /*DATOS*/ por el JSON."""

    PLANTILLA = RAIZ / "assets" / "plantilla-test.html"

    @staticmethod
    def a_mano(plantilla: str, datos: dict, **json_args) -> str:
        args = {"ensure_ascii": False, "indent": 1, **json_args}
        return plantilla.replace("/*DATOS*/", json.dumps(datos, **args).replace("<", "\\u003c"))

    def test_marcador_unico_y_plantilla_completa(self):
        plantilla = self.PLANTILLA.read_text(encoding="utf-8")
        self.assertEqual(plantilla.count("/*DATOS*/"), 1)
        self.assertEqual(generar_html.MARCADOR, "/*DATOS*/")
        self.assertIn('<script type="application/json" id="datos-test">/*DATOS*/</script>', plantilla)
        # No queda ningún otro hueco por rellenar: la paleta neutra ya va puesta y el título lo pone el JS.
        self.assertNotRegex(plantilla, r"/\*[A-Z_]+\*/(?<!/\*DATOS\*/)|<!--[A-Z_]+-->")
        claro, _ = generar_html.colores("neutra")
        for k, v in claro.items():
            self.assertIn(f"--{k}: {v};", plantilla)

    def test_insercion_a_mano_igual_que_el_script(self):
        plantilla = self.PLANTILLA.read_text(encoding="utf-8")
        for fuente in (EJEMPLO, MULTIPLE, HUECOS, CORTA, CORRECTO):
            with self.subTest(fuente.name), tempfile.TemporaryDirectory() as tmp:
                datos = leer(fuente)
                script = generar_html.generar(fuente, Path(tmp) / "t.html", "neutra").read_text(encoding="utf-8")
                self.assertEqual(self.a_mano(plantilla, datos), script)

    def test_otro_formato_de_json_da_los_mismos_datos(self):
        # Un agente puede escribir el JSON sin sangría: el HTML cambia solo en ese bloque y los datos son los mismos.
        plantilla = self.PLANTILLA.read_text(encoding="utf-8")
        datos = leer(EJEMPLO)
        datos["preguntas"][0]["explicacion"] = "Ojo con </script> aquí."
        compacto = self.a_mano(plantilla, datos, indent=None, separators=(",", ":"))
        self.assertEqual(datos_incrustados(compacto), datos)
        antes, despues = plantilla.split("/*DATOS*/")
        self.assertTrue(compacto.startswith(antes) and compacto.endswith(despues))
        self.assertNotIn("</script> aquí", compacto)

    def test_funciona_en_el_navegador(self):
        exigir(navegador(), "Chrome, Chromium o Edge (o la variable CHROME con su ruta)")
        datos = leer(HUECOS)
        with tempfile.TemporaryDirectory() as tmp:
            pagina = Path(tmp) / "a-mano.html"
            pagina.write_text(self.a_mano(self.PLANTILLA.read_text(encoding="utf-8"), datos), encoding="utf-8")
            with tempfile.TemporaryDirectory() as perfil:
                r = subprocess.run([navegador(), "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={perfil}",
                                    "--virtual-time-budget=3000", "--dump-dom", pagina.resolve().as_uri()],
                                   capture_output=True, timeout=120)
        dom = r.stdout.decode("utf-8", "replace")
        titulo = html.escape(datos["meta"]["titulo"], quote=False)
        self.assertIn(f"<title>{titulo}</title>", dom)
        self.assertIn(f'<h1 id="titulo">{titulo}</h1>', dom)
        self.assertIn("Pregunta 1 de 8", dom)
        self.assertRegex(dom, r'id="enunciado"[^>]*data-id="h0\d"')


class TestWordDelTest(unittest.TestCase):
    """El botón "Descargar test en Word" del HTML da el mismo test que exportar.py --formato docx."""

    @classmethod
    def setUpClass(cls):
        exigir(shutil.which("node"), "Node.js")
        if not importlib.util.find_spec("docx"):
            raise unittest.SkipTest("python-docx no instalado")

    @staticmethod
    def parrafos(ruta: Path) -> list[tuple[str, str]]:
        from docx import Document
        return [(p.style.name, p.text) for p in Document(str(ruta)).paragraphs if p.text.strip()]

    def test_word_del_boton_igual_que_exportar(self):
        for fuente in (EJEMPLO, MULTIPLE, HUECOS, CORTA, CORRECTO):
            with self.subTest(fuente.name), tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                pagina = generar_html.generar(fuente, tmp / "t.html", "ciencias")
                r = subprocess.run(["node", str(HARNESS.with_name("exportar_test_word.js")), str(pagina), str(tmp / "boton.docx")],
                                   check=True, capture_output=True, text=True, encoding="utf-8")
                self.assertRegex(r.stdout.strip(), r"^test-[a-z0-9-]+\.docx$")
                with zipfile.ZipFile(tmp / "boton.docx") as z:
                    self.assertIsNone(z.testzip())
                    documento = z.read("word/document.xml").decode("utf-8")
                exportar.exportar(fuente, "docx", tmp / "script.docx")
                boton, script = self.parrafos(tmp / "boton.docx"), self.parrafos(tmp / "script.docx")
                self.assertEqual([t for _, t in boton], [t for _, t in script])
                # Mismos títulos, y las soluciones empiezan en página nueva.
                self.assertEqual([t for s, t in boton if s == "Heading 1"], [leer(fuente)["meta"]["titulo"], "Soluciones"])
                self.assertEqual([t for s, t in boton if s == "Heading 1"], [t for s, t in script if s == "Heading 1"])
                self.assertLess(documento.index('<w:br w:type="page"/>'), documento.index(">Soluciones<"))
                n = len(leer(fuente)["preguntas"])
                soluciones = [t for _, t in boton][[t for _, t in boton].index("Soluciones") + 1:]
                self.assertEqual(len(soluciones), n)

    def test_boton_descarga_en_el_navegador(self):
        # Sin contestar nada: el botón genera el .docx (la descarga se intercepta; en headless se colgaría).
        exigir(navegador(), "Chrome, Chromium o Edge (o la variable CHROME con su ruta)")
        with tempfile.TemporaryDirectory() as tmp:
            pagina = generar_html.generar(CORTA, Path(tmp) / "t.html", "ciencias")
            texto = pagina.read_text(encoding="utf-8")
            cierre = texto.rfind("</body>")
            pagina.write_text(texto[:cierre] + """<script>
HTMLAnchorElement.prototype.click = function () {
  var a = this;
  a.ownerDocument.body.dataset.bajado = a.download;
  fetch(a.href).then(function (r) { return r.arrayBuffer(); }).then(function (b) { a.ownerDocument.body.dataset.bytes = b.byteLength; });
};
document.getElementById("btn-word-test").click();
</script>""" + texto[cierre:], encoding="utf-8")
            with tempfile.TemporaryDirectory() as perfil:
                r = subprocess.run([navegador(), "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={perfil}",
                                    "--virtual-time-budget=3000", "--dump-dom", pagina.resolve().as_uri()],
                                   capture_output=True, timeout=120)
        dom = r.stdout.decode("utf-8", "replace")
        self.assertIn('data-bajado="test-hemostasia-respuestas-cortas.docx"', dom)
        self.assertGreater(int(re.search(r'data-bytes="(\d+)"', dom).group(1)), 2000)
        self.assertIn("Descargado: test-hemostasia-respuestas-cortas.docx", dom)
        self.assertIn("Pregunta 1 de 6", dom)                       # el test sigue en la primera pregunta

    def test_boton_visible_desde_el_principio(self):
        plantilla = (RAIZ / "assets" / "plantilla-test.html").read_text(encoding="utf-8")
        cabecera = plantilla.split("<header>")[1].split("</header>")[0]
        self.assertIn('id="btn-word-test"', cabecera)              # en la cabecera, no en la pantalla final
        self.assertIn("Descargar test en Word", cabecera)
        self.assertNotRegex(cabecera, r'id="btn-word-test"[^>]*hidden')


class TestPaletasClaroYOscuro(unittest.TestCase):
    """Cada paleta por asignatura tiene modo oscuro, y las dos variantes pasan AA en todas las combinaciones de la plantilla."""

    def test_todas_las_paletas_pasan_aa(self):
        for nombre in generar_html.PALETAS:
            claro, oscuro = generar_html.colores(nombre)
            with self.subTest(nombre):
                self.assertEqual(generar_html.verificar_contraste(claro), [])
                self.assertEqual(generar_html.verificar_contraste(oscuro), [])
                self.assertNotEqual(claro["fondo"], oscuro["fondo"])

    def test_html_con_modo_oscuro(self):
        with tempfile.TemporaryDirectory() as tmp:
            texto = generar_html.generar(EJEMPLO, Path(tmp) / "t.html", "historia").read_text(encoding="utf-8")
        self.assertNotIn("/*PALETA_OSCURA*/", texto)
        oscuro = re.search(r"@media \(prefers-color-scheme: dark\) \{\s*:root \{(.*?)\}", texto, re.S).group(1)
        _, esperado = generar_html.colores("historia")
        for k, v in esperado.items():
            self.assertIn(f"--{k}: {v};", oscuro)
        self.assertIn("prefers-reduced-motion", texto)

    def test_contraste_conocido(self):
        self.assertAlmostEqual(generar_html.contraste("#000000", "#ffffff"), 21.0, places=2)
        self.assertEqual(generar_html.mezcla("#000000", "#ffffff", 0.5), "#808080")


if __name__ == "__main__":
    unittest.main()
