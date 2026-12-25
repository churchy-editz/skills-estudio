#!/usr/bin/env python3
"""Genera los portables de cada skill para chats sin soporte de skills.

Uso:
    python tools/generar_portables.py              # regenera los portables
    python tools/generar_portables.py --comprobar  # código 1 si alguno está desactualizado

Dos archivos por skill, en skills/<skill>/:

- prompt-portable.md: une SKILL.md, references/ y assets/ en un texto
  autocontenido. Las rutas a references/ y assets/ pasan a apuntar a su anexo,
  y se añade una sección con las comprobaciones de cada script hechas a mano.
  Se sube como archivo de conocimiento de un GPT, un Gem o un proyecto.
- prompt-portable-lite.md (máx. 7.500 caracteres): lo esencial para el campo
  de instrucciones (flujo, reglas duras, formato de salida y comprobaciones
  principales), que remite al portable completo adjunto. Su texto se escribe a
  mano en tools/lite/<skill>.md; la primera línea guarda la huella del SKILL.md
  con el que se revisó. Si el SKILL.md cambia, --comprobar falla hasta que se
  revise el lite y se actualice la huella.

No se editan a mano: se regeneran con este script cada vez que cambia la skill.
Solo librería estándar.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NOMBRE = "prompt-portable.md"
NOMBRE_LITE = "prompt-portable-lite.md"
LIMITE_LITE = 7500
LITE = Path(__file__).resolve().parent / "lite"
EXT_ASSETS = {".html": "html", ".css": "css", ".js": "javascript", ".md": "markdown", ".txt": "text"}

# Comprobaciones que hace cada script, para aplicarlas a mano cuando no se puede
# ejecutar código. Una entrada por skill; si una skill nueva no tiene, se usa GENERICO.
MANUAL = {
    "corrector-trabajos": """\
Los scripts extraen el texto, revisan estructura, referencias y cifras, recalculan los cálculos de laboratorio, validan la corrección y generan el HTML y el DOCX comentado. Sin código:

- **Cálculos (regla dura):** rehaz a mano cada cálculo con su fórmula del anexo `esquema.md` (C1·V1 = C2·V2; M = masa / (PM · V); pH = pKa + log([A⁻]/[HA]); A = ε·l·c; recta por mínimos cuadrados con m = Sxy/Sxx, b = ȳ − m·x̄ y R² = 1 − SSres/SStot). Escribe en el comentario la fórmula, los datos y el resultado. Si no puedes hacer la cuenta con seguridad (una regresión larga, por ejemplo), no afirmes que está mal: escribe «no he podido recalcularlo; compruébalo con…».
- **Estructura:** compara los títulos con las secciones esperadas del tipo (anexo `criterios.md`). Lista las figuras y tablas, comprueba que la numeración no salta y busca en el texto «Figura n» o «Tabla n» para cada una. Repasa cada objetivo y busca dónde se evalúa.
- **Referencias:** haz dos listas, las citas del texto y las entradas de la bibliografía, y crúzalas en los dos sentidos (autor y año).
- **Cifras y unidades:** compara cada cifra que el texto toma de una tabla o figura, en especial R², pendientes y concentraciones. Busca unidades sin espacio, «ºC», «mins», «ul», «ml» mezclado con «mL» y decimales distintos en una misma columna.
- **Validación:** cada cita literal y comprobada en el trabajo; ningún ejemplo de más de 2 frases; pesos que suman 100 y nota global igual a la media ponderada; como mucho 2 comentarios que empiecen igual; ninguna fórmula prohibida del anexo `tono.md`.
- **Formato de entrega:** sin archivos, la corrección va en Markdown, con estas partes:
  - nota orientativa y tabla de criterios;
  - los 3 cambios con más impacto;
  - los puntos fuertes;
  - los comentarios agrupados por gravedad, cada uno con cita, ubicación, qué falla, por qué importa, cómo arreglarlo y criterio.

  Sin la posibilidad de escribir en el DOCX, cada comentario lleva su cita literal para que el alumno lo localice con Buscar.""",

    "tutor-explicativo": """\
