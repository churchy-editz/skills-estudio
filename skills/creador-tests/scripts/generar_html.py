#!/usr/bin/env python3
"""Genera el test interactivo (HTML autocontenido) a partir del JSON.

Uso:
    python generar_html.py test-<tema>.json test-<tema>.html [--paleta ciencias]

Solo librería estándar. Inyecta el JSON en assets/plantilla-test.html y copia
los valores de la paleta elegida (tabla PALETAS, más abajo; son los mismos
colores que usa creador-apuntes).

Marcador del JSON (el único que hace falta rellenar): la cadena exacta /*DATOS*/, que
aparece una sola vez en la plantilla, dentro de
    <script type="application/json" id="datos-test">/*DATOS*/</script>
Se sustituye por el JSON del test tal cual, escribiendo cada "<" como "\\u003c" para que
ningún texto pueda cerrar la etiqueta <script>. Sin poder ejecutar este script, el HTML
se genera a mano igual: leer la plantilla, cambiar /*DATOS*/ por el JSON y no tocar nada
más. Sale con la paleta neutra, que ya va en la plantilla entre las marcas
"/* paleta clara: inicio */ … fin" y "/* paleta oscura: inicio */ … fin"; este script
solo cambia ese bloque si se elige otra paleta. El título lo pone el JavaScript de la
plantilla a partir de meta.titulo. Con --paleta neutra, el resultado es idéntico byte a
byte a la inserción a mano (lo comprueba test_insercion_a_mano_igual_que_el_script). Antes comprueba el esquema con validar.py (y, con varias
correctas, el reparto de las correctas): si hay errores, no genera nada. Los avisos de patrón
no bloquean aquí; se corrigen con validar.py.

El HTML resultante incluye la pantalla final con la revisión pregunta a pregunta y
las exportaciones (DOCX y Markdown), generadas en el navegador por el bloque
<script id="logica-resultados"> de la plantilla, sin librerías ni conexión.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PLANTILLA = RAIZ / "assets" / "plantilla-test.html"

SANS = 'system-ui, "Segoe UI", Roboto, Arial, sans-serif'
SERIF = 'Georgia, Cambria, "Times New Roman", serif'
# fondo, texto, def, ejemplo, ojo, clave, fuente  (contraste WCAG AA verificado)
PALETAS = {
    "neutra":      ("#ffffff", "#1f1f1f", "#1f5f8b", "#2e6b30", "#a3261b", "#7a4b00", SANS),
    "ciencias":    ("#fbfdfb", "#18261f", "#0b6e69", "#3d6b1f", "#b02a1f", "#6b3fa0", SANS),
    "matematicas": ("#fdfdfd", "#1a1c24", "#1d4e89", "#2f6b4f", "#b3261e", "#8a4b00", SANS),
    "historia":    ("#fcf9f2", "#2b2118", "#7a3e12", "#4f6228", "#9e1c1c", "#23527c", SERIF),
    "lengua":      ("#fffdf9", "#241b26", "#6a2c70", "#1f6f6b", "#a8321e", "#8a5a00", SERIF),
    "idiomas":     ("#fafcff", "#1a2230", "#1560a0", "#1b7340", "#b4261a", "#7b3f98", SANS),
    "derecho":     ("#ffffff", "#1b1b1b", "#1c3d6e", "#3f5f3a", "#8f1d1d", "#6b4e16", SERIF),
    "economia":    ("#fbfcfd", "#1c2329", "#0f5c6e", "#2f6b2f", "#b03a12", "#5b3d99", SANS),
    "arte":        ("#fdfbf8", "#2a2226", "#8a2f4c", "#2d6a5e", "#a32d1a", "#5a4a8a", SERIF),
}
ALIAS = {
    "biologia": "ciencias", "quimica": "ciencias", "fisica": "ciencias",
    "estadistica": "matematicas", "geografia": "historia", "literatura": "lengua",
    "oposiciones": "derecho", "empresa": "economia", "humanidades": "arte",
    "filosofia": "arte", "musica": "arte",
}


def _clave(nombre: str) -> str:
    nombre = unicodedata.normalize("NFD", nombre.strip().lower())
    return "".join(c for c in nombre if unicodedata.category(c) != "Mn")


# --- Colores derivados (modo claro y oscuro) -------------------------------------------
# La plantilla usa, además de los seis colores de la paleta:
#   --pagina (fondo detrás de la tarjeta), --texto-suave, --linea, --pista (carril de la
#   barra de progreso), --sobre (texto sobre un color semántico sólido) y --banda (cabecera
#   oscura con texto blanco; es la misma en los dos modos).
# En modo oscuro, los colores semánticos se aclaran hasta CONTRASTE_OSCURO sobre la tarjeta
# para que sigan pasando AA sobre sus propios tintes (la plantilla tiñe como mucho un TINTE_MAX).
# verificar_contraste() comprueba todas las combinaciones que usa la plantilla.
TINTE_MAX = 0.14
CONTRASTE_OSCURO = 6.4
SEMANTICOS = ("def", "ejemplo", "ojo", "clave")


def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def mezcla(a: str, b: str, f: float) -> str:
    """Como color-mix(in srgb, a f, b): f es la parte de a."""
    x, y = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round(x[i] * f + y[i] * (1 - f)):02x}" for i in range(3))


def _luminancia(h: str) -> float:
    def canal(v: int) -> float:
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(h)
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste(a: str, b: str) -> float:
    la, lb = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _hasta(base: str, hacia: str, fondos: tuple[str, ...], minimo: float, desde: float = 0.0) -> str:
    """El primer color mezcla(hacia, base, f), con f creciente, que alcanza el mínimo sobre todos los fondos."""
    for paso in range(int(desde * 100), 101):
        c = mezcla(hacia, base, paso / 100)
        if all(contraste(c, f) >= minimo for f in fondos):
            return c
    return hacia


def _clave_paleta(nombre: str) -> str:
    clave = _clave(nombre)
    clave = ALIAS.get(clave, clave)
    if clave not in PALETAS:
        raise KeyError(nombre)
    return clave


def colores(nombre: str) -> tuple[dict[str, str], dict[str, str]]:
    """(claro, oscuro): todas las variables de color de la plantilla para una paleta."""
    fondo, texto, d, ej, ojo, cl, _ = PALETAS[_clave_paleta(nombre)]
    pagina = mezcla(d, fondo, 0.07)
    banda = mezcla(d, "#000000", 0.5)
    tintes = tuple(mezcla(c, fondo, TINTE_MAX) for c in (d, ej, ojo, cl))
    claro = {"fondo": fondo, "pagina": pagina, "texto": texto, "def": d, "ejemplo": ej, "ojo": ojo, "clave": cl,
             "texto-suave": _hasta(fondo, texto, (fondo, pagina, *tintes), 4.6, 0.6),
             "linea": mezcla(texto, fondo, 0.16), "pista": mezcla(d, fondo, 0.14), "sobre": fondo,
             "banda": banda}
    tarjeta, pagina_o = mezcla(texto, "#000000", 0.85), mezcla(texto, "#000000", 0.62)
    # Cada color semántico, aclarado con blanco lo justo para llegar a CONTRASTE_OSCURO sobre la tarjeta.
    sem = {k: _hasta(v, "#ffffff", (tarjeta,), CONTRASTE_OSCURO) for k, v in zip(SEMANTICOS, (d, ej, ojo, cl))}
    tintes_o = tuple(mezcla(c, tarjeta, TINTE_MAX) for c in sem.values())
    oscuro = {"fondo": tarjeta, "pagina": pagina_o, "texto": mezcla("#ffffff", texto, 0.9), **sem,
              "texto-suave": _hasta(tarjeta, "#ffffff", (tarjeta, pagina_o, *tintes_o), 4.6, 0.5),
              "linea": mezcla("#ffffff", tarjeta, 0.13), "pista": mezcla(sem["def"], tarjeta, 0.22), "sobre": pagina_o,
              "banda": banda}
    return claro, oscuro


def verificar_contraste(v: dict[str, str]) -> list[str]:
    """Combinaciones de texto y fondo que usa la plantilla; devuelve las que no llegan a AA."""
    fallos = []

    def exigir(texto, fondo, minimo, que):
        r = contraste(texto, fondo)
        if r < minimo:
            fallos.append(f"{que}: {r:.2f} (mín. {minimo})")

    for fondo in ("fondo", "pagina"):
        exigir(v["texto"], v[fondo], 7, f"texto sobre {fondo}")
        exigir(v["texto-suave"], v[fondo], 4.5, f"texto-suave sobre {fondo}")
    for k in SEMANTICOS:
        tinte = mezcla(v[k], v["fondo"], TINTE_MAX)
        exigir(v[k], v["fondo"], 4.5, f"{k} sobre la tarjeta")
        exigir(v[k], v["pagina"], 4.5, f"{k} sobre la página")
        exigir(v[k], tinte, 4.5, f"{k} sobre su tinte")
        exigir(v["texto"], tinte, 4.5, f"texto sobre el tinte de {k}")
        exigir(v["texto-suave"], tinte, 4.5, f"texto-suave sobre el tinte de {k}")
        exigir(v["sobre"], v[k], 4.5, f"texto sobre {k} sólido")
    exigir(v["def"], v["pista"], 3, "barra de progreso sobre su carril")
    exigir(v["texto-suave"], v["fondo"], 3, "borde de los campos")
    exigir("#ffffff", v["banda"], 7, "título sobre la banda")
    exigir(mezcla("#ffffff", v["banda"], 0.82), v["banda"], 4.5, "subtítulo sobre la banda")
    return fallos


def _bloque(v: dict[str, str]) -> str:
    return "\n".join(f"  --{k}: {c};" for k, c in v.items() if k not in ("fondo", "texto", *SEMANTICOS))


def paleta_css(nombre: str) -> str:
    clave = _clave_paleta(nombre)
    fondo, texto, d, ej, ojo, clave_c, fuente = PALETAS[clave]
    claro, _ = colores(clave)
    return (
        f"  --fondo: {fondo};\n  --texto: {texto};\n  --def: {d};\n  --ejemplo: {ej};\n"
        f"  --ojo: {ojo};\n  --clave: {clave_c};\n  --fuente: {fuente};\n" + _bloque(claro)
    )


def paleta_css_oscura(nombre: str) -> str:
    _, oscuro = colores(nombre)
    return "\n".join(f"    --{k}: {c};" for k, c in oscuro.items())


def _validar():
    spec = importlib.util.spec_from_file_location("validar", Path(__file__).with_name("validar.py"))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


MARCADOR = "/*DATOS*/"


def insertar_datos(plantilla: str, datos: dict) -> str:
    """Cambia el marcador /*DATOS*/ por el JSON; "<" se escapa para que ningún texto cierre el <script>."""
    if plantilla.count(MARCADOR) != 1:
        raise ValueError(f"La plantilla tiene que tener el marcador {MARCADOR} exactamente una vez.")
    bloque = json.dumps(datos, ensure_ascii=False, indent=1).replace("<", "\\u003c")
    return plantilla.replace(MARCADOR, bloque)


def generar(entrada: Path, salida: Path, paleta: str = "neutra") -> Path:
    datos = json.loads(Path(entrada).read_text(encoding="utf-8"))
    validar = _validar()
    errores = validar.errores_esquema(datos)
    if not errores:  # con varias correctas, un reparto que se aprueba a ciegas tampoco se genera
        errores = validar.errores_reparto(datos)
    if errores:
        raise ValueError("El JSON tiene errores; corrígelos con validar.py:\n  - " + "\n  - ".join(errores))
    plantilla = PLANTILLA.read_text(encoding="utf-8")
    for modo, v in zip(("claro", "oscuro"), colores(paleta)):
        fallos = verificar_contraste(v)
        if fallos:  # no debería pasar con las paletas de la tabla; protege ante cambios en ella
            raise ValueError(f"La paleta «{paleta}» no llega a AA en modo {modo}: " + "; ".join(fallos))
    resultado = insertar_datos(plantilla, datos)
    resultado = re.sub(r"(/\* paleta clara: inicio \*/\n).*?(\n/\* paleta clara: fin \*/)",
                       lambda m: m.group(1) + paleta_css(paleta) + m.group(2), resultado, count=1, flags=re.S)
    resultado = re.sub(r"(/\* paleta oscura: inicio \*/\n).*?(\n/\* paleta oscura: fin \*/)",
                       lambda m: m.group(1) + paleta_css_oscura(paleta) + m.group(2), resultado, count=1, flags=re.S)
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(resultado, encoding="utf-8")
    return salida


def main(argv: list[str] | None = None) -> int:
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Genera el test interactivo en HTML.")
    ap.add_argument("entrada", type=Path)
    ap.add_argument("salida", type=Path)
    ap.add_argument("--paleta", default="neutra",
                    help="neutra, ciencias, matematicas, historia, lengua, idiomas, derecho, economia, arte "
                         "(también vale el nombre de la asignatura: biologia, filosofia…)")
    args = ap.parse_args(argv)
    if not args.entrada.is_file():
        print(f"No existe el archivo de entrada: {args.entrada}", file=sys.stderr)
        return 2
    try:
        salida = generar(args.entrada, args.salida, args.paleta)
    except KeyError:
        print(f"Paleta desconocida: {args.paleta}. Opciones: {', '.join(PALETAS)}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"HTML generado: {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
