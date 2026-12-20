#!/usr/bin/env python3
"""Escribe data-l en cada <td> de las tablas de unos apuntes HTML.

Uso:
    python etiquetar_tablas.py apuntes-<tema>.html [más.html ...]

data-l es el texto de la cabecera de la columna de esa celda (la primera fila
del <thead>, o la primera fila de la tabla si no hay <thead>). Con él, el CSS
de las plantillas convierte cada fila en una tarjeta en pantallas estrechas sin
JS en tiempo de ejecución. Las celdas que ya tienen data-l no se tocan, y el
resto del HTML queda byte a byte igual. Solo librería estándar.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

TABLA = re.compile(r"<table\b.*?</table>", re.S | re.I)
FILA = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S | re.I)
CELDA = re.compile(r"<(td|th)\b([^>]*)>(.*?)</\1>", re.S | re.I)


def _texto(fragmento: str) -> str:
    sin_etiquetas = re.sub(r"<[^>]+>", "", fragmento)
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).strip()


def _span(attrs: str) -> int:
    m = re.search(r'colspan\s*=\s*"?(\d+)', attrs)
    return int(m.group(1)) if m else 1


def _cabeceras(tabla: str) -> list[str]:
    thead = re.search(r"<thead\b.*?</thead>", tabla, re.S | re.I)
    fila = FILA.search(thead.group(0) if thead else tabla)
    if not fila:
        return []
    cabeceras: list[str] = []
    for _, attrs, contenido in CELDA.findall(fila.group(1)):
        cabeceras += [_texto(contenido)] * _span(attrs)
    return cabeceras


def etiquetar_tabla(tabla: str) -> str:
    cabeceras = _cabeceras(tabla)
    if not cabeceras:
        return tabla
    thead = re.search(r"<thead\b.*?</thead>", tabla, re.S | re.I)
    inicio_cuerpo = thead.end() if thead else (FILA.search(tabla).end())

    def fila(m: re.Match) -> str:
        col = 0
        trozos, ultimo = [], 0
        interior_ini = m.start(1)
        for c in CELDA.finditer(m.group(1)):
            etiqueta, attrs = c.group(1).lower(), c.group(2)
            if etiqueta == "td" and "data-l" not in attrs and col < len(cabeceras):
                pos = interior_ini + c.start() + 3 - m.start()  # justo después de "<td"
                trozos.append(m.group(0)[ultimo:pos])
                trozos.append(f' data-l="{html.escape(cabeceras[col], quote=True)}"')
                ultimo = pos
            col += _span(attrs)
        trozos.append(m.group(0)[ultimo:])
        return "".join(trozos)

    return tabla[:inicio_cuerpo] + FILA.sub(fila, tabla[inicio_cuerpo:])


def etiquetar(texto: str) -> str:
    return TABLA.sub(lambda m: etiquetar_tabla(m.group(0)), texto)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Uso: python etiquetar_tablas.py apuntes.html [más.html ...]", file=sys.stderr)
        return 2
    for nombre in argv[1:]:
        ruta = Path(nombre)
        if not ruta.is_file():
            print(f"No existe el archivo: {ruta}", file=sys.stderr)
            return 2
        texto = ruta.read_text(encoding="utf-8")
        nuevo = etiquetar(texto)
        ruta.write_text(nuevo, encoding="utf-8", newline="")
        print(f"{ruta}: {nuevo.count('data-l=') - texto.count('data-l=')} celdas etiquetadas")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