`scripts/progreso.py` guarda el progreso de la sesión y genera el resumen HTML. Sin código:

- **Progreso en el chat:** al mostrar el mapa del tema, numera los conceptos. Cuando cambie el estado de uno, vuelve a mostrar el mapa en una línea por concepto: «1. Velocidad inicial: comprobado · 2. Saturación: falla (no ve por qué se aplana) · 3. Vmax: sin ver». Estados: sin ver, explicado, comprobado (solo con una respuesta correcta y razonada) y falla, con el motivo.
- **Malentendidos:** anótalos en el mismo mapa («Km: cree que depende de la cantidad de enzima; resuelto»).
- **Retomar otro día:** si el usuario vuelve y pega el último mapa, empieza por lo que falla y después por el primer concepto sin comprobar. Si no lo tiene, pregúntale hasta dónde llegasteis y haz una pregunta rápida de lo último que dio por sabido.
- **Resumen final:** en lugar del HTML, en el chat:
  - lo que domina;
  - qué repasar, con el motivo;
  - los malentendidos detectados;
  - por dónde seguir.
- **Código:** si no puedes ejecutar un programa, no inventes su salida. Di que es la salida esperada o pide al usuario que lo ejecute y te diga qué sale.""",

    "creador-apuntes": """\
`scripts/revisar_apuntes.py` revisa los apuntes, `scripts/html_a_docx.py` convierte el HTML en Word, `scripts/etiquetar_tablas.py` añade `data-l` a las celdas y `scripts/insertar_diagramas.py` incrusta el motor de los diagramas. Sin código:

- **Sin ejecutar código:** entrega solo el HTML, partiendo de la plantilla del anexo `assets/plantilla-base.html`, y di que se abre con Word y se guarda como .docx con "Guardar como".
- **Sin poder crear archivos:** entrega Markdown con la misma estructura. Cada caja va como cita que empieza por su etiqueta en negrita (`> **Ojo.** …`).
- **Extensión:** cuenta a mano las palabras de los apuntes, sin la leyenda ni las etiquetas, y compáralas con el objetivo (±15 %).
- **Cajas:** como mucho 3-4 por cada ~500 palabras, y todas con su etiqueta de texto.
- **Tono:** repasa la lista de prohibiciones del anexo `tono.md` frase a frase.
- **Procedencia:** recorre una a una las cajas Ejemplo, las hojas de solución y los ejercicios de "Practica tú" (enunciado y solución). Cada uno lleva su etiqueta, y "Solución oficial" dice de qué examen o de quién es. Si no puedes señalar en el material de dónde sale, es "Propuesta".
- **Practica tú:** de 2 a 4 ejercicios, con la solución en un `<details>` cerrado y `section.soluciones` vacía al final. En Markdown, las soluciones van al final, bajo el título "Soluciones".
- **Qué pide el examen:** si el usuario no ha dado exámenes ni ha dicho cómo son, no puede estar.
- **Tabla bien/mal:** columnas Regla, Bien y Mal, sin celdas vacías.
- **Diagramas:** copia el anexo `assets/diagramas.js` dentro de `<script id="diagramas">…</script>`, antes de `</body>`. Comprueba que el JSON es válido, que cada `de` y `a` existe, que no hay dos nodos en la misma casilla y que la versión en texto nombra todos los nodos. En Markdown, solo la versión en texto.
- **Examen de problemas:** rehaz a mano dos veces cada cálculo de los ejemplos y las soluciones. Sin el script de gráficas, deja la tabla de datos de cada gráfica.
- **Tablas en el móvil:** sin `etiquetar_tablas.py`, escribe en cada `<td>` el atributo `data-l` con el texto de la cabecera de su columna.""",

    "creador-tests": """\
`scripts/validar.py` comprueba el test; `generar_html.py` y `exportar.py` producen los archivos. Sin código:

