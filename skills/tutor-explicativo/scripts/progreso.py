#!/usr/bin/env python3
"""Lleva el progreso de una sesión de tutoría y genera el resumen final.

Uso:
    python progreso.py crear progreso-<tema>.json --tema "Cinética enzimática" \\
        --concepto "Velocidad inicial" --concepto "Km=Velocidad inicial,Vmax" ... \\
        [--modo guiado|socratico|repaso|ejercicio] [--material "apuntes tema 4"] [--objetivo "examen"]
    python progreso.py estado progreso.json "Km" comprobado|explicado|falla|no_visto [--motivo "…"]
    python progreso.py malentendido progreso.json "Km" "cree que Km depende de [E]" [--resuelto]
    python progreso.py resolver progreso.json "Km"            # marca resueltos sus malentendidos
    python progreso.py retomar progreso.json                  # abre otra sesión y dice por dónde seguir
    python progreso.py ver progreso.json
    python progreso.py resumen progreso.json resumen-<tema>.html

Cada concepto del mapa se escribe «Nombre» o «Nombre=Dependencia1,Dependencia2»;
las dependencias tienen que ir antes en el mapa. Estados: no_visto, explicado
(se ha explicado, pero aún no se ha comprobado), comprobado (ha respondido bien
a una pregunta de comprobación) y falla (ha respondido mal; con --motivo).

Todas las órdenes aceptan --fecha AAAA-MM-DD para fijar la fecha (por defecto, hoy).
Solo librería estándar.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import sys
from pathlib import Path

ESTADOS = ("no_visto", "explicado", "comprobado", "falla")
MODOS = ("guiado", "socratico", "repaso", "ejercicio")
NOMBRE_ESTADO = {"no_visto": "No visto", "explicado": "Explicado, sin comprobar", "comprobado": "Comprobado",
                 "falla": "Falla"}
NOMBRE_MODO = {"guiado": "explicación guiada", "socratico": "socrático", "repaso": "repaso exprés",
               "ejercicio": "desatascar ejercicio"}


class ErrorProgreso(ValueError):
    pass


def hoy(fecha: str | None = None) -> str:
    if fecha:
        dt.date.fromisoformat(fecha)  # valida el formato
        return fecha
    return dt.date.today().isoformat()


# --- Modelo ------------------------------------------------------------------

def crear(tema: str, conceptos: list[str], modo: str = "guiado", material: str = "", objetivo: str = "",
          fecha: str | None = None) -> dict:
    if not tema.strip():
        raise ErrorProgreso("falta el tema")
    if modo not in MODOS:
        raise ErrorProgreso(f"modo «{modo}» desconocido (válidos: {', '.join(MODOS)})")
    if not 1 <= len(conceptos) <= 12:
        raise ErrorProgreso("el mapa tiene que tener entre 1 y 12 conceptos (lo normal, 3-8)")
    lista, vistos = [], set()
    for entrada in conceptos:
        nombre, _, deps = entrada.partition("=")
        nombre = nombre.strip()
        dependencias = [d.strip() for d in deps.split(",") if d.strip()]
        if not nombre:
            raise ErrorProgreso(f"concepto sin nombre: «{entrada}»")
        if nombre in vistos:
            raise ErrorProgreso(f"concepto repetido: «{nombre}»")
        for d in dependencias:
            if d not in vistos:
                raise ErrorProgreso(f"«{nombre}» depende de «{d}», que no está antes en el mapa")
        vistos.add(nombre)
        lista.append({"nombre": nombre, "depende_de": dependencias, "estado": "no_visto", "motivo": "",
                      "intentos": 0, "historial": []})
    f = hoy(fecha)
    return {"tema": tema.strip(), "modo": modo, "material": material, "objetivo": objetivo, "creado": f,
            "sesiones": [{"numero": 1, "fecha": f}], "conceptos": lista, "malentendidos": []}


def buscar(p: dict, nombre: str) -> dict:
    for c in p["conceptos"]:
        if c["nombre"].lower() == nombre.strip().lower():
            return c
    raise ErrorProgreso(f"«{nombre}» no está en el mapa ({', '.join(c['nombre'] for c in p['conceptos'])})")


def cambiar_estado(p: dict, nombre: str, estado: str, motivo: str = "", fecha: str | None = None) -> list[str]:
    """Cambia el estado de un concepto. Devuelve avisos (no bloquean)."""
    if estado not in ESTADOS:
        raise ErrorProgreso(f"estado «{estado}» desconocido (válidos: {', '.join(ESTADOS)})")
    c = buscar(p, nombre)
    if estado == "falla" and not motivo.strip():
        raise ErrorProgreso("un concepto que falla necesita --motivo: qué parte concreta no se entiende")
    avisos = []
    if estado == "comprobado":
        pendientes = [d for d in c["depende_de"] if buscar(p, d)["estado"] != "comprobado"]
        if pendientes:
            avisos.append(f"«{c['nombre']}» queda comprobado, pero sus bases ({', '.join(pendientes)}) no lo están")
    if estado in ("comprobado", "falla"):
        c["intentos"] += 1
    c["estado"] = estado
    c["motivo"] = motivo.strip() if estado == "falla" else ""
    c["historial"].append({"fecha": hoy(fecha), "sesion": p["sesiones"][-1]["numero"], "estado": estado,
                           **({"motivo": motivo.strip()} if motivo.strip() else {})})
    return avisos


def anadir_malentendido(p: dict, nombre: str, descripcion: str, resuelto: bool = False,
                        fecha: str | None = None) -> None:
    c = buscar(p, nombre)
    if not descripcion.strip():
        raise ErrorProgreso("describe el malentendido: qué cree el usuario y no es así")
    p["malentendidos"].append({"concepto": c["nombre"], "descripcion": descripcion.strip(), "resuelto": resuelto,
                               "fecha": hoy(fecha), "sesion": p["sesiones"][-1]["numero"]})


def resolver(p: dict, nombre: str) -> int:
    c = buscar(p, nombre)
    n = 0
    for m in p["malentendidos"]:
        if m["concepto"] == c["nombre"] and not m["resuelto"]:
            m["resuelto"] = True
            n += 1
    return n


def siguiente(p: dict) -> dict | None:
    """Por dónde seguir: primero lo que falla, después el primer concepto sin comprobar."""
    for c in p["conceptos"]:
        if c["estado"] == "falla":
            return c
    for c in p["conceptos"]:
        if c["estado"] != "comprobado":
            return c
    return None


def retomar(p: dict, fecha: str | None = None) -> dict | None:
    f = hoy(fecha)
    p["sesiones"].append({"numero": len(p["sesiones"]) + 1, "fecha": f})
    return siguiente(p)


def recuento(p: dict) -> dict[str, int]:
    return {e: sum(1 for c in p["conceptos"] if c["estado"] == e) for e in ESTADOS}


def repasar(p: dict) -> list[str]:
    """Qué repasar: lo que falla, lo explicado sin comprobar y lo que depende de algo que falla."""
    fallan = {c["nombre"] for c in p["conceptos"] if c["estado"] == "falla"}
    salida = []
    for c in p["conceptos"]:
        if c["estado"] == "falla":
            salida.append(f"{c['nombre']}: {c['motivo']}")
        elif c["estado"] == "explicado":
            salida.append(f"{c['nombre']}: explicado, falta comprobar que se entiende")
        elif c["estado"] == "comprobado" and fallan & set(c["depende_de"]):
            salida.append(f"{c['nombre']}: comprobado, pero se apoya en {', '.join(sorted(fallan & set(c['depende_de'])))}")
    salida += [f"Malentendido sin resolver ({m['concepto']}): {m['descripcion']}"
               for m in p["malentendidos"] if not m["resuelto"]]
    return salida


def texto_ver(p: dict) -> str:
    r = recuento(p)
    lineas = [f"{p['tema']} · modo {NOMBRE_MODO.get(p['modo'], p['modo'])} · sesión {p['sesiones'][-1]['numero']}",
              f"Comprobados {r['comprobado']}/{len(p['conceptos'])} · explicados {r['explicado']} · "
              f"fallan {r['falla']} · sin ver {r['no_visto']}"]
    for i, c in enumerate(p["conceptos"], 1):
        deps = f" (necesita: {', '.join(c['depende_de'])})" if c["depende_de"] else ""
        motivo = f" — {c['motivo']}" if c["motivo"] else ""
        lineas.append(f"  {i}. [{NOMBRE_ESTADO[c['estado']]}] {c['nombre']}{deps}{motivo}")
    sig = siguiente(p)
    lineas.append(f"Siguiente: {sig['nombre']}" if sig else "Mapa completo: todos los conceptos comprobados.")
    return "\n".join(lineas)


# --- Resumen HTML ---------------------------------------------------------------

# Diseño de tarjetas común a las skills de estudio, con la paleta neutra: banda oscura, índice en píldoras, cajas con
# etiqueta, modo oscuro e impresión en blanco y negro.
CSS = """
:root {
  --fondo: #ffffff;
  --texto: #1f1f1f;
  --def: #1f5f8b;
  --ejemplo: #2e6b30;
  --ojo: #a3261b;
  --clave: #7a4b00;
  --fuente: system-ui, "Segoe UI", Roboto, Arial, sans-serif;

  /* Derivados de la paleta: los componentes usan solo estos; el modo oscuro y la impresión los cambian. */
  --papel: var(--fondo);
  --pagina: color-mix(in srgb, var(--def) 7%, var(--fondo));
  --tinta: var(--texto);
  --suave: color-mix(in srgb, var(--texto) 74%, var(--fondo));
  --linea: color-mix(in srgb, var(--texto) 16%, var(--fondo));
  --c-def: var(--def);
  --c-ejemplo: var(--ejemplo);
  --c-ojo: var(--ojo);
  --c-clave: var(--clave);
  --sobre: var(--fondo);
  --banda: color-mix(in srgb, var(--def) 50%, #000);
  --sobre-banda: #fff;
  --tinte: 10%;
  --ancho: 48rem;
  --r-tarjeta: 20px;
  --r-control: 12px;
  --sombra: 0 1px 2px color-mix(in srgb, var(--def) 8%, transparent), 0 12px 32px -10px color-mix(in srgb, var(--def) 24%, transparent);
  --ui: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color-scheme: light dark;
}
@media screen and (prefers-color-scheme: dark) {
  :root {
    --papel: color-mix(in srgb, var(--texto) 85%, #000);
    --pagina: color-mix(in srgb, var(--texto) 62%, #000);
    --tinta: color-mix(in srgb, #fff 90%, var(--texto));
    --suave: color-mix(in srgb, #fff 66%, var(--texto));
    --linea: color-mix(in srgb, #fff 18%, var(--texto));
    --c-def: color-mix(in srgb, var(--def) 50%, #fff);
    --c-ejemplo: color-mix(in srgb, var(--ejemplo) 50%, #fff);
    --c-ojo: color-mix(in srgb, var(--ojo) 50%, #fff);
    --c-clave: color-mix(in srgb, var(--clave) 50%, #fff);
    --sobre: var(--pagina);
    --sombra: 0 1px 2px rgb(0 0 0 / .3), 0 12px 32px -10px rgb(0 0 0 / .55);
  }
}

* { box-sizing: border-box; }
html, body { overflow-x: clip; }
html { scroll-padding-top: 4.75rem; }
body { margin: 0; background: var(--pagina); color: var(--tinta); font: 17px/1.55 var(--fuente); overflow-wrap: break-word; }
main { max-width: var(--ancho); margin: 0 auto; padding: 0 1rem 3.5rem; }
h1, h2 { line-height: 1.2; text-wrap: balance; }
h1 { margin: 0; font-size: clamp(1.8rem, 1.2rem + 3vw, 2.6rem); letter-spacing: -.015em; }
h2 { width: fit-content; margin: 2.6rem 0 .9rem; padding-bottom: .3rem; font-size: 1.55rem; letter-spacing: -.01em;
     border-bottom: 3px solid var(--c-def); }
p { margin: .6rem 0; }
:focus-visible { outline: 3px solid var(--c-def); outline-offset: 3px; border-radius: 4px; }

/* Color de cada estado: lo usan las tarjetas del mapa, la barra y el recuento */
.comprobado, .resuelto { --c: var(--c-ejemplo); }
.explicado, .repasar { --c: var(--c-clave); }
.falla, .sin-resolver { --c: var(--c-ojo); }
.no_visto { --c: var(--suave); }
.proxima { --c: var(--c-def); }
.suave { color: var(--suave); }

/* Cabecera: banda a todo el ancho. La pinta border-image, que sobresale sin ensanchar la página */
main > header { margin-bottom: 1.6rem; padding: 2.6rem 0 1.8rem; color: var(--sobre-banda);
                border-image: conic-gradient(var(--banda) 0 0) fill 0 / 0 / 0 100vmax; }
header .subtitulo { color: color-mix(in srgb, var(--sobre-banda) 82%, var(--banda)); }
.subtitulo { margin: .5rem 0 0; font-size: .97rem; color: var(--suave); }
.recuento { display: flex; flex-wrap: wrap; gap: .45rem; margin-top: 1.2rem; font: 600 .82rem/1.35 var(--ui); }
.recuento span { display: inline-flex; align-items: center; gap: .45rem; padding: .28rem .8rem; border-radius: 999px;
                 background: color-mix(in srgb, var(--sobre-banda) 13%, var(--banda)); }
.recuento span::before { content: ""; width: .6rem; height: .6rem; border-radius: 50%; background: color-mix(in srgb, var(--c) 50%, #fff); }
.barra { display: flex; gap: 3px; height: 12px; margin-top: 1.4rem; overflow: hidden; border-radius: 999px; }
.barra span { background: color-mix(in srgb, var(--c) 50%, #fff); }
.barra .no_visto, .recuento .no_visto { --c: var(--banda); }

/* Índice en píldoras, fijo al hacer scroll; solo de pantalla */
nav.tipos { position: sticky; top: .5rem; z-index: 2; width: fit-content; max-width: 100%; margin: 0 auto 1.6rem; padding: .3rem;
            overflow-x: auto; scrollbar-width: none; scroll-target-group: auto; border-radius: 999px;
            background: var(--banda); box-shadow: var(--sombra); font: 600 .88rem/1.2 var(--ui); display: flex; gap: .2rem; }
nav.tipos::-webkit-scrollbar { display: none; }
/* Sin transición: el texto cambia de color al instante y, mientras el fondo se anima, la activa no se lee */
nav.tipos a { flex: none; display: inline-flex; align-items: center; min-height: 2.5rem; padding: .35rem 1rem; border-radius: 999px;
              color: var(--sobre-banda); text-decoration: none; white-space: nowrap; }
nav.tipos a:hover { background: color-mix(in srgb, var(--sobre-banda) 14%, var(--banda)); }
nav.tipos a:focus-visible { outline-color: var(--sobre-banda); outline-offset: -4px; }
nav.tipos a:target-current { background: var(--sobre-banda); color: var(--banda); }
nav.tipos a:target-current:focus-visible { outline-color: var(--banda); }

/* Cajas: siempre con <span class="etiqueta"> */
.caja { margin: 1.1rem 0; padding: 1.05rem 1.25rem 1.1rem; border-radius: var(--r-tarjeta); box-shadow: var(--sombra);
        border: 1px solid color-mix(in srgb, var(--c) 28%, var(--papel)); background: color-mix(in srgb, var(--c) var(--tinte), var(--papel)); }
.caja > :last-child { margin-bottom: 0; }
.etiqueta { display: table; margin-bottom: .5rem; padding: .16rem .75rem; border-radius: 999px; font: 700 .8rem/1.45 var(--ui);
            background: var(--c); color: var(--sobre); }
.caja ul { margin: .4rem 0; padding-left: 1.2rem; }
.caja li { margin: .35rem 0; }

/* Mapa del tema: una tarjeta por concepto, con icono y texto del estado */
ol.mapa { list-style: none; counter-reset: concepto; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(20rem, 100%), 1fr)); gap: .9rem;
          margin: 1.1rem 0; padding: 0; }
ol.mapa > li { counter-increment: concepto; display: grid; grid-template-columns: 2.4rem 1fr; gap: 0 .9rem; margin: 0; }
.icono { display: grid; place-items: center; width: 2.4rem; height: 2.4rem; border-radius: 50%; font: 700 1.15rem/1 var(--ui);
         background: var(--c); color: var(--sobre); }
.nombre { font-weight: 700; }
.nombre::before { content: counter(concepto) ". "; }
.estado { display: block; font: 700 .85rem/1.5 var(--ui); color: var(--c); }
.detalle { display: block; margin-top: .3rem; font-size: .92rem; color: var(--suave); }
footer { margin-top: 2.6rem; font-size: .88rem; color: var(--suave); }

@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }

/* Impresión: blanco y negro, sin fondos ni sombras; cada estado se distingue por el icono y el texto */
@media print {
  @page { size: A4; margin: 1.8cm 1.6cm; }
  :root { --papel: #fff; --pagina: #fff; --tinta: #000; --suave: #333; --linea: #888; --c-def: #000; --c-ejemplo: #000; --c-ojo: #000;
          --c-clave: #000; --sobre: #000; --banda: #fff; --sobre-banda: #000; --tinte: 0%; --sombra: none; --r-tarjeta: 6px; --r-control: 6px; }
  body { font-size: 11pt; }
  main { max-width: none; padding: 0; }
  main > header { margin-bottom: 1rem; padding: 0 0 .6rem; border-image: none; border-bottom: 2px solid #000; }
  nav.tipos, .barra, .recuento span::before { display: none; }
  .recuento { margin-top: .6rem; }
  .recuento span { border: 1px solid #888; background: none; }
  h1 { font-size: 20pt; }
  h2 { font-size: 15pt; border-bottom-width: 1px; }
  h1, h2 { break-after: avoid; }
  .caja { border: 1px solid #888; }
  .etiqueta, .icono { background: none; border: 1px solid #000; }
  .caja { break-inside: avoid; }
}
"""


# En el resumen, cada estado lleva icono y texto: no depende del color.
ICONO = {"comprobado": "✓", "explicado": "?", "falla": "✗", "no_visto": "○"}
TEXTO_ESTADO = {"comprobado": "Dominado", "explicado": "Explicado, sin comprobar", "falla": "Falla", "no_visto": "Sin ver"}


def e(t) -> str:
    return html.escape(str(t if t is not None else ""))


def generar_html(p: dict) -> str:
    r = recuento(p)
    total = len(p["conceptos"])
    orden = ("comprobado", "explicado", "falla", "no_visto")
    sesiones = p["sesiones"]
    fechas = sesiones[0]["fecha"] + (f" a {sesiones[-1]['fecha']}" if sesiones[-1]["fecha"] != sesiones[0]["fecha"] else "")
    secciones = [("repasar", "Qué repasar")] + ([("malentendidos", "Malentendidos")] if p["malentendidos"] else []) + [
        ("mapa", "Mapa del tema"), ("dominas", "Lo que dominas")]
    h = ['<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
         '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
         f"<title>Resumen: {e(p['tema'])}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<main>"]
    # Cabecera: tema, fecha y cuánto hay de cada estado
    h.append(f"<header>\n<h1>{e(p['tema'])}</h1>")
    detalles = [f"{len(sesiones)} sesi{'ones' if len(sesiones) > 1 else 'ón'} ({fechas})",
                f"Modo {NOMBRE_MODO.get(p['modo'], p['modo'])}"]
    if p.get("objetivo"):
        detalles.append(f"para {p['objetivo']}")
    h.append(f'<p class="subtitulo">{e(" · ".join(detalles))}</p>')
    if p.get("material"):
        h.append(f'<p class="subtitulo">Material: {e(p["material"])}</p>')
    h.append('<div class="barra" role="img" aria-label="'
             + e(f"{r['comprobado']} de {total} conceptos comprobados") + '">'
             + "".join(f'<span class="{k}" style="width:{r[k] / total * 100:.2f}%"></span>' for k in orden if r[k]) + "</div>")
    h.append('<div class="recuento">' + "".join(
        f'<span class="{k}">{e(TEXTO_ESTADO[k])}: {r[k]}</span>' for k in orden) + "</div>\n</header>")
    h.append('<nav class="tipos" aria-label="Secciones">'
             + "".join(f'<a href="#{a}">{e(x)}</a>' for a, x in secciones) + "</nav>")

    # Qué repasar y por dónde seguir
    h.append('<h2 id="repasar">Qué repasar</h2>')
    pendientes = repasar(p)
    sin_ver = [c["nombre"] for c in p["conceptos"] if c["estado"] == "no_visto"]
    h.append('<div class="caja repasar"><span class="etiqueta">Pendiente</span>'
             + ("<ul>" + "".join(f"<li>{e(x)}</li>" for x in pendientes) + "</ul>"
                if pendientes else "<p>Nada pendiente de lo que se ha visto.</p>")
             + (f"<p><b>Sin ver todavía:</b> {e(', '.join(sin_ver))}.</p>" if sin_ver else "") + "</div>")
    sig = siguiente(p)
    h.append('<div class="caja proxima"><span class="etiqueta">Próxima sesión</span><p>'
             + e(f"Toca empezar por {sig['nombre']}." if sig else "El mapa está completo; toca practicar.") + "</p></div>")

    if p["malentendidos"]:
        h.append('<h2 id="malentendidos">Malentendidos detectados</h2>')
        for m in p["malentendidos"]:
            clase, etiqueta = ("resuelto", "Resuelto") if m["resuelto"] else ("sin-resolver", "Sin resolver")
            h.append(f'<div class="caja {clase}"><span class="etiqueta">{etiqueta}</span>'
                     f'<p><b>{e(m["concepto"])}:</b> {e(m["descripcion"])}</p></div>')

    h.append('<h2 id="mapa">Mapa del tema</h2>\n<ol class="mapa">')
    for c in p["conceptos"]:
        deps = f"Necesita: {', '.join(c['depende_de'])}" if c["depende_de"] else "Concepto de base"
        h.append(f'<li class="caja {c["estado"]}"><span class="icono" aria-hidden="true">{ICONO[c["estado"]]}</span>'
                 f'<div><span class="nombre">{e(c["nombre"])}</span>'
                 f'<span class="estado">{e(TEXTO_ESTADO[c["estado"]])}</span>'
                 f'<span class="detalle">{e(deps)}{" · " + e(c["motivo"]) if c["motivo"] else ""}</span></div></li>')
    h.append("</ol>")

    domina = [c for c in p["conceptos"] if c["estado"] == "comprobado"]
    h.append('<h2 id="dominas">Lo que dominas</h2>')
    h.append("<ul>" + "".join(
        f"<li>{e(c['nombre'])}" + (f' <span class="suave">(a la {c["intentos"]}.ª)</span>' if c["intentos"] > 1 else "")
        + "</li>" for c in domina) + "</ul>" if domina else "<p>Todavía nada comprobado.</p>")
    h.append("<footer>Resumen generado con la skill tutor-explicativo a partir de las preguntas de comprobación "
             "de la sesión. «Dominado» significa que respondiste bien razonando, no que se te haya explicado.</footer>")
    h.append("</main>\n</body>\n</html>\n")
    return "\n".join(h)


# --- Línea de órdenes -------------------------------------------------------------

def leer(ruta: str) -> dict:
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorProgreso(f"no existe {ruta}: créalo con «progreso.py crear»")


def guardar(ruta: str, p: dict) -> None:
    Path(ruta).write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="Progreso de una sesión de tutoría.")
    sub = ap.add_subparsers(dest="orden", required=True)
    c = sub.add_parser("crear")
    c.add_argument("archivo")
    c.add_argument("--tema", required=True)
    c.add_argument("--concepto", action="append", required=True)
    c.add_argument("--modo", default="guiado")
    c.add_argument("--material", default="")
    c.add_argument("--objetivo", default="")
    s = sub.add_parser("estado")
    s.add_argument("archivo"); s.add_argument("concepto"); s.add_argument("estado")
    s.add_argument("--motivo", default="")
    m = sub.add_parser("malentendido")
    m.add_argument("archivo"); m.add_argument("concepto"); m.add_argument("descripcion")
    m.add_argument("--resuelto", action="store_true")
    rs = sub.add_parser("resolver")
    rs.add_argument("archivo"); rs.add_argument("concepto")
    for nombre in ("retomar", "ver"):
        sub.add_parser(nombre).add_argument("archivo")
    rh = sub.add_parser("resumen")
    rh.add_argument("archivo"); rh.add_argument("salida")
    for parser in sub.choices.values():
        parser.add_argument("--fecha")
    a = ap.parse_args(argv[1:])
    try:
        if a.orden == "crear":
            if Path(a.archivo).exists():
                raise ErrorProgreso(f"{a.archivo} ya existe: usa «retomar» para seguir con él")
            p = crear(a.tema, a.concepto, a.modo, a.material, a.objetivo, a.fecha)
            guardar(a.archivo, p)
            print(texto_ver(p))
            return 0
        p = leer(a.archivo)
        if a.orden == "estado":
            for aviso in cambiar_estado(p, a.concepto, a.estado, a.motivo, a.fecha):
                print(f"Aviso: {aviso}")
            guardar(a.archivo, p)
            print(texto_ver(p))
        elif a.orden == "malentendido":
            anadir_malentendido(p, a.concepto, a.descripcion, a.resuelto, a.fecha)
            guardar(a.archivo, p)
            print(f"Malentendido anotado en «{buscar(p, a.concepto)['nombre']}».")
        elif a.orden == "resolver":
            n = resolver(p, a.concepto)
            guardar(a.archivo, p)
            print(f"{n} malentendido(s) de «{buscar(p, a.concepto)['nombre']}» marcados como resueltos.")
        elif a.orden == "retomar":
            sig = retomar(p, a.fecha)
            guardar(a.archivo, p)
            print(texto_ver(p))
            if sig and sig["estado"] == "falla":
                print(f"Empieza repasando «{sig['nombre']}», que falló: {sig['motivo']}")
        elif a.orden == "ver":
            print(texto_ver(p))
        elif a.orden == "resumen":
            Path(a.salida).write_text(generar_html(p), encoding="utf-8", newline="\n")
            r = recuento(p)
            print(f"{a.salida}: {r['comprobado']}/{len(p['conceptos'])} comprobados, "
                  f"{len(repasar(p))} punto{'s' if len(repasar(p)) != 1 else ''} para repasar")
    except ErrorProgreso as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
