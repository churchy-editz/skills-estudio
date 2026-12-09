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

CSS = """
:root{--fondo:#ffffff;--texto:#1f1f1f;--azul:#1f5f8b;--verde:#2e6b30;--rojo:#a3261b;--ambar:#7a4b00;--gris:#5f6368;
--fuente:system-ui,"Segoe UI",Roboto,Arial,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--texto);font:16px/1.55 var(--fuente)}
main{max-width:820px;margin:0 auto;padding:28px 18px 56px}
h1{font-size:1.55rem;margin:0 0 4px;line-height:1.25}
h2{font-size:1.15rem;margin:30px 0 10px;padding-bottom:4px;border-bottom:2px solid color-mix(in srgb,var(--texto) 14%,var(--fondo))}
.meta{color:var(--gris);font-size:.92rem;margin:0}
.barra{display:flex;height:14px;border-radius:7px;overflow:hidden;margin:18px 0 8px;background:#eceff1}
.barra span{display:block;height:100%}
.leyenda{display:flex;gap:14px;flex-wrap:wrap;font-size:.88rem;color:var(--gris)}
.leyenda i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.comprobado{--c:var(--verde)}.explicado{--c:var(--ambar)}.falla{--c:var(--rojo)}.no_visto{--c:#9aa0a6}
ol.mapa{list-style:none;padding:0;margin:0;counter-reset:n}
ol.mapa li{counter-increment:n;display:grid;grid-template-columns:2.2em 1fr;gap:2px 10px;padding:10px 12px;margin:8px 0;
border:1px solid color-mix(in srgb,var(--texto) 14%,var(--fondo));border-left:5px solid var(--c);border-radius:6px}
ol.mapa li::before{content:counter(n);font-weight:700;color:var(--c);grid-row:span 3}
.nombre{font-weight:600}.estado{font-size:.85rem;font-weight:700;color:var(--c);text-transform:uppercase;letter-spacing:.03em}
.detalle{font-size:.92rem;color:var(--gris)}
ul.lista{padding-left:1.2em}ul.lista li{margin:5px 0}
.mal{border-left:4px solid var(--rojo);background:color-mix(in srgb,var(--rojo) 7%,var(--fondo));padding:8px 12px;margin:8px 0;border-radius:4px}
.mal.ok{border-left-color:var(--verde);background:color-mix(in srgb,var(--verde) 7%,var(--fondo))}
.mal b{font-size:.82rem;text-transform:uppercase;letter-spacing:.03em}
footer{margin-top:36px;font-size:.85rem;color:var(--gris)}
@media print{main{padding:0}body{font-size:11pt}}
"""


def e(t) -> str:
    return html.escape(str(t if t is not None else ""))


def generar_html(p: dict) -> str:
    r = recuento(p)
    total = len(p["conceptos"])
    colores = {"comprobado": "var(--verde)", "explicado": "var(--ambar)", "falla": "var(--rojo)", "no_visto": "#9aa0a6"}
    sesiones = p["sesiones"]
    fechas = sesiones[0]["fecha"] + (f" a {sesiones[-1]['fecha']}" if sesiones[-1]["fecha"] != sesiones[0]["fecha"] else "")
    h = ['<!doctype html><html lang="es"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1">'
         f"<title>Resumen: {e(p['tema'])}</title><style>{CSS}</style></head><body><main>"]
    h.append(f"<h1>{e(p['tema'])}</h1>")
    detalles = [f"Modo {NOMBRE_MODO.get(p['modo'], p['modo'])}",
                f"{len(sesiones)} sesión{'es' if len(sesiones) > 1 else ''} ({fechas})"]
    if p.get("objetivo"):
        detalles.append(f"para {p['objetivo']}")
    h.append(f'<p class="meta">{e(" · ".join(detalles))}</p>')
    if p.get("material"):
        h.append(f'<p class="meta">Material: {e(p["material"])}</p>')
    h.append('<div class="barra" role="img" aria-label="'
             + e(f"{r['comprobado']} de {total} conceptos comprobados") + '">'
             + "".join(f'<span style="width:{r[k] / total * 100:.2f}%;background:{colores[k]}"></span>'
                       for k in ("comprobado", "explicado", "falla", "no_visto") if r[k]) + "</div>")
    h.append('<div class="leyenda">' + "".join(
        f'<span><i style="background:{colores[k]}"></i>{e(NOMBRE_ESTADO[k])}: {r[k]}</span>'
        for k in ("comprobado", "explicado", "falla", "no_visto")) + "</div>")

    domina = [c for c in p["conceptos"] if c["estado"] == "comprobado"]
    h.append("<h2>Lo que dominas</h2>")
    h.append("<ul class=\"lista\">" + "".join(
        f"<li>{e(c['nombre'])}" + (f" <span class=\"detalle\">(a la {c['intentos']}.ª)</span>" if c["intentos"] > 1 else "")
        + "</li>" for c in domina) + "</ul>" if domina else "<p>Todavía nada comprobado.</p>")
    h.append("<h2>Qué repasar</h2>")
    pendientes = repasar(p)
    sin_ver = [c["nombre"] for c in p["conceptos"] if c["estado"] == "no_visto"]
    h.append("<ul class=\"lista\">" + "".join(f"<li>{e(x)}</li>" for x in pendientes) + "</ul>"
             if pendientes else "<p>Nada pendiente de lo que se ha visto.</p>")
    if sin_ver:
        h.append(f"<p><b>Sin ver todavía:</b> {e(', '.join(sin_ver))}.</p>")

    if p["malentendidos"]:
        h.append("<h2>Malentendidos detectados</h2>")
        for m in p["malentendidos"]:
            clase = "mal ok" if m["resuelto"] else "mal"
            etiqueta = "Resuelto" if m["resuelto"] else "Sin resolver"
            h.append(f'<div class="{clase}"><b>{etiqueta} · {e(m["concepto"])}</b><br>{e(m["descripcion"])}</div>')

    h.append("<h2>Mapa del tema</h2><ol class=\"mapa\">")
    for c in p["conceptos"]:
        deps = f"Necesita: {', '.join(c['depende_de'])}" if c["depende_de"] else "Concepto de base"
        h.append(f'<li class="{c["estado"]}"><span class="nombre">{e(c["nombre"])}</span>'
                 f'<span class="estado">{e(NOMBRE_ESTADO[c["estado"]])}</span>'
                 f'<span class="detalle">{e(deps)}{" · " + e(c["motivo"]) if c["motivo"] else ""}</span></li>')
    h.append("</ol>")
    sig = siguiente(p)
    h.append(f"<p><b>Próxima sesión:</b> {e('empezar por ' + sig['nombre']) if sig else 'el mapa está completo; toca practicar.'}</p>")
    h.append("<footer>Resumen generado con la skill tutor-explicativo a partir de las preguntas de comprobación "
             "de la sesión. «Comprobado» significa que respondiste bien razonando, no que se te haya explicado.</footer>")
    h.append("</main></body></html>")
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