- **Entrega, siempre el HTML interactivo (sección 8):** la plantilla `plantilla-test.html` no va dentro de este portable por tamaño; se sube aparte, como segundo archivo de conocimiento. Léela y cambia la cadena exacta `/*DATOS*/` (aparece una sola vez) por el JSON del test, con cada `<` escrito como `\\u003c`, sin tocar nada más. Entrégalo como archivo `.html`; si la interfaz no permite archivos, como bloque de código HTML o en Canvas. Di en una línea que el Word del test (preguntas y, aparte, soluciones) se descarga con el botón "Descargar test en Word" del propio HTML. Solo si la plantilla no está entre tus archivos o no hay forma de entregar el HTML, avisa en una línea de que este chat no permite generar el test interactivo y entrega el test en Markdown con las soluciones al final. En texto también, si el usuario lo pide expresamente.
- **Exportaciones:** los formatos GIFT, CSV de Kahoot, etc. solo se escriben a mano si el usuario los pide.
- **Errores, que hay que corregir siempre:** cada pregunta tiene `id` único, `tipo`, `nivel_cognitivo`, `enunciado`, `explicacion`, `dificultad` (1-3) y `seccion`; las de opción múltiple y casos, 4 opciones distintas y `correcta` entre 0 y 3; las de huecos, exactamente un `___`; ninguna opción es "todas/ninguna de las anteriores".
- **Variedad (límites de la tabla del anexo `variedad.md`):**
  - como mucho 2 enunciados con las mismas 3 primeras palabras;
  - la correcta es la opción más larga en el 30 % de las preguntas o menos, y en cada pregunta la opción más larga mide como mucho el doble que la más corta;
  - ninguna letra es la correcta en más del 35 % de las preguntas y no hay rachas de 3 iguales; con 8 o más preguntas de opciones, las cuatro letras tampoco pueden salir exactamente las mismas veces;
  - en verdadero/falso, entre el 40 y el 60 % son verdaderas;
  - ningún nivel cognitivo ni ninguna técnica de distractor pasa del 40 %;
  - negativas, como mucho el 10 %, con "NO" en mayúsculas;
  - "siempre/nunca/todos/ninguno" no aparecen solo en los distractores;
  - ninguna palabra del enunciado se repite solo en la correcta, y ningún enunciado termina en artículo;
  - como mucho 2 explicaciones empiezan con las mismas 3 palabras;
  - todas las secciones tienen al menos una pregunta.
- Cuenta cada límite sobre el test completo antes de entregarlo e indica en la entrega si queda alguno sin cumplir y por qué.""",

    "reescritor-estilo": """\
`scripts/analizar.py` mide naturalidad y fidelidad; `scripts/docx_io.py` lee y escribe Word. Sin código, compara el original con la reescritura así:

