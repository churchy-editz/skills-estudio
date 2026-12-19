"""Genera skills/creador-tests/references/claves.md: tablas de claves ya equilibradas.

Sin ejecución de código, el modelo coloca las correctas donde le sale por inercia (casi
siempre A, B, C). Con estas tablas no decide las claves: elige una y redacta cada pregunta
para que encaje con la suya.

Cada tabla se valida con las mismas reglas de scripts/validar.py (errores de reparto y
avisos de posición, combinaciones y estrategia ciega), y también cada recorte desde el
final hasta la longitud anterior de la lista, porque la skill manda recortar la siguiente
más larga cuando no está el número exacto. Semilla fija: el resultado es reproducible.

Uso:
    python tools/generar_claves.py           # escribe claves.md
    python tools/generar_claves.py --check   # falla si claves.md no está al día
"""
from __future__ import annotations

import importlib.util
import random
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "creador-tests"
SALIDA = SKILL / "references" / "claves.md"
SEMILLA = 20261219
RANGOS = ("1", "1-2", "1-3")
TAMANOS = (10, 12, 15, 20, 24, 30, 40)
TABLAS = 3
MINIMO_RECORTE = 5
LETRAS = "ABCD"
CATEGORIAS = {"posicion", "multirrespuesta", "estrategia_ciega"}


