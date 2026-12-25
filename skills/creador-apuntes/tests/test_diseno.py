"""Tests del diseño de las plantillas: contraste de las paletas, CSS sin duplicar y ejemplos al día.

El contraste se calcula sobre el CSS real de la plantilla: se resuelven sus var() y color-mix()
con cada paleta de references/paletas.md, en modo claro y en modo oscuro.

Incluye los otros HTML con el mismo diseño: el informe de corrector-trabajos, el resumen de
tutor-explicativo y la cabecera del test de creador-tests. Cada skill lleva su copia del CSS para funcionar sola; aquí se comprueba que lo
compartido sigue siendo idéntico.

    python -m unittest discover -s skills/creador-apuntes/tests -v
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "assets" / "plantilla-base.html"
PROBLEMAS = RAIZ / "assets" / "plantilla-problemas.html"
EJEMPLOS = {"apuntes-hemostasia": BASE, "apuntes-transicion": BASE, "apuntes-cinematica": PROBLEMAS,
            "apuntes-biblioteca": BASE}
COLORES = ("fondo", "texto", "def", "ejemplo", "ojo", "clave")
TIPOS = ("def", "ejemplo", "ojo", "clave")


CORRECTOR = RAIZ.parent / "corrector-trabajos"
TUTOR = RAIZ.parent / "tutor-explicativo"
TESTS = RAIZ.parent / "creador-tests"


def _script(ruta: Path):
    spec = importlib.util.spec_from_file_location(ruta.stem, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ruta.stem] = mod
    spec.loader.exec_module(mod)
    return mod


informe = _script(CORRECTOR / "scripts" / "informe_html.py")
progreso = _script(TUTOR / "scripts" / "progreso.py")
generar_test = _script(TESTS / "scripts" / "generar_html.py")


def _json(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


def informe_de(nombre: str = "informe-bradford", paleta: str = "ciencias") -> str:
    return informe.generar(_json(CORRECTOR / "examples" / f"correccion-{nombre}.json"), paleta)


def resumen_del_tutor() -> str:
    """Un mapa con los cuatro estados y malentendidos de los dos tipos."""
    p = progreso.crear("Cinética", ["A", "B=A", "C=B", "D=C"], fecha="2026-12-01")
    progreso.cambiar_estado(p, "A", "comprobado")
    progreso.cambiar_estado(p, "B", "falla", motivo="no ve por qué se aplana")
    progreso.cambiar_estado(p, "C", "explicado")
    progreso.anadir_malentendido(p, "B", "cree que sube siempre")
    progreso.anadir_malentendido(p, "A", "confundía A con B", resuelto=True)
    return progreso.generar_html(p)


def css_de(fuente: Path | str) -> str:
    """CSS de un archivo o de un HTML ya generado."""
    html, nombre = (fuente.read_text(encoding="utf-8"), fuente.name) if isinstance(fuente, Path) else (fuente, "HTML")
    bloques = re.findall(r"<style>(.*?)</style>", html, re.S)
    assert len(bloques) == 1, f"{nombre}: tiene que haber un único <style>"
    return re.sub(r"/\*.*?\*/", "", bloques[0], flags=re.S)


def reglas(css: str, contexto: str = "") -> list[tuple[str, str, str]]:
    """(contexto @media, selector, declaraciones) de cada regla."""
    salida, i = [], 0
    while (abre := css.find("{", i)) >= 0:
        cabecera, nivel, j = " ".join(css[i:abre].split()), 1, abre + 1
        while nivel:
            nivel += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        cuerpo = css[abre + 1:j - 1]
        if cabecera.startswith("@media"):
            salida += reglas(cuerpo, cabecera)
        else:
            salida.append((contexto, cabecera, " ".join(cuerpo.split())))
        i = j
    return salida


def variables(css: str, oscuro: bool = False) -> dict[str, str]:
    v: dict[str, str] = {}
    for contexto, selector, cuerpo in reglas(css):
        if selector == ":root" and (not contexto or (oscuro and "dark" in contexto)):
            v.update((n, x.strip()) for n, x in re.findall(r"--([\w-]+):\s*([^;]+);", cuerpo))
    return v


def _partes(texto: str) -> list[str]:
    partes, nivel, actual = [], 0, ""
    for c in texto:
        nivel += (c == "(") - (c == ")")
        if c == "," and not nivel:
            partes.append(actual.strip())
            actual = ""
        else:
            actual += c
    return [*partes, actual.strip()]


def color(expr: str, v: dict[str, str]) -> tuple[float, ...]:
    """Resuelve un color con #hex, var() y color-mix(in srgb, …)."""
    while "var(" in expr:
        expr = re.sub(r"var\(--([\w-]+)\)", lambda m: v[m.group(1)], expr)
    expr = expr.strip()
    if expr.startswith("#"):
        h = expr[1:] if len(expr) == 7 else "".join(c * 2 for c in expr[1:])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    espacio, a, b = _partes(re.fullmatch(r"color-mix\((.*)\)", expr, re.S).group(1))
    assert espacio == "in srgb", espacio
    a, pct = re.fullmatch(r"(.*\S)\s+([\d.]+)%", a, re.S).groups()
    f = float(pct) / 100
    return tuple(x * f + y * (1 - f) for x, y in zip(color(a, v), color(b, v)))


