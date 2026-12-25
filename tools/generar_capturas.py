#!/usr/bin/env python3
"""Genera las capturas del README en docs/img/ con Chrome (o Edge) headless.

Uso:
    python tools/generar_capturas.py [--chrome RUTA]

Capturas (PNG optimizado con Pillow si está instalado, máx. 300 KB):
  apuntes-hemostasia.png, apuntes-transicion.png  parte superior de los dos HTML
  apuntes-biblioteca.png  el caso con su diagrama de componentes
  apuntes-cinematica.png  un ejercicio del formato examen de problemas, con el índice fijo
  test-pregunta.png    una pregunta respondida, con la explicación visible
  test-resultado.png   la pantalla final con nota y desglose por sección
  test-varias.png      una pregunta de varias correctas comprobada (acertada, olvidada e incorrecta)
  test-huecos.png      un texto con varios huecos y banco de palabras, comprobado
  test-corta.png       una respuesta corta con la respuesta modelo y la autoevaluación
  reescritor-antes-despues.png  email original marcado ⟦ ⟧ frente a la reescritura
  corrector-informe.png  parte superior del informe HTML de corrector-trabajos
  corrector-word.png     página 2 del DOCX comentado, tal como la muestra Word
  tutor-resumen.png      resumen HTML de la sesión de ejemplo de tutor-explicativo

La captura de Word necesita Windows con Microsoft Word y pypdfium2
(pip install pypdfium2): Word exporta el DOCX a PDF con los globos de los
comentarios y pypdfium2 lo convierte en imagen. Si falta alguno, esa captura se
salta y se avisa; las demás se generan igual.

Los apuntes, el test, el informe del corrector y el resumen del tutor se capturan
como en un móvil grande (720-760 px de ancho, a doble resolución) para que el texto se
lea en el README. Su cabecera va a todo el ancho: al test solo se le recorta el fondo
que sobra por abajo y los demás van sin recortar. La comparación del reescritor va a 1200 px porque son dos columnas.

El test se captura desde una copia temporal: se fija la semilla del barajado
(siempre salen las mismas preguntas) y un script responde por el usuario.
No modifica ningún archivo de las skills.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "docs" / "img"
ESTRECHO, ANCHO = 720, 1200  # px CSS
MARGEN = 14  # px CSS que se dejan alrededor del contenido al recortar
MAX_BYTES = 300 * 1024

CANDIDATOS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

# Las transiciones CSS no avanzan en el tiempo virtual de Chrome headless (la barra de progreso
# saldría vacía): en la copia que se captura se quitan.
SEMILLA = """<style>*, *::before, *::after { transition: none !important; }</style>
<script>
(function () {  /* barajado reproducible para las capturas */
  var s = 7;
  Math.random = function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
})();
</script>"""

# Responde por el usuario. Modo "pregunta": acierta hasta llegar a una pregunta
# de opción múltiple y la falla, para que se vean la correcta y la explicación.
# Modo "resultado": responde todo con un patrón fijo de aciertos, fallos y blancos.
CONDUCTOR = """<script>
(function () {
  var datos = JSON.parse(document.getElementById("datos-test").textContent);
  var modo = location.hash.slice(1);
  function limpio(t) { return String(t).replace(/_{3,}/g, "").replace(/\\s+/g, " ").trim(); }
  function actual() {
    var e = limpio(document.getElementById("enunciado").textContent);
    return datos.preguntas.filter(function (p) { return limpio(p.enunciado) === e; })[0];
  }
  function responder(p, bien) {
    if (p.tipo === "huecos") {
      document.getElementById("campo-hueco").value = bien ? p.correcta[0] : "no lo sé";
      document.getElementById("btn-comprobar").click();
      return;
    }
    var correcta = p.tipo === "vf" ? (p.correcta ? "Verdadero" : "Falso") : p.opciones[p.correcta];
    var botones = document.querySelectorAll("#respuestas .opcion");
    for (var i = 0; i < botones.length; i++) {
      var t = botones[i].querySelector(".texto").textContent;
      if ((t === correcta) === bien) { botones[i].click(); return; }
    }
  }
  var n = datos.preguntas.length;
  for (var i = 0; i < n; i++) {
    var p = actual();
    if (modo === "pregunta") {
      if (p.tipo === "multiple" && i > 0) { responder(p, false); break; }
      responder(p, true);
    } else {
      if (i % 5 === 2) document.getElementById("btn-blanco").click();
      else responder(p, i % 4 !== 3);
    }
    document.getElementById("btn-siguiente").click();
  }
  if (document.activeElement) document.activeElement.blur();
  window.scrollTo(0, 0);
})();
</script>"""

# Tipos de pregunta: responde la primera pregunta de ese tipo y deja el feedback a la vista.
#   #varias: marca una correcta y una incorrecta (se ven las tres marcas: acertada, olvidada, de más).
#   #huecos: primer hueco con el banco, segundo con una letra mal, el resto vacío.
#   #corta: escribe una respuesta parcial y marca el primer punto clave.
CONDUCTOR_TIPOS = """<script>
(function () {
  var datos = JSON.parse(document.getElementById("datos-test").textContent);
  var por = {};
  datos.preguntas.forEach(function (p) { por[p.id] = p; });
  var modo = location.hash.slice(1);
  var tipo = { varias: "multirrespuesta", huecos: "huecos_texto", corta: "respuesta_corta" }[modo];
  for (var i = 0; i < datos.preguntas.length; i++) {
    var p = por[document.getElementById("enunciado").dataset.id];
    if (p.tipo === tipo && (tipo !== "multirrespuesta" || p.correcta.length > 1)) break;
    document.getElementById("btn-blanco").click();
    document.getElementById("btn-siguiente").click();
  }
  if (tipo === "multirrespuesta") {
    var botones = document.querySelectorAll("#respuestas .opcion"), mala = false;
    for (var k = 0; k < botones.length; k++) {
      var o = p.opciones.indexOf(botones[k].querySelector(".texto").textContent);
      if (o === p.correcta[0] || (!mala && p.correcta.indexOf(o) < 0)) { if (p.correcta.indexOf(o) < 0) mala = true; botones[k].click(); }
    }
    document.getElementById("btn-comprobar").click();
  } else if (tipo === "huecos_texto") {
    var campos = document.querySelectorAll(".hueco-campo");
    campos[0].focus();
    Array.prototype.filter.call(document.querySelectorAll(".chip"), function (b) { return b.textContent === p.correcta[0][0]; })[0].click();
    campos[1].value = p.correcta[1][0].slice(0, -1) + "x";
    document.getElementById("btn-comprobar").click();
  } else {
    document.getElementById("campo-corta").value = "Porque solo estrecha el vaso un momento: sale menos sangre, pero el agujero sigue abierto.";
    document.getElementById("btn-ver").click();
    document.querySelectorAll(".autoeval .punto")[0].click();
  }
  if (document.activeElement) document.activeElement.blur();
  window.scrollTo(0, 0);
})();
</script>"""

ANTES_DESPUES = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Antes y después</title>
<style>
  body {{ margin: 0; font: 16px/1.55 "Segoe UI", system-ui, sans-serif; color: #1f2328; background: #f6f7f9; }}
  .marco {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; padding: 28px; }}
  h2 {{ font-size: 15px; letter-spacing: .04em; text-transform: uppercase; margin: 0 0 12px; color: #57606a; }}
  .caja {{ background: #fff; border: 1px solid #d0d7de; border-radius: 10px; padding: 20px 24px; }}
  p {{ margin: 0 0 12px; }}
  mark {{ background: #ffe1a8; color: #6b3a00; border-radius: 3px; padding: 0 2px; }}
  .pie {{ grid-column: 1 / -1; font-size: 14px; color: #57606a; }}
</style></head>
<body><div class="marco">
  <section><h2>Original (tics marcados)</h2><div class="caja">{antes}</div></section>
  <section><h2>Reescritura</h2><div class="caja">{despues}</div></section>
  <p class="pie">{pie}</p>
</div></body></html>"""