- **Fidelidad (errores, se corrigen siempre):** cada cifra, fecha, nombre propio, cita entre comillas y referencia (Autor, año) del original aparece igual en la reescritura. Repásalo elemento por elemento, no de memoria.
- **Muletillas y tópicos:** ninguna frase de las listas del anexo `patrones-ia.md` (secciones de muletillas, frases hechas y cierres).
- **Cierre:** el último párrafo no resume lo anterior ni termina apelando a los expertos, al futuro o a "un equilibrio".
- **Ritmo:** con 5 frases o más, las longitudes tienen que variar de verdad. Debe haber frases de menos de 8 palabras y alguna de más de 25, y no todas en la franja de 15-25.
- **Arranques:** como mucho 2 frases, y 2 párrafos, empiezan por la misma palabra (o por el mismo artículo + palabra).
- **Conectores:** ninguno de la lista de conectores aparece más de 2 veces por cada 300 palabras.
- **Tríadas:** como mucho 1 enumeración de exactamente tres elementos por cada 200 palabras.
- **Párrafos:** de longitudes claramente distintas, y como mucho la mitad acaba en frase-resumen.
- **Puntuación:** como mucho 1 guion largo y 1 exclamación por cada 100 palabras.
- **Word:** sin código, devuelve el texto con los títulos marcados (`#`, `##`) para pegarlo en el documento original.
- En la entrega, una línea con el resultado de esta revisión ("Fidelidad: OK; queda una tríada, que es la enumeración real de la norma").""",
}

# Assets que no se anexan: solo los usan los scripts, así que en un chat sin código no sirven
# (y algunos, como la plantilla del test, ocupan más que todo lo demás).
SIN_ANEXO = {"creador-tests": {"plantilla-test.html"}}

GENERICO = "Esta skill usa scripts. Si no puedes ejecutar código, aplica a mano las comprobaciones que describe cada sección."


def leer_frontmatter(texto: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return {}, texto
    campos, clave = {}, None
    for linea in m.group(1).splitlines():
        cab = re.match(r"^([\w-]+):\s*(.*)$", linea)
        if cab:
            clave, valor = cab.group(1), cab.group(2).strip()
            campos[clave] = "" if valor in (">-", ">", "|", "|-") else valor
        elif clave and linea.startswith(" "):
            campos[clave] = (campos[clave] + " " + linea.strip()).strip()
    return campos, texto[m.end():]


def bajar_titulos(texto: str) -> str:
    """Baja un nivel los títulos Markdown (fuera de bloques de código)."""
    salida, en_codigo = [], False
    for linea in texto.splitlines():
        if linea.lstrip().startswith("```"):
            en_codigo = not en_codigo
        if not en_codigo and re.match(r"^#{1,5} ", linea):
            linea = "#" + linea
        salida.append(linea)
    return "\n".join(salida)


def apuntar_a_anexos(texto: str) -> str:
    texto = re.sub(r"`(references|assets)/([\w./-]+)`", r"el anexo `\2`", texto)
    return re.sub(r"(?<![`\w/])(references|assets)/([\w-]+\.\w+)", r"el anexo `\2`", texto)


def generar(skill: Path) -> str:
    campos, cuerpo = leer_frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
    nombre = campos.get("name", skill.name)
    # La sección «Ejemplos» remite a examples/, que no viaja con el portable.
    cuerpo = re.sub(r"\n## Ejemplos?\b.*?(?=\n## |\Z)", "\n", cuerpo, flags=re.S)
    partes = [
        f"# {nombre} (versión portable)",
        "",
        "<!-- Generado por tools/generar_portables.py a partir de SKILL.md, references/ y assets/. "
        "No lo edites a mano: regenéralo. -->",
        "",
        "Estas son las instrucciones completas de la skill, en un solo texto para usarlas en un chat "
        "sin soporte de skills (un GPT, un Gem o un proyecto). Donde se habla de scripts (`scripts/…`): "
        "si puedes ejecutar código pero no tienes los scripts, o no puedes ejecutar código, aplica a mano "
        "las comprobaciones de la sección «Si no puedes ejecutar código», al final de las instrucciones. "
        "Los archivos de referencia van como anexos al final.",
        "",
        f"**Cuándo usarla:** {campos.get('description', '')}",
        "",
        *([f"**Requisitos:** {campos['compatibility']}", ""] if campos.get("compatibility") else []),
        apuntar_a_anexos(bajar_titulos(cuerpo.strip())),
        "",
        "## Si no puedes ejecutar código",
        "",
        MANUAL.get(nombre, GENERICO),
    ]
    for carpeta in ("references", "assets"):
        directorio = skill / carpeta
        if not directorio.is_dir():
            continue
        for f in sorted(directorio.iterdir()):
            if not f.is_file() or f.suffix.lower() not in EXT_ASSETS or f.name in SIN_ANEXO.get(nombre, ()):
                continue
            contenido = f.read_text(encoding="utf-8").strip()
            partes += ["", "---", "", f"## Anexo: `{f.name}`", ""]
            if f.suffix.lower() == ".md":
                partes.append(apuntar_a_anexos(bajar_titulos(bajar_titulos(contenido))))
            else:
                valla = "````" if "```" in contenido else "```"
                partes += [f"{valla}{EXT_ASSETS[f.suffix.lower()]}", contenido, valla]
    return "\n".join(partes).rstrip() + "\n"


def huella(skill: Path) -> str:
    """SHA-256 abreviado del SKILL.md, con finales de línea normalizados."""
    return hashlib.sha256((skill / "SKILL.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]


def leer_lite(skill: Path) -> tuple[str | None, str]:
    """Devuelve (huella revisada, texto) de tools/lite/<skill>.md."""
    ruta = LITE / f"{skill.name}.md"
    if not ruta.is_file():
        raise FileNotFoundError(f"falta tools/lite/{skill.name}.md con el texto del portable lite")
    texto = ruta.read_text(encoding="utf-8")
    m = re.match(r"<!-- huella-skill: (\w+) -->\n", texto)
    return (m.group(1) if m else None), texto[m.end():].strip() if m else texto.strip()


def generar_lite(skill: Path) -> str:
    campos, _ = leer_frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
    nombre = campos.get("name", skill.name)
    _, cuerpo = leer_lite(skill)
    partes = [
        f"# {nombre} (instrucciones esenciales)",
        "",
        "<!-- Generado por tools/generar_portables.py a partir de tools/lite/. No lo edites a mano. -->",
        "",
        "Versión corta de la skill, para el campo de instrucciones. Las reglas completas, las listas y "
        f"las plantillas están en el archivo adjunto `{NOMBRE}`: consúltalo siempre que una regla de aquí "
        "remita a él o necesites un detalle que aquí no aparece. Si este texto y el adjunto discrepan, manda el adjunto.",
        "",
        f"**Cuándo usarla:** {campos.get('description', '')}",
        "",
        *([f"**Requisitos:** {campos['compatibility']}", ""] if campos.get("compatibility") else []),
        cuerpo,
    ]
    return "\n".join(partes).rstrip() + "\n"


def problemas_lite(skill: Path) -> list[str]:
    revisada, _ = leer_lite(skill)
    problemas = []
    if revisada != huella(skill):
        problemas.append(f"{skill.name}: el SKILL.md ha cambiado desde que se revisó el lite "
                         f"(huella {revisada} → {huella(skill)}). Revisa tools/lite/{skill.name}.md "
                         "y actualiza su primera línea.")
    largo = len(generar_lite(skill))
    if largo > LIMITE_LITE:
        problemas.append(f"{skill.name}: el portable lite tiene {largo} caracteres (máx. {LIMITE_LITE}).")
    return problemas


def skills() -> list[Path]:
    return sorted(d for d in (RAIZ / "skills").iterdir() if d.is_dir() and (d / "SKILL.md").is_file())


def escribir(destino: Path, texto: str) -> None:
    destino.write_text(texto, encoding="utf-8", newline="\n")
    print(f"{destino.relative_to(RAIZ).as_posix()}: {len(texto):,} caracteres".replace(",", "."))


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    comprobar = "--comprobar" in argv[1:]
    desfasados, avisos = [], []
    for skill in skills():
        avisos += problemas_lite(skill)
        for nombre, nuevo in ((NOMBRE, generar(skill)), (NOMBRE_LITE, generar_lite(skill))):
            destino = skill / nombre
            if comprobar:
                actual = destino.read_text(encoding="utf-8") if destino.is_file() else None
                if actual != nuevo:
                    desfasados.append(f"{skill.name}/{nombre}")
            else:
                escribir(destino, nuevo)
    for a in avisos:
        print(f"Revisar: {a}")
    if comprobar:
        if desfasados:
            print("Portables desactualizados: " + ", ".join(desfasados))
            print("Regenéralos con: python tools/generar_portables.py")
        if desfasados or avisos:
            return 1
        print(f"Portables al día: {len(skills())} skills (completo y lite).")
    return 1 if avisos else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