def contraste(a: tuple, b: tuple) -> float:
    def lum(rgb):
        r, g, z = (c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * z
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def paletas() -> dict[str, dict[str, str]]:
    texto = (RAIZ / "references" / "paletas.md").read_text(encoding="utf-8")
    filas = re.findall(r"^\| \*\*(.+?)\*\*.*?\|((?: `#\w{6}` \|){6})", texto, re.M)
    return {n: dict(zip(COLORES, re.findall(r"#\w{6}", c))) for n, c in filas}


def mezcla(c: str, pct: str, fondo: str = "var(--papel)") -> str:
    return f"color-mix(in srgb, {c} {pct}, {fondo})"


def combinaciones() -> list[tuple[str, str, float]]:
    """(texto, fondo, mínimo) que usan las plantillas."""
    tintes = [mezcla(f"var(--c-{t})", "var(--tinte)") for t in TIPOS]
    fondos = ["var(--papel)", "var(--pagina)", *tintes]
    pares = [("var(--tinta)", f, 7) for f in fondos] + [("var(--suave)", f, 4.5) for f in fondos]
    pares += [("var(--c-def)", f, 4.5) for f in fondos]  # enlaces, también dentro de las cajas
    pares += [("var(--c-def)", mezcla("var(--c-def)", p), 4.5) for p in ("8%", "13%")]
    for t in TIPOS:
        c = f"var(--c-{t})"
        pares += [("var(--sobre)", c, 4.5), (c, "var(--papel)", 4.5),
                  (mezcla(c, "50%", "#fff"), mezcla("var(--sobre-banda)", "13%", "var(--banda)"), 3)]
    pares += [("var(--sobre-banda)", "var(--banda)", 7),
              ("var(--sobre-banda)", mezcla("var(--sobre-banda)", "14%", "var(--banda)"), 4.5),
              (mezcla("var(--sobre-banda)", "82%", "var(--banda)"), "var(--banda)", 4.5)]
    return pares


class TestContraste(unittest.TestCase):
    def test_todas_las_paletas_en_claro_y_oscuro(self):
        self.assertEqual(len(paletas()), 9)
        for nombre, paleta in paletas().items():
            for oscuro in (False, True):
                v = {**variables(css_de(PROBLEMAS), oscuro), **paleta}
                for texto, fondo, minimo in combinaciones():
                    with self.subTest(paleta=nombre, oscuro=oscuro, texto=texto, fondo=fondo):
                        self.assertGreaterEqual(round(contraste(color(texto, v), color(fondo, v)), 2), minimo)


class TestCss(unittest.TestCase):
    def test_un_solo_bloque_sin_reglas_repetidas(self):
        for ruta in (BASE, PROBLEMAS):
            with self.subTest(ruta.name):
                repetidas = [k for k, n in Counter((c, s) for c, s, _ in reglas(css_de(ruta))).items() if n > 1]
                # En impresión, una regla fija el aspecto y otra los saltos de página.
                self.assertEqual([r for r in repetidas if r[0] != "@media print"], [])

    def test_lo_comun_es_identico_en_las_dos_plantillas(self):
        base, problemas = (set(reglas(css_de(r).replace("--ancho: 52rem", "--ancho: 48rem"))) for r in (BASE, PROBLEMAS))
        self.assertEqual(base - problemas, set())

    def test_ejemplos_con_el_css_de_su_plantilla(self):
        for nombre, plantilla in EJEMPLOS.items():
            with self.subTest(nombre):
                sin_paleta = [re.sub(rf"--({'|'.join(COLORES)}|fuente):[^;]+;", "", css_de(r))
                              for r in (plantilla, RAIZ / "examples" / f"{nombre}.html")]
                self.assertEqual(sin_paleta[0], sin_paleta[1])

    def test_requisitos_del_diseno(self):
        for ruta in (BASE, PROBLEMAS):
            with self.subTest(ruta.name):
                css = css_de(ruta)
                self.assertNotRegex(css, r"@import|@font-face|url\(")
                self.assertIn("html, body { overflow-x: clip; }", css)
                self.assertIn("scrollbar-width: none", css)
                self.assertIn("details::details-content", css)
                self.assertIn(":focus-visible", css)
                self.assertIn("prefers-color-scheme: dark", css)


def por_selector(css: str) -> dict[tuple[str, str], dict[str, str]]:
    """Declaraciones de cada selector suelto: «a, b { x }» cuenta para a y para b."""
    salida: dict[tuple[str, str], dict[str, str]] = {}
    for contexto, selectores, cuerpo in reglas(css):
        declaraciones = {k.strip(): v.strip() for k, v in (d.split(":", 1) for d in cuerpo.split(";") if ":" in d)}
        for selector in _partes(selectores):
            salida.setdefault((contexto, selector), {}).update(declaraciones)
    return salida


class TestDisenoComun(unittest.TestCase):
    """El informe del corrector y el resumen del tutor, con el diseño de tarjetas de los apuntes."""

    @classmethod
    def setUpClass(cls):
        cls.html = {"corrector": informe_de(), "tutor": resumen_del_tutor()}

    def test_un_solo_bloque_sin_reglas_repetidas(self):
        for nombre, html in self.html.items():
            with self.subTest(nombre):
                repetidas = [k for k, n in Counter((c, s) for c, s, _ in reglas(css_de(html))).items() if n > 1]
                self.assertEqual([r for r in repetidas if r[0] != "@media print"], [])
                self.assertNotIn("/*PALETA*/", html)

    def test_lo_compartido_es_identico_al_de_los_apuntes(self):
        base = por_selector(css_de(PROBLEMAS))
        # Al imprimir, las tablas largas del informe se cortan entre filas y caben en el A4, y los menores plegados pierden el marco.
        distintas = {("@media print", s) for s in ("table", "summary", "details", ".scroll")}
        propias = {f"--{c}" for c in (*COLORES, "fuente", "ancho")}
        for nombre, html in self.html.items():
            suyas = por_selector(css_de(html))
            comunes = base.keys() & suyas.keys()
            self.assertGreater(len(comunes), 30)
            for clave in sorted(comunes - distintas):
                with self.subTest(nombre, regla=clave):
                    a, b = ({k: v for k, v in x[clave].items() if k not in propias} for x in (base, suyas))
                    self.assertEqual(b, a)

    def test_paletas_del_corrector_iguales_que_las_de_los_apuntes(self):
        self.assertEqual(len(informe.PALETAS), 9)
        self.assertEqual({p[:6] for p in informe.PALETAS.values()}, {tuple(p[c] for c in COLORES) for p in paletas().values()})

    def test_contraste_en_claro_y_oscuro(self):
        casos = {f"corrector {p}": css_de(informe_de(paleta=p)) for p in informe.PALETAS}
        casos["tutor"] = css_de(self.html["tutor"])
        for nombre, css in casos.items():
            for oscuro in (False, True):
                v = variables(css, oscuro)
                pares = combinaciones()
                # Tarjeta «Sin ver»: gris sobre su propio tinte, y el icono encima del gris
                pares += [("var(--suave)", mezcla("var(--suave)", "var(--tinte)"), 4.5), ("var(--sobre)", "var(--suave)", 4.5)]
                # Texto de cada estado o gravedad sobre su tarjeta; iconos y «Coincide / No coincide» sobre la tabla
                pares += [(f"var(--c-{t})", mezcla(f"var(--c-{t})", "var(--tinte)"), 4.5) for t in TIPOS]
                for texto, fondo, minimo in pares:
                    with self.subTest(nombre, oscuro=oscuro, texto=texto, fondo=fondo):
                        self.assertGreaterEqual(round(contraste(color(texto, v), color(fondo, v)), 2), minimo)

    def test_requisitos_del_diseno(self):
        for nombre, html in self.html.items():
            with self.subTest(nombre):
                css = css_de(html)
                self.assertNotRegex(html, r"@import|@font-face|url\(|https?://|<link|<script src")
                for fragmento in (":focus-visible", "@media screen and (prefers-color-scheme: dark)", "@media print",
                                  "prefers-reduced-motion", "html, body { overflow-x: clip; }"):
                    self.assertIn(fragmento, css)
                self.assertRegex(html, r"<main>\s*<header>")
                # Cada píldora del índice lleva a un <h2> que existe, y no falta ninguno
                nav = re.search(r'<nav class="tipos".*?</nav>', html, re.S).group(0)
                self.assertEqual(re.findall(r'href="#([\w-]+)"', nav), re.findall(r'<h2 id="([\w-]+)"', html))

    def test_cajas_con_etiqueta_de_texto(self):
        for nombre, html in self.html.items():
            for clase, contenido in re.findall(r'<(?:div|li|article) class="caja ([\w-]+)"[^>]*>(.*?)</(?:div|li|article)>', html, re.S):
                if clase == "fuerte":  # lista bajo su propio título, «Puntos fuertes»
                    continue
                with self.subTest(nombre, clase=clase):
                    self.assertRegex(contenido, r'class="(etiqueta|estado)">[^<]+<')

    def test_corrector(self):
        html = self.html["corrector"]
        self.assertRegex(html, r'(?s)<header>.*<h1>Práctica 3.*Informe de laboratorio.*class="nota"><strong>6,7</strong>.*</header>')
        self.assertEqual(html.count('class="caja prioridad"'), 3)
        orden = [html.index(x) for x in ('class="caja prioridad"', 'id="criterios"', 'data-g="critico">\n<h3>', 'data-g="importante">\n<h3>',
                                         '<details class="grupo" data-g="menor">')]
        self.assertEqual(orden, sorted(orden))
        menores = re.search(r'<details class="grupo".*?</details>', html, re.S).group(0)
        self.assertEqual(menores.count('class="caja menor"'), html.count('class="caja menor"'))
        self.assertNotIn("<details open", html)
        for celda in re.findall(r"<td\b[^>]*>", html):
            self.assertRegex(celda, r'data-l="[^"]+"')
        impresion = css_de(html).split("@media print")[1]
        self.assertIn("details::details-content", impresion)
        self.assertIn(".grupo[hidden] { display: block; }", impresion)  # aunque haya un filtro puesto

    def test_corrector_en_ingles_y_con_version_anterior(self):
        corr = _json(CORRECTOR / "examples" / "correccion-informe-bradford.json")
        corr["meta"]["idioma"] = "en"
        corr["version_anterior"] = {"arreglados": [{"id": "k02", "texto": "x"}], "siguen": [], "nuevos": []}
        html = informe.generar(corr)
        for fragmento in ('<html lang="en">', "<h3>Critical (3)</h3>", "<h3>Minor (1)</h3>", '<h2 id="version">', "Grade by criterion"):
            self.assertIn(fragmento, html)

    def test_tutor(self):
        html = self.html["tutor"]
        for estado, icono, texto in (("comprobado", "✓", "Dominado"), ("falla", "✗", "Falla"), ("no_visto", "○", "Sin ver"),
                                     ("explicado", "?", "Explicado, sin comprobar")):
            tarjeta = re.search(rf'<li class="caja {estado}">.*?</li>', html, re.S).group(0)
            self.assertIn(f'aria-hidden="true">{icono}</span>', tarjeta)
            self.assertIn(f'<span class="estado">{texto}</span>', tarjeta)
        self.assertRegex(html, r"(?s)<header>.*Cinética.*2026-12-01.*</header>")
        for clase in ("repasar", "proxima", "resuelto", "sin-resolver"):
            self.assertIn(f'<div class="caja {clase}">', html)

    def test_ejemplos_al_dia(self):
        for nombre, paleta in (("informe-bradford", "ciencias"), ("memoria-reservas", "matematicas")):
            with self.subTest(nombre):
                self.assertEqual((CORRECTOR / "examples" / f"correccion-{nombre}.html").read_text(encoding="utf-8"),
                                 informe_de(nombre, paleta))


class TestPildoraActiva(unittest.TestCase):
    """La sección actual del índice se lee en todas las plantillas que lo llevan, con cada paleta y en los dos modos."""

    @classmethod
    def setUpClass(cls):
        cls.css = {"base": css_de(BASE), "problemas": css_de(PROBLEMAS),
                   "corrector": css_de(informe_de()), "tutor": css_de(resumen_del_tutor())}

    def test_contraste(self):
        # Los colores se leen de las propias reglas: si alguien los cambia, se comprueba lo que haya.
        for nombre, css in self.css.items():
            enlaces = {s: d for (contexto, s), d in por_selector(css).items() if not contexto and re.match(r"nav\.\w+ a\b", s)}
            navs = {s.split()[0] for s in enlaces}
            self.assertIn("nav.tipos", navs)
            for nav in navs:
                normal, encima, activa = (enlaces[f"{nav} a{estado}"] for estado in ("", ":hover", ":target-current"))
                foco = enlaces[f"{nav} a:target-current:focus-visible"]
                pares = [(activa["color"], activa["background"], 4.5), (normal["color"], "var(--banda)", 4.5),
                         (normal["color"], encima["background"], 4.5), (foco["outline-color"], activa["background"], 3)]
                for paleta, colores in paletas().items():
                    for oscuro in (False, True):
                        v = {**variables(css, oscuro), **colores}
                        for texto, fondo, minimo in pares:
                            with self.subTest(nombre, nav=nav, paleta=paleta, oscuro=oscuro, texto=texto, fondo=fondo):
                                self.assertGreaterEqual(round(contraste(color(texto, v), color(fondo, v)), 2), minimo)

    def test_texto_y_fondo_cambian_a_la_vez(self):
        # Con el fondo en transición, el texto oscuro queda unos instantes sobre la banda oscura.
        for nombre, css in self.css.items():
            with self.subTest(nombre):
                enlaces = [(s, d) for (contexto, s), d in por_selector(css).items() if not contexto and re.match(r"nav\.\w+ a\b", s)]
                self.assertEqual([s for s, d in enlaces if any(p.startswith(("transition", "animation")) for p in d)], [])
                # Misma especificidad: la activa va después de :hover para ganarle con el ratón encima.
                orden = [s for s, _ in enlaces]
                self.assertLess(orden.index("nav.tipos a:hover"), orden.index("nav.tipos a:target-current"))


class TestCabeceraDelTest(unittest.TestCase):
    """El test lleva la cabecera en banda de los demás HTML; su CSS es propio, pero la banda es la misma."""

    PLANTILLA = TESTS / "assets" / "plantilla-test.html"

    def test_misma_banda(self):
        suyas, base = por_selector(css_de(self.PLANTILLA)), por_selector(css_de(BASE))
        self.assertEqual(suyas["", ".banda"], base["", "main > header"])
        # El cuerpo del test va con la fuente de interfaz: aquí el título y los datos piden la de la paleta.
        fuente = {"font-family": "var(--fuente)"}
        self.assertEqual(suyas["", ".subtitulo"], {**base["", ".subtitulo"], **base["", "header .subtitulo"], **fuente})
        self.assertEqual(suyas["", "h1"], {**base["", "h1"], **fuente})

    def test_mismo_color_con_cada_paleta(self):
        base = variables(css_de(BASE))
        for clave, paleta in generar_test.PALETAS.items():
            esperado = color("var(--banda)", {**base, **dict(zip(COLORES, paleta))})
            for modo in generar_test.colores(clave):
                with self.subTest(clave):
                    for a, b in zip(color(modo["banda"], {}), esperado):
                        self.assertAlmostEqual(a, b, delta=1)

    def test_datos_en_la_banda_y_controles_debajo(self):
        html = self.PLANTILLA.read_text(encoding="utf-8")
        banda = re.search(r'<header>\s*<div class="banda">(.*?)</div>', html, re.S).group(1)
        self.assertEqual(re.findall(r'id="([\w-]+)"', banda), ["titulo", "subtitulo"])
        orden = [html.index(f'id="{i}"') for i in ("subtitulo", "btn-word-test", "progreso", "enunciado")]
        self.assertEqual(orden, sorted(orden))


if __name__ == "__main__":
    unittest.main()
