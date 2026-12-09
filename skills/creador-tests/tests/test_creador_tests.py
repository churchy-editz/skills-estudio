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