def buscar_navegador(explicito: str | None) -> str:
    for c in [explicito, os.environ.get("CHROME")] + CANDIDATOS:
        if c and Path(c).is_file():
            return c
    for nombre in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    sys.exit("No encuentro Chrome, Chromium ni Edge. Pásalo con --chrome RUTA o la variable CHROME.")


def capturar(navegador: str, pagina: Path, salida: Path, ancho: int, alto: int,
             escala: int = 1, ancla: str = "") -> None:
    with tempfile.TemporaryDirectory() as perfil:
        subprocess.run([
            navegador, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--force-device-scale-factor={escala}", f"--window-size={ancho},{alto}",
            "--virtual-time-budget=4000", f"--user-data-dir={perfil}",
            "--blink-settings=preferredColorScheme=1",  # modo claro aunque el sistema esté en oscuro
            f"--screenshot={salida}", pagina.resolve().as_uri() + ancla,
        ], check=True, capture_output=True, timeout=120)


WORD_A_PDF = r"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
  $doc = $word.Documents.Open($env:CAPTURA_DOCX, $false, $true)
  $word.ActiveWindow.View.ShowComments = $true
  $word.ActiveWindow.View.MarkupMode = 0  # globos en el margen
  # 17 = PDF; 7 = documento con marcas (comentarios incluidos)
  $doc.ExportAsFixedFormat($env:CAPTURA_PDF, 17, $false, 0, 0, 1, 1, 7)
  $doc.Close($false)
} finally { $word.Quit() }
"""


def capturar_word(docx: Path, salida: Path, pagina: int = 1, escala: float = 2.0, fraccion: float = 0.84) -> bool:
    """Una página del DOCX con los comentarios en globos, como en Word. False si no se puede."""
    try:
        import pypdfium2 as pdfium
    except ImportError:
        print(f"  {salida.name}: falta pypdfium2 (pip install pypdfium2); se deja la captura anterior")
        return False
    powershell = shutil.which("powershell") or shutil.which("pwsh")
    if not powershell:
        print(f"  {salida.name}: necesita Windows con Word; se deja la captura anterior")
        return False
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "comentado.pdf"
        entorno = dict(os.environ, CAPTURA_DOCX=str(docx.resolve()), CAPTURA_PDF=str(pdf))
        r = subprocess.run([powershell, "-NoProfile", "-NonInteractive", "-Command", WORD_A_PDF],
                           env=entorno, capture_output=True, timeout=180)
        if r.returncode != 0 or not pdf.is_file():
            print(f"  {salida.name}: Word no ha podido exportar el PDF; se deja la captura anterior")
            return False
        documento = pdfium.PdfDocument(str(pdf))
        imagen = documento[pagina].render(scale=escala).to_pil().convert("RGB")
        documento.close()
    # Página 2 del ejemplo de Bradford: métodos y resultados, con tres comentarios.
    imagen.crop((0, 0, imagen.width, int(imagen.height * fraccion))).save(salida)
    return True


def recortar(png: Path, escala: int, solo_abajo: bool = False) -> None:
    """Quita los márgenes del color de fondo, dejando MARGEN px alrededor del contenido. Con solo_abajo
    conserva los lados y la parte de arriba, para las páginas con cabecera a todo el ancho."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return
    with Image.open(png) as img:
        rgb = img.convert("RGB")
    fondo = Image.new("RGB", rgb.size, rgb.getpixel((0, rgb.height - 1 if solo_abajo else 0)))
    diferencia = ImageChops.difference(rgb, fondo).convert("L").point(lambda v: 255 if v > 12 else 0)
    caja = diferencia.getbbox()
    if not caja:
        return
    m = MARGEN * escala
    izq, arr, der, aba = (0, 0, rgb.width, caja[3]) if solo_abajo else caja
    rgb.crop((max(izq - m, 0), max(arr - m, 0), min(der + m, rgb.width), min(aba + m, rgb.height))).save(png)


