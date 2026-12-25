#!/usr/bin/env python3
"""Incrusta assets/diagramas.js en unos apuntes HTML que tengan diagramas técnicos.

Uso:
    python insertar_diagramas.py apuntes-<tema>.html [más.html ...]

El motor va dentro del HTML, así que el archivo sigue siendo autocontenido. Si
ya estaba incrustado, se actualiza; si el HTML no tiene ningún
<figure class="diagrama">, se quita. Solo librería estándar.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MOTOR = Path(__file__).resolve().parents[1] / "assets" / "diagramas.js"
BLOQUE = re.compile(r'<script id="diagramas">.*?</script>\n?', re.S)


def insertar(html: str, js: str) -> str:
    html = BLOQUE.sub("", html)
    if not re.search(r'<figure class="diagrama"', re.sub(r"<!--.*?-->", "", html, flags=re.S)):
        return html
    corte = html.rfind("</body>")
    if corte < 0:
        corte = len(html)
    return f'{html[:corte]}<script id="diagramas">\n{js.strip()}\n</script>\n{html[corte:]}'


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Uso: python insertar_diagramas.py apuntes.html [más.html ...]", file=sys.stderr)
        return 2
    js = MOTOR.read_text(encoding="utf-8")
    for nombre in argv[1:]:
        ruta = Path(nombre)
        if not ruta.is_file():
            print(f"No existe el archivo: {ruta}", file=sys.stderr)
            return 2
        nuevo = insertar(ruta.read_text(encoding="utf-8"), js)
        ruta.write_text(nuevo, encoding="utf-8", newline="")
        print(f"{ruta}: {'motor de diagramas incrustado' if BLOQUE.search(nuevo) else 'sin diagramas'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
