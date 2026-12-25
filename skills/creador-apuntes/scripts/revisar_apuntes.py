#!/usr/bin/env python3
"""Revisa unos apuntes HTML antes de entregarlos.

Uso:
    python revisar_apuntes.py apuntes-<tema>.html [--examenes]

--examenes: el usuario ha aportado exámenes anteriores o ha dicho cómo son. Sin
esa opción no puede haber caja «Qué pide el examen» ni frecuencias («cae en 3 de 4»).

Comprueba:
  - procedencia: cada caja Ejemplo, cada hoja de solución y cada ejercicio de
    «Practica tú» (enunciado y solución) lleva su etiqueta, y «Solución oficial»
    dice de dónde sale;
  - «Practica tú»: existe, con 2-4 ejercicios por sección, la solución plegada y
    section.soluciones al final para el papel y el Word;
  - tablas bien/mal: columnas Regla | Bien | Mal y ninguna celda vacía;
  - diagramas: JSON correcto, pie, versión en texto que nombra todos los nodos y
    motor incrustado.
Código 0 si todo está bien, 1 si hay algo que corregir. Solo librería estándar.
"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VACIOS = {"br", "hr", "img", "meta", "link", "input", "col", "wbr", "source", "area", "base"}
PROCEDENCIAS = {
    "oficial": r"^Solución oficial · \S",
    "material": r"^Del material",
    "propuesta": r"^Propuesta \(no está en el material\)",
    "anadido": r"^Ejemplo añadido",
}
TIPOS_DIAGRAMA = {"componentes", "despliegue", "clases", "er", "flujo"}


class Nodo:
    def __init__(self, tag: str, attrs: dict, padre: "Nodo | None"):
        self.tag, self.attrs, self.padre, self.hijos = tag, attrs, padre, []

    @property
    def clases(self) -> set[str]:
        return set((self.attrs.get("class") or "").split())

    def texto(self) -> str:
        return re.sub(r"\s+", " ", "".join(h if isinstance(h, str) else h.texto() for h in self.hijos)).strip()

    def todos(self, tag: str = "", clase: str = "") -> list["Nodo"]:
        salida = []
        for h in self.hijos:
            if isinstance(h, Nodo):
                if (not tag or h.tag == tag) and (not clase or clase in h.clases):
                    salida.append(h)
                salida += h.todos(tag, clase)
        return salida

    def dentro_de(self, otro: "Nodo") -> bool:
        n = self.padre
        while n is not None and n is not otro:
            n = n.padre
        return n is otro


class _Arbol(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = self.actual = Nodo("#raiz", {}, None)

    def handle_starttag(self, tag, attrs):
        nodo = Nodo(tag, {k: v or "" for k, v in attrs}, self.actual)
        self.actual.hijos.append(nodo)
        if tag not in VACIOS:
            self.actual = nodo

    def handle_endtag(self, tag):
        n = self.actual
        while n is not self.raiz and n.tag != tag:
            n = n.padre
        if n is not self.raiz:
            self.actual = n.padre

    def handle_data(self, data):
        if self.actual.tag not in ("style", "script"):
            self.actual.hijos.append(data)


def leer(html: str) -> Nodo:
    arbol = _Arbol()
    arbol.feed(html)
    arbol.close()
    return arbol.raiz


def _procedencia(marcas: list[Nodo], que: str) -> list[str]:
    if not marcas:
        return [f"{que}: falta la etiqueta de procedencia"]
    fallos = []
    for m in marcas:
        tipo = next((t for t in PROCEDENCIAS if t in m.clases), None)
        if tipo is None:
            fallos.append(f"{que}: procedencia sin tipo ({', '.join(PROCEDENCIAS)})")
        elif not re.search(PROCEDENCIAS[tipo], m.texto()):
            fallos.append(f"{que}: «{m.texto()}» no es el texto de la etiqueta «{tipo}»"
                          + (" (falta decir de qué examen o de quién)" if tipo == "oficial" else ""))
    return fallos


def _diagrama(fig: Nodo) -> list[str]:
    pie = " ".join(n.texto() for n in fig.todos("figcaption"))
    que = f"diagrama «{pie[:40]}»"
    fallos = [] if pie else ["diagrama sin figcaption"]
    if fig.attrs.get("data-tipo") not in TIPOS_DIAGRAMA:
        fallos.append(f"{que}: data-tipo tiene que ser {', '.join(sorted(TIPOS_DIAGRAMA))}")
    en_texto = [n for n in fig.todos("details", "en-texto") if n.todos("li") or n.todos("td")]
    if not en_texto:
        fallos.append(f"{que}: falta la versión en texto (details.en-texto con una lista o una tabla)")
    try:
        datos = json.loads(fig.attrs.get("data-diagrama", ""))
        nodos = datos["nodos"]
        ids = [n["id"] for n in nodos]
        casillas = [(n["col"], n["fila"]) for n in nodos]
        textos = [n["texto"] for n in nodos]
        extremos = [x for e in datos.get("enlaces", []) for x in (e["de"], e["a"])]
        extremos += [x for g in datos.get("grupos", []) for x in g["nodos"]]
    except (ValueError, KeyError, TypeError) as e:
        return [*fallos, f"{que}: data-diagrama no es válido ({type(e).__name__}: {e})"]
    if len(set(ids)) < len(ids):
        fallos.append(f"{que}: hay ids de nodo repetidos")
    if len(set(casillas)) < len(casillas):
        fallos.append(f"{que}: dos nodos en la misma casilla (col, fila)")
    fallos += [f"{que}: el nodo «{x}» no existe" for x in sorted(set(extremos) - set(ids))]
    alternativa = " ".join(n.texto() for n in en_texto).lower()
    if en_texto:
        fallos += [f"{que}: la versión en texto no nombra «{t}»" for t in textos
                   if re.sub(r"\s+", " ", t).lower() not in alternativa]
    return fallos


def revisar(html: str, examenes: bool = False) -> list[str]:
    raiz = leer(html)
    fallos: list[str] = []

    # Procedencia
    for i, caja in enumerate((c for c in raiz.todos(clase="caja") if "ejemplo" in c.clases), 1):
        fallos += _procedencia(caja.todos(clase="procedencia"), f"caja Ejemplo {i}")
    for i, hoja in enumerate(raiz.todos(clase="hoja"), 1):
        fallos += _procedencia(hoja.todos(clase="procedencia"), f"solución en hoja {i}")
    for d in raiz.todos("details"):
        if "en-texto" not in d.clases and "reto" not in d.padre.clases:
            fallos += _procedencia(d.todos(clase="procedencia"), f"solución plegada «{d.texto()[:30]}»")

    # Practica tú
    practicas = raiz.todos(clase="practica")
    if not practicas:
        fallos.append("falta la sección «Practica tú» (section.practica)")
    for seccion in practicas:
        retos = seccion.todos(clase="reto")
        if not 2 <= len(retos) <= 4:
            fallos.append(f"«Practica tú» tiene {len(retos)} ejercicios (tienen que ser de 2 a 4)")
        for reto in retos:
            titulo = " ".join(h.texto() for h in reto.todos("h3"))
            que = f"ejercicio «{titulo}»"
            if not titulo:
                fallos.append("un ejercicio de «Practica tú» no tiene título (h3)")
            solucion = next((h for h in reto.hijos if isinstance(h, Nodo) and h.tag == "details"), None)
            if solucion is None:
                fallos.append(f"{que}: falta la solución plegada (<details>)")
                continue
            if "open" in solucion.attrs:
                fallos.append(f"{que}: la solución tiene que estar cerrada")
            marcas = reto.todos(clase="procedencia")
            fallos += _procedencia([m for m in marcas if not m.dentro_de(solucion)], f"{que}, enunciado")
            fallos += _procedencia([m for m in marcas if m.dentro_de(solucion)], f"{que}, solución")
    if practicas and len(raiz.todos("section", "soluciones")) != 1:
        fallos.append("falta <section class=\"soluciones\"><h2>Soluciones</h2></section> al final (papel y Word)")

    # Qué pide el examen
    cajas = [c for c in raiz.todos(clase="caja") if "examen" in c.clases]
    if len(cajas) > 1:
        fallos.append("solo puede haber una caja «Qué pide el examen»")
    if not examenes:
        if cajas:
            fallos.append("hay caja «Qué pide el examen», pero el usuario no ha aportado exámenes: quitarla")
        for e in raiz.todos(clase="etiqueta-ej"):
            if re.search(r"\bcae en \d|\bcae \d", e.texto(), re.I):
                fallos.append(f"frecuencia sin exámenes que la respalden: «{e.texto()}»")

    # Bien / mal
    for tabla in raiz.todos("table", "bien-mal"):
        cabeceras = [th.texto() for tr in tabla.todos("thead") for th in tr.todos("th")]
        if cabeceras != ["Regla", "Bien", "Mal"]:
            fallos.append(f"tabla bien/mal con columnas {cabeceras}: tienen que ser Regla | Bien | Mal")
        if any(not celda.texto() for celda in tabla.todos("td")):
            fallos.append("tabla bien/mal con celdas vacías")

    # Diagramas
    diagramas = raiz.todos("figure", "diagrama")
    for fig in diagramas:
        fallos += _diagrama(fig)
    if diagramas and '<script id="diagramas">' not in html:
        fallos.append("hay diagramas sin motor: python scripts/insertar_diagramas.py")
    return fallos


def main(argv: list[str]) -> int:
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    rutas = [a for a in argv[1:] if not a.startswith("--")]
    if len(rutas) != 1 or set(argv[1:]) - {rutas[0], "--examenes"}:
        print("Uso: python revisar_apuntes.py apuntes.html [--examenes]", file=sys.stderr)
        return 2
    ruta = Path(rutas[0])
    if not ruta.is_file():
        print(f"No existe el archivo: {ruta}", file=sys.stderr)
        return 2
    fallos = revisar(ruta.read_text(encoding="utf-8"), "--examenes" in argv)
    for x in fallos:
        print(f"- {x}")
    print(f"{ruta.name}: {len(fallos)} cosas que corregir" if fallos else f"{ruta.name}: OK")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