def optimizar(png: Path) -> None:
    try:
        from PIL import Image
    except ImportError:
        print("  (sin Pillow: PNG sin optimizar; pip install pillow)")
        return
    with Image.open(png) as img:
        rgb = img.convert("RGB")
    rgb.save(png, optimize=True)
    if png.stat().st_size > MAX_BYTES:  # a 256 colores se pierden los matices pequeños (puntos de la leyenda)
        rgb.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(png, optimize=True)


def parrafos_html(texto: str, marcado: bool) -> str:
    bloques = []
    for bloque in re.split(r"\n\s*\n", texto.strip()):
        t = html.escape(bloque).replace("\n", "<br>")
        if marcado:
            t = re.sub(r"⟦(.+?)⟧", r"<mark>⟦\1⟧</mark>", t, flags=re.S)
        bloques.append(f"<p>{t}</p>")
    return "\n".join(bloques)


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chrome")
    a = ap.parse_args(argv[1:])
    navegador = buscar_navegador(a.chrome)
    DESTINO.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # Headless captura mal una página ya desplazada (y el scroll suave la deja a medias): va en un iframe.
        def marco(ejemplo: str, ancla: str, alto: int) -> Path:
            (tmp / f"{ejemplo}.html").write_text(
                (RAIZ / f"skills/creador-apuntes/examples/apuntes-{ejemplo}.html").read_text(encoding="utf-8")
                .replace("scroll-behavior: smooth", "scroll-behavior: auto"), encoding="utf-8")
            pagina = tmp / f"marco-{ejemplo}.html"
            pagina.write_text(f'<!doctype html><body style="margin:0"><iframe src="{ejemplo}.html#{ancla}" '
                              f'style="display:block;border:0;width:1000px;height:{alto}px"></iframe>', encoding="utf-8")
            return pagina

        trabajos = [
            # (página, archivo, ancho, alto, escala, ancla, recortar)
            (RAIZ / "skills/creador-apuntes/examples/apuntes-hemostasia.html", "apuntes-hemostasia.png",
             ESTRECHO, 900, 2, "", False),
            (RAIZ / "skills/creador-apuntes/examples/apuntes-transicion.html", "apuntes-transicion.png",
             ESTRECHO, 900, 2, "", False),
            (marco("cinematica", "e2", 1250), "apuntes-cinematica.png", 1000, 1250, 1, "", False),
            (marco("biblioteca", "caso", 850), "apuntes-biblioteca.png", 1000, 850, 1, "", False),
        ]

        fuente = (RAIZ / "skills/creador-tests/examples/test-hemostasia.html").read_text(encoding="utf-8")
        test = fuente.replace("<head>", "<head>\n" + SEMILLA, 1)
        cierre = test.rfind("</body>")
        test = test[:cierre] + CONDUCTOR + "\n" + test[cierre:]
        pagina_test = tmp / "test.html"
        pagina_test.write_text(test, encoding="utf-8")
        trabajos += [(pagina_test, "test-pregunta.png", ESTRECHO, 1300, 2, "#pregunta", True),
                     (pagina_test, "test-resultado.png", ESTRECHO, 1650, 2, "#resultado", True)]
        for ejemplo, nombre, ancla, alto in [("test-multiple", "test-varias.png", "#varias", 1300),
                                             ("test-huecos", "test-huecos.png", "#huecos", 1350),
                                             ("test-respuesta-corta", "test-corta.png", "#corta", 1450)]:
            fuente = (RAIZ / f"skills/creador-tests/examples/{ejemplo}.html").read_text(encoding="utf-8")
            pagina = fuente.replace("<head>", "<head>\n" + SEMILLA, 1)
            cierre = pagina.rfind("</body>")
            destino = tmp / f"{ejemplo}.html"
            destino.write_text(pagina[:cierre] + CONDUCTOR_TIPOS + "\n" + pagina[cierre:], encoding="utf-8")
            trabajos.append((destino, nombre, ESTRECHO, alto, 2, ancla, True))

        ej = RAIZ / "skills/reescritor-estilo/examples"
        informe = (ej / "email-informe.txt").read_text(encoding="utf-8")
        nat = re.search(r"Naturalidad: ([\d,]+)/10 \(original: ([\d,]+)/10\)", informe)
        fid = re.search(r"^FIDELIDAD: (.+)$", informe, re.M)
        pie = " · ".join(x for x in (
            "Informe de analizar.py",
            f"naturalidad {nat.group(2)} → {nat.group(1)} sobre 10" if nat else "",
            f"fidelidad {fid.group(1)}" if fid else "") if x)
        comparacion = tmp / "antes-despues.html"
        comparacion.write_text(ANTES_DESPUES.format(
            antes=parrafos_html((ej / "email-original-marcado.md").read_text(encoding="utf-8"), True),
            despues=parrafos_html((ej / "email-reescrito.md").read_text(encoding="utf-8"), False),
            pie=html.escape(pie)), encoding="utf-8")
        trabajos.append((comparacion, "reescritor-antes-despues.png", ANCHO, 680, 1, "", False))
        trabajos.append((RAIZ / "skills/corrector-trabajos/examples/correccion-informe-bradford.html",
                         "corrector-informe.png", 760, 1080, 2, "", False))
        trabajos.append((RAIZ / "skills/tutor-explicativo/examples/resumen-cinetica-enzimatica.html",
                         "tutor-resumen.png", ESTRECHO, 960, 2, "", False))

        for pagina, nombre, ancho, alto, escala, ancla, recorte in trabajos:
            salida = DESTINO / nombre
            capturar(navegador, pagina, salida, ancho, alto, escala, ancla)
            if recorte:
                recortar(salida, escala, solo_abajo=True)
            optimizar(salida)
            kb = salida.stat().st_size / 1024
            aviso = "" if salida.stat().st_size <= MAX_BYTES else "  ← más de 300 KB"
            print(f"{salida.relative_to(RAIZ).as_posix()}: {kb:.0f} KB{aviso}")

        salida = DESTINO / "corrector-word.png"
        if capturar_word(RAIZ / "skills/corrector-trabajos/examples/informe-bradford-corregido.docx", salida):
            recortar(salida, 2)
            optimizar(salida)
            kb = salida.stat().st_size / 1024
            aviso = "" if salida.stat().st_size <= MAX_BYTES else "  ← más de 300 KB"
            print(f"{salida.relative_to(RAIZ).as_posix()}: {kb:.0f} KB{aviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