def cargar_validar():
    spec = importlib.util.spec_from_file_location("validar", SKILL / "scripts" / "validar.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


validar = cargar_validar()


def test_sintetico(rango: str, claves: list[list[int]]) -> dict:
    """Un test mínimo con esas claves, para pasarlo por validar.py."""
    multi = rango != "1"
    meta = {"titulo": "Claves", "asignatura": "x", "nivel": "universidad", "penalizacion": "ninguna",
            "fuente": "x", "secciones": ["S"]}
    if multi:
        meta |= {"correctas_por_pregunta": rango, "puntuacion_multirrespuesta": "todo_o_nada"}
    preguntas = []
    for i, c in enumerate(claves, 1):
        preguntas.append({
            "id": f"p{i:02d}", "tipo": "multirrespuesta" if multi else "multiple",
            "nivel_cognitivo": "recordar", "tecnica_distractor": [None if j in c else ["concepto_vecino", "dato_parcial", "generalizacion"][j % 3]
                                   for j in range(4)],
            "enunciado": f"Sobre el apartado {i}:",
            "opciones": [f"Opción {l} de la pregunta {i}" for l in LETRAS],
            "correcta": sorted(c) if multi else c[0],
            "explicacion": f"Explicación {i}.", "dificultad": 1, "seccion": "S",
        })
    return {"meta": meta, "preguntas": preguntas}


def problemas(rango: str, claves: list[list[int]]) -> list[str]:
    """Errores y avisos de validar.py sobre el reparto, más las reglas propias de las tablas."""
    datos = test_sintetico(rango, claves)
    salida = list(validar.errores_reparto(datos))
    avisos = validar.avisos_patron(datos)
    salida += [a for cat in CATEGORIAS for a in avisos.get(cat, [])]
    if any(len(c) == 4 or not c for c in claves):
        salida.append("una pregunta con las 4 correctas o sin ninguna")
    # Ninguna letra es siempre distractor ni siempre correcta.
    for i, letra in enumerate(LETRAS):
        veces = sum(i in c for c in claves)
        if len(claves) >= 8 and (veces == 0 or veces == len(claves)):
            salida.append(f"la {letra} es siempre {'correcta' if veces else 'distractor'}")
    return salida


def valida(rango: str, claves: list[list[int]], desde: int) -> bool:
    """La tabla entera pasa todo; cada recorte, todo salvo el aviso de reparto perfectamente uniforme
    (con 8 preguntas de una correcta, sin ninguna letra por encima de 2, sería inevitable)."""
    if problemas(rango, claves):
        return False
    return all(not [x for x in problemas(rango, claves[:n]) if "uniforme" not in x]
               for n in range(max(desde, MINIMO_RECORTE), len(claves)))


def candidata(rango: str, n: int, rng: random.Random) -> list[list[int]]:
    if rango == "1":
        return [[rng.randrange(4)] for _ in range(n)]
    a, b = map(int, rango.split("-"))
    # Número de correctas repartido casi a partes iguales y barajado.
    ks = [a + i % (b - a + 1) for i in range(n)]
    rng.shuffle(ks)
    return [sorted(rng.sample(range(4), k)) for k in ks]


def generar_tabla(rango: str, n: int, desde: int, rng: random.Random, ya: list) -> list[list[int]]:
    for _ in range(200000):
        claves = candidata(rango, n, rng)
        if claves not in ya and valida(rango, claves, desde):
            return claves
    raise RuntimeError(f"no se encontro tabla para {rango} con {n} preguntas")


def formato(claves: list[list[int]]) -> str:
    return " · ".join(f"{i}: {','.join(LETRAS[j] for j in c)}" for i, c in enumerate(claves, 1))


TITULOS = {"1": "Una correcta (opción múltiple y casos)",
           "1-2": "Varias correctas, \"1-2\"", "1-3": "Varias correctas, \"1-3\""}


def generar() -> str:
    rng = random.Random(SEMILLA)
    lineas = [
        "# Tablas de claves",
        "",
        "<!-- Generado por tools/generar_claves.py (semilla fija). No lo edites a mano. -->",
        "",
        "Las claves (qué letras son correctas en cada pregunta) no las decide quien redacta: se copian de aquí. "
        "Cada tabla ya cumple las reglas de reparto de `validar.py`, también recortada desde el final hasta el "
        "tamaño anterior de la lista.",
        "",
        "Cómo se usa:",
        "1. Elegir la sección del rango pedido y la tabla del número de preguntas. Si no está ese número, la "
        "siguiente más larga, recortada desde el final (con 18 preguntas: la de 20, preguntas 1-18). Con más "
        "de 40, una de 40 y, a continuación, otra de 40 recortada.",
        "2. Elegir una de las tres tablas (para un segundo test del mismo material, otra distinta).",
        "3. Redactar cada pregunta para su clave: las opciones correctas van en esas letras y las demás son "
        "distractores. Prohibido cambiar una clave \"para que quede mejor\": se cambia la pregunta.",
        "4. En un test de tipo mezcla, la tabla \"1\" vale para las preguntas de opción múltiple y casos, en "
        "su orden, saltando las de otros tipos.",
        "",
    ]
    for rango in RANGOS:
        lineas += [f"## {TITULOS[rango]}", ""]
        anterior = MINIMO_RECORTE
        for n in TAMANOS:
            lineas += [f"### {rango} · {n} preguntas", ""]
            ya: list = []
            for t in range(1, TABLAS + 1):
                claves = generar_tabla(rango, n, anterior + 1 if anterior > MINIMO_RECORTE else MINIMO_RECORTE, rng, ya)
                ya.append(claves)
                lineas += [f"- Tabla {t}: {formato(claves)}"]
            lineas.append("")
            anterior = n
    return "\n".join(lineas).rstrip() + "\n"


def leer_tablas(texto: str) -> list[tuple[str, int, list[list[int]]]]:
    """(rango, n, claves) de cada tabla de claves.md; lo usan los tests."""
    tablas, rango, n = [], None, None
    for linea in texto.splitlines():
        if linea.startswith("### "):
            r, resto = linea[4:].split(" · ")
            rango, n = r, int(resto.split()[0])
        elif linea.startswith("- Tabla ") and rango:
            cuerpo = linea.split(": ", 1)[1]
            claves = [[LETRAS.index(l) for l in item.split(": ")[1].split(",")] for item in cuerpo.split(" · ")]
            tablas.append((rango, n, claves))
    return tablas


def main(argv: list[str]) -> int:
    texto = generar()
    if "--check" in argv:
        if SALIDA.read_text(encoding="utf-8") != texto:
            print("claves.md no está al día: ejecuta python tools/generar_claves.py", file=sys.stderr)
            return 1
        print("claves.md al día.")
        return 0
    SALIDA.write_text(texto, encoding="utf-8", newline="\n")
    print(f"Escrito {SALIDA.relative_to(REPO)} ({len(leer_tablas(texto))} tablas).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
