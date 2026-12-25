"""Tests del diseño de las plantillas: contraste de las paletas, CSS sin duplicar y ejemplos al día.

El contraste se calcula sobre el CSS real de la plantilla: se resuelven sus var() y color-mix()
con cada paleta de references/paletas.md, en modo claro y en modo oscuro.

    python -m unittest discover -s skills/creador-apuntes/tests -v
"""
from __future__ import annotations

import re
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


def css_de(ruta: Path) -> str:
    bloques = re.findall(r"<style>(.*?)</style>", ruta.read_text(encoding="utf-8"), re.S)
    assert len(bloques) == 1, f"{ruta.name}: tiene que haber un único <style>"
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


if __name__ == "__main__":
    unittest.main()
