#!/usr/bin/env python3
"""Genera el informe de corrección (HTML autocontenido) a partir del JSON.

Uso:
    python informe_html.py correccion-<nombre>.json correccion-<nombre>.html [--paleta ciencias]

Antes valida el JSON con validar_correccion.py: con errores no genera nada; los
avisos se muestran pero no bloquean. El HTML incluye la valoración orientativa
por criterio y global, los 3 cambios con más impacto, los puntos fuertes, los
comentarios por gravedad (filtrables, los menores plegados), las comprobaciones de los scripts (los
cálculos con su fórmula) y, si existe, la comparación con la versión anterior.
Se imprime bien en papel. Solo librería estándar.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validar_correccion import informe as informe_validacion, nota_global, validar  # noqa: E402

SANS = 'system-ui, "Segoe UI", Roboto, Arial, sans-serif'
SERIF = 'Georgia, Cambria, "Times New Roman", serif'
# fondo, texto, def (comentarios menores), ejemplo (puntos fuertes), ojo (críticos), clave (importantes), fuente.
# Contraste WCAG AA verificado, en claro y en oscuro.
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
ALIAS = {"biologia": "ciencias", "bioquimica": "ciencias", "quimica": "ciencias", "fisica": "ciencias",
         "informatica": "matematicas", "ingenieria": "matematicas", "estadistica": "matematicas"}

TXT = {
    "es": {"orientativa": "Valoración orientativa. La nota real la pone tu profesor con su rúbrica; esta sirve para "
                          "saber dónde se pierden puntos.", "global": "Nota orientativa", "criterio": "Criterio",
           "peso": "Peso", "nota": "Nota", "por_que": "Por qué", "prioridades": "Los 3 cambios que más suben la nota",
           "fuertes": "Puntos fuertes", "comentarios": "Comentarios", "secciones": "Secciones", "nav_prioridades": "Los 3 cambios",
           "criterios": "Valoración por criterios", "nav_criterios": "Criterios", "nav_version": "Versión anterior",
           "nav_comprobaciones": "Comprobaciones", "cambio": "Cambio", "ver": "Ver", "todos": "Todos", "critico": "Crítico",
           "importante": "Importante", "menor": "Menor", "criticos": "críticos", "importantes": "importantes", "menores": "menores", "que_falla": "Qué falla", "por_que_importa": "Por qué importa",
           "como": "Cómo arreglarlo", "ejemplo": "Por ejemplo", "comprobaciones": "Comprobaciones automáticas",
           "calculos": "Cálculos recalculados", "estructura": "Estructura", "referencias": "Citas y bibliografía",
           "numeros": "Cifras y unidades", "formula": "Fórmula", "valores": "Datos", "resultado": "Resultado",
           "trabajo": "En el trabajo", "estado": "Estado", "coincide": "Coincide", "no_coincide": "No coincide",
           "sin_dato": "Sin dato", "ninguno": "Sin avisos.", "version": "Respecto a la versión anterior",
           "arreglados": "Arreglado", "siguen": "Sigue igual", "nuevos": "Nuevo", "verificar": "Verificar con la bibliografía",
           "casos": "casos", "pie": "Corrección hecha con la skill corrector-trabajos. Los comentarios señalan qué "
                                   "cambiar; la redacción sigue siendo tuya.", "rubrica": "Rúbrica",
           "tipo": {"laboratorio": "Informe de laboratorio", "tecnico": "Memoria de prácticas / informe técnico",
                    "tfg": "TFG / TFM", "ensayo": "Ensayo / trabajo teórico", "bibliografico": "Trabajo bibliográfico"}},
    "en": {"orientativa": "Indicative grade. Your lecturer sets the real mark with their own rubric; this one shows "
                          "where marks are lost.", "global": "Indicative grade", "criterio": "Criterion",
           "peso": "Weight", "nota": "Grade", "por_que": "Why", "prioridades": "The 3 changes that raise the grade most",
           "fuertes": "Strengths", "comentarios": "Comments", "secciones": "Sections", "nav_prioridades": "The 3 changes",
           "criterios": "Grade by criterion", "nav_criterios": "Criteria", "nav_version": "Previous version",
           "nav_comprobaciones": "Checks", "cambio": "Change", "ver": "See", "todos": "All", "critico": "Critical",
           "importante": "Major", "menor": "Minor", "criticos": "critical", "importantes": "major", "menores": "minor", "que_falla": "What is wrong", "por_que_importa": "Why it matters",
           "como": "How to fix it", "ejemplo": "For example", "comprobaciones": "Automatic checks",
           "calculos": "Recalculated values", "estructura": "Structure", "referencias": "Citations and references",
           "numeros": "Numbers and units", "formula": "Formula", "valores": "Data", "resultado": "Result",
           "trabajo": "In the work", "estado": "Status", "coincide": "Matches", "no_coincide": "Does not match",
           "sin_dato": "No value", "ninguno": "No warnings.", "version": "Compared with the previous version",
           "arreglados": "Fixed", "siguen": "Unchanged", "nuevos": "New", "verificar": "Check against the literature",
           "casos": "cases", "pie": "Feedback produced with the corrector-trabajos skill. The comments say what to "
                                   "change; the writing is still yours.", "rubrica": "Rubric",
           "tipo": {"laboratorio": "Lab report", "tecnico": "Technical report", "tfg": "Final-year project",
                    "ensayo": "Essay", "bibliografico": "Literature review"}},
}
ORDEN = ("critico", "importante", "menor")
PLURAL = {"critico": "criticos", "importante": "importantes", "menor": "menores"}


def e(t) -> str:
    return html.escape(str(t if t is not None else ""))


def paleta_css(nombre: str) -> str:
    clave = ALIAS.get(nombre, nombre)
    nombres = ("fondo", "texto", "def", "ejemplo", "ojo", "clave", "fuente")
    return "\n".join(f"  --{n}: {v};" for n, v in zip(nombres, PALETAS.get(clave, PALETAS["neutra"])))


def decimal(texto: str, idioma: str) -> str:
    """Coma decimal en los resultados de los scripts si el trabajo no está en inglés."""
    return texto if idioma == "en" else re.sub(r"(?<=\d)\.(?=\d)", ",", texto)


def num(x, idioma: str, dec: int = 1) -> str:
    t = f"{float(x):.{dec}f}"
    return t.replace(".", ",") if idioma != "en" else t


# Diseño de tarjetas común a las skills de estudio: banda oscura, índice en píldoras, cajas con etiqueta, tablas
# redondeadas (tarjetas en el móvil), modo oscuro e impresión en blanco y negro. /*PALETA*/ lo rellena paleta_css().
CSS = """
:root {
/*PALETA*/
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
  --ancho: 52rem;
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
h1, h2, h3 { line-height: 1.2; text-wrap: balance; }
h1 { margin: 0; font-size: clamp(1.8rem, 1.2rem + 3vw, 2.6rem); letter-spacing: -.015em; }
h2 { width: fit-content; margin: 2.6rem 0 .9rem; padding-bottom: .3rem; font-size: 1.55rem; letter-spacing: -.01em;
     border-bottom: 3px solid var(--c-def); }
h3 { margin: 1.8rem 0 .5rem; font-size: 1.2rem; }
p { margin: .6rem 0; }
a { color: var(--c-def); text-underline-offset: .15em; }
code { font-size: .92em; }
:focus-visible { outline: 3px solid var(--c-def); outline-offset: 3px; border-radius: 4px; }

/* Color de cada gravedad (y de los puntos fuertes): lo usan cajas, recuento y etiquetas */
.critico { --c: var(--c-ojo); }
.importante { --c: var(--c-clave); }
.menor, .prioridad { --c: var(--c-def); }
.fuerte { --c: var(--c-ejemplo); }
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
.cabecera { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1.2rem 2.5rem; }
.cabecera > :first-child { flex: 1 1 20rem; }
.nota { margin: 0; font: 600 1rem/1.3 var(--ui); }
.nota strong { font-size: 4.4rem; line-height: 1; letter-spacing: -.03em; font-variant-numeric: tabular-nums; }
.nota small { display: block; margin-top: .5rem; font-size: .92rem; }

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
.caja:target { outline: 3px solid var(--c); outline-offset: 3px; }

/* Los 3 cambios con más impacto: en fila si caben */
ol.prioridades { list-style: none; display: grid; grid-template-columns: repeat(auto-fit, minmax(12.5rem, 1fr)); gap: 1rem; margin: 1.1rem 0; padding: 0; }
.prioridad { display: flex; flex-direction: column; margin: 0; }
.prioridad .etiqueta { align-self: flex-start; }
.prioridad p { margin: 0 0 .8rem; }
.refs { display: flex; flex-wrap: wrap; gap: .4rem; margin-top: auto; }
.refs a { padding: .25rem .75rem; border: 1px solid currentColor; border-radius: 999px; font: 600 .82rem/1.45 var(--ui); text-decoration: none; }
.refs a:hover { background: var(--papel); }

ul.fuertes { list-style: none; margin: 1.1rem 0; padding: 0; }
ul.fuertes > li { margin: .65rem 0; padding: .8rem 1.1rem; border-radius: var(--r-control); }

/* Comentarios, por gravedad; los menores, plegados */
.filtros { display: flex; flex-wrap: wrap; gap: .45rem; margin: .9rem 0; }
.filtros button { min-height: 2.5rem; padding: .35rem 1rem; border: 1.5px solid var(--linea); border-radius: 999px; cursor: pointer;
                  background: var(--papel); color: var(--tinta); font: 600 .88rem/1.2 var(--ui); }
.filtros button:hover { border-color: var(--c-def); }
.filtros button[aria-pressed=true] { background: var(--c-def); border-color: var(--c-def); color: var(--sobre); }
.cab { display: flex; flex-wrap: wrap; align-items: center; gap: .35rem .8rem; font: .86rem/1.4 var(--ui); color: var(--suave); }
.cab .etiqueta { margin: 0; }
.cab b { color: var(--tinta); }
.extra { padding: .1rem .7rem; border: 1px solid currentColor; border-radius: 999px; font-weight: 600; color: var(--c); background: var(--papel); }
blockquote { margin: .8rem 0; padding: .7rem 1rem; border-radius: var(--r-control); background: var(--papel); font-style: italic; }
dl { display: grid; grid-template-columns: max-content 1fr; gap: .5rem 1.1rem; margin: .8rem 0 0; }
dt { font: 650 .88rem/1.75 var(--ui); }
dd { margin: 0; }
.ej { font-style: italic; }
details { margin: 1.1rem 0; padding: 0 1rem; border: 1px solid var(--linea); border-radius: var(--r-control); background: var(--papel); }
summary { display: flex; align-items: center; gap: .65rem; min-height: 3rem; margin: 0 -1rem; padding: .55rem 1rem; border-radius: var(--r-control);
          list-style: none; cursor: pointer; font: 650 .95rem/1.35 var(--ui); color: var(--c-def); }
summary h3 { margin: 0; font: inherit; }
summary::-webkit-details-marker { display: none; }
summary::before { content: ""; flex: none; width: .5rem; height: .5rem; margin: 0 .15rem; border: solid currentColor; border-width: 0 2.5px 2.5px 0;
                  transform: rotate(-45deg); transition: transform .15s; }
summary:hover { background: color-mix(in srgb, var(--c-def) 8%, var(--papel)); }
details[open] > summary::before { transform: rotate(45deg); }

/* Tablas. Con más de 4 columnas, dentro de <div class="scroll"> */
table { width: 100%; margin: 1.1rem 0; border-collapse: separate; border-spacing: 0; overflow: hidden; border-radius: var(--r-control);
        background: var(--papel); box-shadow: var(--sombra); font-size: .94rem; }
th, td { padding: .65rem .85rem; border-bottom: 1px solid var(--linea); text-align: left; vertical-align: top; }
thead th { border-bottom: 0; background: var(--banda); color: var(--sobre-banda); font: 600 .88rem/1.4 var(--ui); }
tbody th { font-weight: 650; background: color-mix(in srgb, var(--c-def) 7%, var(--papel)); }
tbody tr:last-child > * { border-bottom: 0; }
td.n { white-space: nowrap; font-variant-numeric: tabular-nums; }
.barra { width: 5rem; height: 8px; margin-top: .35rem; overflow: hidden; border-radius: 999px; background: color-mix(in srgb, var(--c-def) 18%, var(--papel)); }
.barra span { display: block; height: 100%; border-radius: inherit; background: var(--c-def); }
.ok, .mal { font-weight: 650; white-space: nowrap; }
.ok { color: var(--c-ejemplo); }
.mal { color: var(--c-ojo); }
.ok::before { content: "✓ " / ""; }
.mal::before { content: "✗ " / ""; }
.scroll { overflow-x: auto; margin: 0 -1rem; padding: 0 1rem .8rem; }

/* Avisos de los scripts */
ul.avisos { list-style: none; display: grid; gap: .65rem; margin: 1.1rem 0; padding: 0; }
ul.avisos > li { padding: .75rem 1.1rem; border-radius: var(--r-control); background: var(--papel); box-shadow: var(--sombra); }
ul.avisos .etiqueta { display: inline-block; margin: 0 .5rem 0 0; }
footer { margin-top: 2.6rem; font-size: .88rem; color: var(--suave); }

@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }

/* Móvil: cada fila de tabla pasa a tarjeta; data-l lleva la cabecera de su columna */
@media screen and (max-width: 34rem) {
  dl { grid-template-columns: 1fr; gap: 0; }
  dd { margin-bottom: .6rem; }
  table:not(figure table):has(td[data-l]) { display: block; overflow: visible; border: 0; border-radius: 0; background: none; box-shadow: none; }
  table:not(figure table):has(td[data-l]) thead { display: none; }
  table:not(figure table):has(td[data-l]) tbody { display: grid; gap: .75rem; }
  table:not(figure table):has(td[data-l]) tr { display: block; overflow: hidden; padding: .35rem 0; border-radius: var(--r-control);
                                               background: var(--papel); box-shadow: var(--sombra); }
  table:not(figure table):has(td[data-l]) :is(td, tbody th) { display: block; padding: .4rem 1rem; border: 0; }
  table:not(figure table):has(td[data-l]) tbody th { margin-top: -.35rem; padding-block: .65rem; }
  table:not(figure table) td[data-l]:not([data-l=""])::before { content: attr(data-l); display: block; font: 700 .78rem/1.5 var(--ui); color: var(--c, var(--c-def)); }
  td.n { white-space: normal; }
}

/* Impresión: blanco y negro, sin fondos ni sombras; los menores salen desplegados aunque haya un filtro puesto */
@media print {
  @page { size: A4; margin: 1.8cm 1.6cm; }
  :root { --papel: #fff; --pagina: #fff; --tinta: #000; --suave: #333; --linea: #888; --c-def: #000; --c-ejemplo: #000; --c-ojo: #000;
          --c-clave: #000; --sobre: #000; --banda: #fff; --sobre-banda: #000; --tinte: 0%; --sombra: none; --r-tarjeta: 6px; --r-control: 6px; }
  body { font-size: 11pt; }
  main { max-width: none; padding: 0; }
  main > header { margin-bottom: 1rem; padding: 0 0 .6rem; border-image: none; border-bottom: 2px solid #000; }
  nav.tipos, .filtros, .refs, .barra, .recuento span::before, summary::before { display: none; }
  .recuento { margin-top: .6rem; }
  .recuento span { border: 1px solid #888; background: none; }
  .nota strong { font-size: 34pt; }
  h1 { font-size: 20pt; }
  h2 { font-size: 15pt; border-bottom-width: 1px; }
  h1, h2, h3, summary { break-after: avoid; }
  a { color: inherit; text-decoration: none; }
  .caja, table, ul.avisos > li, blockquote { border: 1px solid #888; }
  .etiqueta { background: none; border: 1px solid #000; }
  .caja:target { outline: 0; }
  thead th { border-bottom: 1.5px solid #000; font-weight: 700; }
  tbody th { background: none; }
  .caja, tr, ul.avisos > li { break-inside: avoid; }
  .scroll { overflow: visible; margin: 0; padding: 0; }
  .scroll table { font-size: 8.5pt; }
  .scroll :is(th, td) { padding: .35rem .5rem; }
  .scroll :is(td.n, .ok, .mal) { white-space: normal; }
  .grupo[hidden] { display: block; }
  details { padding: 0; border: 0; }
  summary { margin: 0; padding: 0; min-height: 0; }
  details::details-content { display: block; block-size: auto; content-visibility: visible; opacity: 1; }
}
"""

# Filtro por gravedad. Un enlace a un comentario quita el filtro si lo oculta y abre los menores si está plegado.
JS = """
(function () {
  var botones = document.querySelectorAll(".filtros button"), grupos = document.querySelectorAll(".grupo");
  function filtrar(g) {
    botones.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.g === g); });
    grupos.forEach(function (s) {
      s.hidden = g !== "todos" && s.dataset.g !== g;
      if (s.dataset.g === g && s.tagName === "DETAILS") s.open = true;
    });
  }
  function mostrar(hash) {
    var c = document.getElementById(decodeURIComponent(hash.slice(1))), s = c && c.closest(".grupo");
    if (!s) return;
    if (s.hidden) filtrar("todos");
    if (s.tagName === "DETAILS") s.open = true;
    c.scrollIntoView();
  }
  botones.forEach(function (b) { b.addEventListener("click", function () { filtrar(b.dataset.g); }); });
  document.querySelectorAll(".refs a").forEach(function (a) { a.addEventListener("click", function () { mostrar(a.hash); }); });
  if (location.hash) mostrar(location.hash);
})();
"""


def _ubicacion(u) -> str:
    if isinstance(u, dict):
        partes = [u.get("seccion", "")]
        if u.get("pagina"):
            partes.append(f"p. {u['pagina']}")
        if u.get("parrafo"):
            partes.append(f"párr. {u['parrafo']}")
        return ", ".join(p for p in partes if p)
    return str(u or "")


def _avisos_script(r: dict | None, t: dict) -> str:
    if not r:
        return ""
    avisos = r.get("avisos", [])
    if not avisos:
        return f"<p>{e(t['ninguno'])}</p>"
    items = []
    for a in avisos:
        g = a.get("gravedad", "menor")
        items.append(f'<li class="{e(g)}"><span class="etiqueta">{e(t.get(g, g))}</span>{e(a.get("detalle", ""))}'
                     + (f' <span class="suave">({e(a["seccion"])})</span>' if a.get("seccion") else "") + "</li>")
    return '<ul class="avisos">' + "".join(items) + "</ul>"


def _comentario(c: dict, t: dict, nombres_criterio: dict) -> str:
    g = c.get("gravedad", "menor")
    criterio = c.get("criterio", "")
    criterio_txt = f"{criterio} · {nombres_criterio.get(criterio, '')}" if criterio in nombres_criterio else criterio
    extra = []
    if c.get("casos"):
        extra.append(f'{c["casos"]} {t["casos"]}')
    if c.get("verificar"):
        extra.append(t["verificar"])
    cabecera = [f"<b>{e(c.get('id'))}</b>"] + [f"<span>{e(x)}</span>" for x in (_ubicacion(c.get("ubicacion")), criterio_txt) if x]
    campos = [(t["que_falla"], e(c.get("que_falla"))), (t["por_que_importa"], e(c.get("por_que_importa"))),
              (t["como"], e(c.get("como_arreglarlo")))]
    h = [f'<article class="caja {e(g)}" id="{e(c.get("id"))}">\n<div class="cab"><span class="etiqueta">{e(t.get(g, g))}</span>'
         + "".join(cabecera) + "".join(f'<span class="extra">{e(x)}</span>' for x in extra) + "</div>",
         f'<blockquote>{e(c.get("cita"))}</blockquote>\n<dl>']
    h += [f"<dt>{e(nombre)}</dt><dd>{valor}</dd>" for nombre, valor in campos if valor]
    if c.get("ejemplo"):
        h.append(f'<dt>{e(t["ejemplo"])}</dt><dd class="ej">{e(c["ejemplo"])}</dd>')
    h.append("</dl>\n</article>")
    return "\n".join(h)


def generar(corr: dict, paleta: str = "neutra") -> str:
    meta = corr.get("meta", {})
    idioma = "en" if str(meta.get("idioma", "es")).lower().startswith("en") else "es"
    t = TXT[idioma]
    val = corr.get("valoracion", {})
    criterios = val.get("criterios", [])
    global_ = val.get("global") if val.get("global") is not None else nota_global(criterios)
    comentarios = sorted(corr.get("comentarios", []), key=lambda c: (ORDEN.index(c.get("gravedad", "menor"))
                                                                       if c.get("gravedad") in ORDEN else 3))
    nombres_criterio = {c["id"]: c["nombre"] for c in criterios}
    cuenta = {g: sum(1 for c in comentarios if c.get("gravedad") == g) for g in ORDEN}
    secciones = [(ancla, titulo) for ancla, titulo, hay in (
        ("prioridades", t["nav_prioridades"], corr.get("prioridades")), ("criterios", t["nav_criterios"], criterios),
        ("fuertes", t["fuertes"], corr.get("puntos_fuertes")), ("comentarios", t["comentarios"], True),
        ("version", t["nav_version"], corr.get("version_anterior")),
        ("comprobaciones", t["nav_comprobaciones"], corr.get("comprobaciones"))) if hay]
    h = [f'<!doctype html>\n<html lang="{idioma}">\n<head>\n<meta charset="utf-8">\n'
         '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
         f'<title>{e(meta.get("titulo", "Corrección"))}</title>\n'
         f'<style>{CSS.replace("/*PALETA*/", paleta_css(paleta))}</style>\n</head>\n<body>\n<main>']
    # Cabecera: título, tipo y nota
    h.append(f'<header>\n<div class="cabecera">\n<div>\n<h1>{e(meta.get("titulo", ""))}</h1>')
    detalles = [t["tipo"].get(meta.get("tipo", ""), meta.get("tipo", "")), meta.get("asignatura", ""),
                meta.get("nivel", ""), meta.get("fecha", "")]
    h.append(f'<p class="subtitulo">{e(" · ".join(d for d in detalles if d))}</p>')
    if meta.get("rubrica"):
        h.append(f'<p class="subtitulo">{e(t["rubrica"])}: {e(meta["rubrica"])}'
                 + (f' · {e(meta["exigencia"])}' if meta.get("exigencia") else "") + "</p>")
    h.append(f'</div>\n<p class="nota"><strong>{num(global_, idioma)}</strong> / 10 <small>{e(t["global"])}</small></p>\n</div>')
    h.append('<div class="recuento">'
             + "".join(f'<span class="{g}">{cuenta[g]} {e(t[g].lower() if cuenta[g] == 1 else t[PLURAL[g]])}</span>'
                       for g in ORDEN if cuenta[g])
             + "</div>\n</header>")
    if len(secciones) > 1:
        h.append(f'<nav class="tipos" aria-label="{e(t["secciones"])}">'
                 + "".join(f'<a href="#{a}">{e(x)}</a>' for a, x in secciones) + "</nav>")
    h.append(f'<div class="caja importante"><span class="etiqueta">{e(t["global"])}</span><p>{e(t["orientativa"])}</p></div>')
    if corr.get("resumen"):
        h.append(f"<p>{e(corr['resumen'])}</p>")
    # Prioridades
    if corr.get("prioridades"):
        h.append(f'<h2 id="prioridades">{e(t["prioridades"])}</h2>\n<ol class="prioridades">')
        for i, p in enumerate(corr["prioridades"], 1):
            texto = p.get("texto", "") if isinstance(p, dict) else str(p)
            refs = p.get("comentarios", []) if isinstance(p, dict) else []
            enlaces = "".join(f'<a href="#{e(r)}">{e(t["ver"])} {e(r)}</a>' for r in refs)
            h.append(f'<li class="caja prioridad"><span class="etiqueta">{e(t["cambio"])} {i}</span><p>{e(texto)}</p>'
                     + (f'<div class="refs">{enlaces}</div>' if enlaces else "") + "</li>")
        h.append("</ol>")
    # Valoración por criterios
    if criterios:
        h.append(f'<h2 id="criterios">{e(t["criterios"])}</h2>\n<table>\n<thead><tr><th>{e(t["criterio"])}</th><th>{e(t["peso"])}</th>'
                 f'<th>{e(t["nota"])}</th><th>{e(t["por_que"])}</th></tr></thead>\n<tbody>')
        for c in criterios:
            h.append(f'<tr><th>{e(c["nombre"])}</th><td class="n" data-l="{e(t["peso"])}">{e(c["peso"])} %</td>'
                     f'<td class="n" data-l="{e(t["nota"])}">{num(c["nota"], idioma)}'
                     f'<div class="barra" aria-hidden="true"><span style="width:{float(c["nota"]) * 10:.0f}%"></span></div></td>'
                     f'<td data-l="{e(t["por_que"])}">{e(c.get("justificacion", ""))}</td></tr>')
        h.append("</tbody>\n</table>")
    if corr.get("puntos_fuertes"):
        h.append(f'<h2 id="fuertes">{e(t["fuertes"])}</h2>\n<ul class="fuertes">')
        for p in corr["puntos_fuertes"]:
            texto = p.get("texto", "") if isinstance(p, dict) else str(p)
            donde = p.get("ubicacion", "") if isinstance(p, dict) else ""
            sitio = f' <span class="suave">({e(_ubicacion(donde))})</span>' if donde else ""
            h.append(f'<li class="caja fuerte">{e(texto)}{sitio}</li>')
        h.append("</ul>")
    # Comentarios, agrupados por gravedad; los menores, plegados
    h.append(f'<h2 id="comentarios">{e(t["comentarios"])} ({len(comentarios)})</h2>')
    h.append(f'<div class="filtros" role="group" aria-label="{e(t["comentarios"])}">'
             f'<button type="button" data-g="todos" aria-pressed="true">{e(t["todos"])}</button>'
             + "".join(f'<button type="button" data-g="{g}" aria-pressed="false">{e(t[g])} ({cuenta[g]})</button>'
                       for g in ORDEN if cuenta[g]) + "</div>")
    for g in dict.fromkeys(c.get("gravedad", "menor") for c in comentarios):
        grupo = [c for c in comentarios if c.get("gravedad", "menor") == g]
        titulo = f"<h3>{e(t[PLURAL[g]].capitalize() if g in PLURAL else g)} ({len(grupo)})</h3>"
        plegado = g == "menor"
        h.append(f'<details class="grupo" data-g="menor">\n<summary>{titulo}</summary>' if plegado
                 else f'<section class="grupo" data-g="{e(g)}">\n{titulo}')
        h += [_comentario(c, t, nombres_criterio) for c in grupo]
        h.append("</details>" if plegado else "</section>")
    # Versión anterior
    va = corr.get("version_anterior")
    if va:
        h.append(f'<h2 id="version">{e(t["version"])}</h2>\n<table><tbody>')
        for clave in ("arreglados", "siguen", "nuevos"):
            items = va.get(clave, [])
            h.append(f'<tr><th>{e(t[clave])} ({len(items)})</th><td>'
                     + "<br>".join(e(i.get("texto", i) if isinstance(i, dict) else i) for i in items) + "</td></tr>")
        h.append("</tbody></table>")
    # Comprobaciones de los scripts
    comp = corr.get("comprobaciones") or {}
    if comp:
        h.append(f'<h2 id="comprobaciones">{e(t["comprobaciones"])}</h2>')
        calc = comp.get("calculos")
        if calc and calc.get("resultados"):
            h.append(f'<h3>{e(t["calculos"])}</h3>\n<div class="scroll"><table>\n<thead><tr><th>Id</th>'
                     + "".join(f"<th>{e(t[k])}</th>" for k in ("formula", "valores", "resultado", "trabajo", "estado"))
                     + "</tr></thead>\n<tbody>")
            for r in calc["resultados"]:
                estado = {True: f'<span class="ok">{e(t["coincide"])}</span>',
                          False: f'<span class="mal">{e(t["no_coincide"])}</span>',
                          None: f'<span class="suave">{e(t["sin_dato"])}</span>'}[r.get("coincide")]
                nota = f'<br><span class="suave">{e(r["nota"])}</span>' if r.get("nota") else ""
                ubic = f'<br><span class="suave">{e(r["ubicacion"])}</span>' if r.get("ubicacion") else ""
                declarado = r["declarado"] if r.get("declarado") is not None else "—"
                h.append(f'<tr><th>{e(r["id"])}</th><td data-l="{e(t["formula"])}"><code>{e(r["formula"])}</code>{ubic}</td>'
                         f'<td data-l="{e(t["valores"])}">{e(decimal(r["valores"], idioma))}</td>'
                         f'<td class="n" data-l="{e(t["resultado"])}">{e(decimal(r["resultado_texto"], idioma))}</td>'
                         f'<td class="n" data-l="{e(t["trabajo"])}">{e(declarado)}</td>'
                         f'<td data-l="{e(t["estado"])}">{estado}{nota}</td></tr>')
            h.append("</tbody>\n</table></div>")
        for clave in ("estructura", "referencias", "numeros"):
            if comp.get(clave):
                h.append(f'<h3>{e(t[clave])}</h3>' + _avisos_script(comp[clave], t))
    h.append(f'<footer>{e(t["pie"])}</footer>\n</main>\n<script>{JS}</script>\n</body>\n</html>\n')
    return "\n".join(h)


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="Genera el informe HTML de una corrección.")
    p.add_argument("correccion")
    p.add_argument("salida")
    p.add_argument("--paleta", default="neutra")
    a = p.parse_args(argv[1:])
    corr = json.loads(Path(a.correccion).read_text(encoding="utf-8"))
    errores, avisos = validar(corr)
    if errores or avisos:
        print(informe_validacion(errores, avisos))
    if errores:
        print("No se genera el HTML: corrige los errores del JSON.", file=sys.stderr)
        return 1
    Path(a.salida).write_text(generar(corr, a.paleta), encoding="utf-8", newline="\n")
    print(f"{a.salida}: {len(corr.get('comentarios', []))} comentarios")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
