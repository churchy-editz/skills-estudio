#!/usr/bin/env python3
"""Valida un test de creador-tests: esquema y patrones de repetición.

Uso:
    python validar.py test-<tema>.json

Solo librería estándar. Códigos de salida:
    0  sin errores ni avisos
    1  hay errores (esquema, respuestas, opciones prohibidas)
    2  sin errores, pero con avisos de patrón (también hay que corregirlos)

El esquema está en references/esquema.md y los umbrales en references/variedad.md.
Con preguntas de varias correctas (tipo "multirrespuesta"), el reparto del número de
correctas, de las letras y de las combinaciones es ERROR, no aviso: un reparto así se
aprueba respondiendo a ciegas.
"""
from __future__ import annotations

import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

TIPOS = {"multiple", "multirrespuesta", "vf", "huecos", "huecos_texto", "caso", "respuesta_corta"}
NIVELES = {"recordar", "comprender", "distinguir", "aplicar", "detectar_error", "ordenar"}
TECNICAS = {
    "concepto_vecino", "inversion_causa_efecto", "dato_parcial", "generalizacion",
    "error_calculo", "cifra_cercana", "orden_alterado", "intercambio", "funcion_opuesta",
}
PENALIZACIONES = {"ninguna", "1/3", "1/4"}
CON_OPCIONES = {"multiple", "caso"}          # una sola correcta
CUATRO_OPCIONES = CON_OPCIONES | {"multirrespuesta"}
PUNTUACIONES_MULTI = {"todo_o_nada", "parcial"}
RANGO_CORRECTAS = re.compile(r"^\s*([1-3])\s*-\s*([1-3])\s*$")
CON_HUECOS = {"huecos", "huecos_texto"}
CON_CONTEXTO_OPCIONAL = {"multirrespuesta", "respuesta_corta"}
HUECOS_TEXTO = (3, 6)          # huecos en un texto con varios huecos
PUNTOS_CLAVE = (2, 4)          # puntos clave en respuesta corta
MIN_PUNTO_EN_MODELO = 0.6      # parte de las palabras de un punto clave que tiene que estar en la respuesta modelo
# Palabras que no son un concepto clave: un hueco con solo esto se rellena sin saber el tema.
TRIVIALES = {
    "a", "al", "ante", "con", "de", "del", "el", "la", "las", "los", "lo", "en", "y", "o", "u", "e", "ni",
    "que", "se", "su", "sus", "un", "una", "unos", "unas", "por", "para", "pero", "sin", "sobre", "entre",
    "tras", "hasta", "desde", "es", "son", "era", "fue", "ser", "estar", "esta", "estan", "hay", "ha", "han",
    "tiene", "tienen", "muy", "mas", "menos", "tambien", "tampoco", "no", "si", "ya", "como", "cuando",
    "donde", "porque", "pues", "este", "ese", "aquel", "esto", "eso", "mismo", "misma", "otro", "otra",
    "todo", "toda", "todos", "todas", "cada", "algo", "nada", "bien", "mal", "asi", "solo", "le", "les",
    "me", "te", "nos", "mucho", "poco", "the", "a", "an", "of", "and", "or", "to", "in", "is", "are",
}
# Puntos clave que no dicen qué hay que escribir.
GENERICOS = re.compile(
    r"\b(bien explicad|explica bien|explicacion clara|claridad|claramente|correctamente|adecuad|buena redaccion"
    r"|redacta|ortografia|coheren|vocabulario|responde a la pregunta|respuesta completa|lo esencial"
    r"|el concepto|la idea principal|la idea clave|ideas? principales|un ejemplo|algun ejemplo|etc)\b"
)

PROHIBIDAS = re.compile(
    r"\b(todas|ninguna) (de )?las (anteriores|opciones|respuestas)\b"
    r"|\b(todo|nada) (de )?lo anterior\b"
    r"|\b(all|none) of the above\b"
)
ABSOLUTAS = {"siempre", "nunca", "jamas", "todos", "todas", "ninguno", "ninguna", "exclusivamente", "unicamente", "solamente"}
ARTICULOS = {"un", "una", "unos", "unas", "el", "la", "los", "las"}
HUECO = re.compile(r"_{3,}")
STOP = {
    "a", "al", "ante", "con", "de", "del", "el", "la", "las", "los", "lo", "en", "y", "o", "u",
    "e", "que", "se", "su", "sus", "un", "una", "unos", "unas", "por", "para", "es", "son",
    "como", "mas", "pero", "sin", "sobre", "entre", "tras", "le", "les", "ya", "si", "no",
    "cual", "cuales", "que", "esta", "este", "estos", "estas", "esa", "ese", "eso", "the",
    "of", "and", "to", "in", "is", "what", "which",
}

# Límites (ver references/variedad.md)
MAX_MISMO_INICIO = 2          # más de 2 preguntas con las mismas 3 palabras -> aviso
UMBRAL_SIMILITUD = 0.6        # Jaccard de palabras de contenido
MAX_CORRECTA_LARGA = 0.30
MAX_RATIO_LONGITUD = 2.0
LONGITUD_MINIMA = 8           # las opciones muy cortas cuentan como 8 caracteres
MAX_LETRA = 0.35
MIN_UNIFORME = 8         # con >= 8 preguntas de opciones, todas las letras igual = aviso
MAX_RACHA = 2
VF_MIN, VF_MAX = 0.40, 0.60
MAX_NIVEL = 0.40
MAX_TECNICA = 0.40
MAX_NEGATIVAS = 0.10
# Varias correctas (multirrespuesta)
REPARTO_K = (0.7, 1.3)        # cada número de correctas permitido: entre 0,7/m y 1,3/m (m = valores posibles; con "1-2", 35-65 %)
LETRA_MULTI = (0.15, 0.60)    # con 8-11 preguntas: cada letra correcta en el 15-60 % de las preguntas
MIN_LETRAS_MULTI = 8
# Con >= MIN_LETRAS_ESTRICTO preguntas: con "1-2", cada letra correcta en el 20-45 % de las preguntas. Con
# otro rango, los dos límites se escalan con la media esperada por letra ((a+b)/2 correctas entre 4 letras,
# 37,5 % con "1-2"): con "1-3", 26,7-60 %.
LETRA_ESTRICTO = (0.20, 0.45)
MIN_LETRAS_ESTRICTO = 12
MAX_PREDECIBLE = 0.70         # el nº de correctas no se adivina por la gramática del enunciado en más del 70 %
MIN_PREDECIBLE = 6
# Señales de "dos" en el enunciado de una multirrespuesta: número, "ambos", dos partes unidas por "y",
# o la pregunta en plural ("¿Qué enzimas…?", "¿Cuáles…?").
DOS_EN_ENUNCIADO = re.compile(r"\b(dos|ambas|ambos|sendas|sendos|doble|par de)\b|\s(y|e)\s|\bcuales\b")
# Tras "qué" en la pregunta: verbos y pronombres frecuentes, que no dicen nada del número de correctas.
NEUTRAS_TRAS_QUE = {
    "es", "son", "ocurre", "pasa", "sucede", "hace", "hay", "tiene", "le", "les", "se", "lo", "la", "me", "te",
    "nos", "falla", "sirve", "forma", "degrada", "distingue", "provoca", "produce", "explica", "significa", "indica",
    "causa", "permite", "impide", "cambia", "convierte", "regula", "determina", "caracteriza", "diferencia",
    "corresponde", "debe", "puede", "esta", "estan", "habria", "pasaria", "ocurriria", "de", "del", "a", "en",
}
MAX_COMBINACION = 0.30        # una misma combinación de correctas
MAX_CIEGA = 5.0               # nota máxima (sobre 10) respondiendo siempre lo mismo
CUANTAS_EXACTAS = re.compile(
    r"\b(las|los|sus|marca|marque|senala|senale|elige|elija|indica|indique|selecciona|seleccione)"
    r"\s+(dos|tres|2|3)\b|\b(dos|tres|2|3)\s+(respuestas|opciones|afirmaciones)\s+(correctas|verdaderas)\b"
    r"|\bhay\s+(dos|tres|2|3)\b"
)

CATEGORIAS = [
    ("inicio_enunciado", "inicio de los enunciados"),
    ("similitud", "enunciados casi idénticos"),
    ("longitud_correcta", "la correcta no es siempre la más larga"),
    ("longitud_opciones", "longitud parecida entre opciones"),
    ("posicion", "posición de la correcta"),
    ("vf_equilibrio", "equilibrio verdadero/falso"),
    ("nivel_cognitivo", "variedad de niveles cognitivos"),
    ("tecnica_distractor", "variedad de técnicas de distractor"),
    ("negativas", "preguntas negativas"),
    ("absolutas", "palabras absolutas"),
    ("literal", "palabra del enunciado solo en la correcta"),
    ("pista_gramatical", "pistas gramaticales"),
    ("explicaciones", "inicio de las explicaciones"),
    ("secciones", "cobertura de secciones"),
]
# Solo cuando el test tiene preguntas de esos tipos: (categoría, texto, tipos que la activan).
CATEGORIAS_COND = [
    ("multirrespuesta", "varias correctas: forma de las combinaciones", {"multirrespuesta"}),
    ("estrategia_ciega", "varias correctas: responder siempre lo mismo no aprueba", {"multirrespuesta"}),
    ("huecos", "huecos: conceptos clave que no se deducen de la frase", CON_HUECOS),
    ("respuesta_corta", "respuesta corta: puntos clave concretos", {"respuesta_corta"}),
]
CATEGORIAS_MULTI = [(c, t) for c, t, _ in CATEGORIAS_COND]
LETRAS = "ABCD"


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def palabras(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", normalizar(texto))


def contenido(texto: str, minimo: int = 3) -> set[str]:
    return {p for p in palabras(texto) if len(p) >= minimo and p not in STOP}


def longitud(texto: str) -> int:
    return max(len(str(texto).strip()), LONGITUD_MINIMA)


def ids(lista) -> str:
    return ", ".join(str(x) for x in lista)


def banco_activo(meta) -> bool:
    return (meta or {}).get("banco_palabras") is True


def raices(texto: str) -> set[str]:
    """Palabras de contenido recortadas a 5 letras (para comparar sin plurales ni género) y cifras."""
    return {w[:5] for w in contenido(texto, minimo=4)} | set(re.findall(r"\d+", normalizar(texto)))


def punto_en_modelo(punto: str, modelo: str) -> float:
    r = raices(punto)
    return len(r & raices(modelo)) / len(r) if r else 0.0


def respuestas_huecos(p) -> list[list[str]]:
    """Respuestas aceptadas de cada hueco (una lista por hueco)."""
    return [p["correcta"]] if p["tipo"] == "huecos" else p["correcta"]


def correctas_de(p) -> set[int]:
    """Índices de las opciones correctas (una o varias)."""
    c = p["correcta"]
    return set(c) if isinstance(c, list) else {c}


def combinacion(indices) -> str:
    return ",".join(LETRAS[i] for i in sorted(indices))


def rango_correctas(meta) -> tuple[int, int] | None:
    m = RANGO_CORRECTAS.match(str(meta.get("correctas_por_pregunta", "")))
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    return (a, b) if a < b else None


def puntuar_multi(correctas: set[int], marcadas: set[int], modo: str) -> float:
    """Puntos de una pregunta de varias correctas (0 a 1), sin la penalización general.

    todo_o_nada: 1 solo si marca exactamente las correctas.
    parcial: +1/k por correcta marcada, -1/k por incorrecta marcada (k = nº de correctas), mínimo 0.
    """
    if not marcadas:
        return 0.0
    if modo == "parcial":
        k = len(correctas)
        return max(0.0, (len(marcadas & correctas) - len(marcadas - correctas)) / k)
    return 1.0 if marcadas == correctas else 0.0


def nota_ciega(multis, marcadas: set[int], modo: str) -> float:
    """Nota sobre 10 en las preguntas de varias correctas marcando siempre las mismas letras."""
    if not multis:
        return 0.0
    return 10 * sum(puntuar_multi(correctas_de(p), marcadas, modo) for p in multis) / len(multis)


def pista_numero(enunciado: str) -> int | None:
    """Lo que la gramática del enunciado sugiere: 2 (dos partes, plural), 1 (singular) o None (neutro)."""
    texto = normalizar(enunciado)
    pregunta = texto.rsplit(".", 1)[-1] if "?" not in texto else texto[texto.rfind("¿") + 1:] if "¿" in texto else texto
    if DOS_EN_ENUNCIADO.search(pregunta):
        return 2
    m = re.search(r"\b(cual|que)\s+([a-z]+)", pregunta)
    if m:
        if m.group(1) == "cual":
            return 1
        palabra = m.group(2)
        # "-an"/"-en": verbo en plural ("¿Qué liberan?"), habla del sujeto, no de las respuestas.
        if palabra not in NEUTRAS_TRAS_QUE and len(palabra) > 3 and not palabra.endswith(("an", "en")):
            return 2 if palabra.endswith("s") else 1
    return None


def prediccion_por_enunciado(multis) -> tuple[float, list[str]]:
    """Acierto de la mejor regla gramatical para adivinar cuántas correctas hay, y los ids que delata."""
    pistas = [(p, pista_numero(p["enunciado"]), len(correctas_de(p))) for p in multis]
    # Regla 1: "suena a dos" -> 2; si no, 1. Regla 2: "suena a una" -> 1; si no, 2.
    regla1 = [k == (2 if pista == 2 else 1) for _, pista, k in pistas]
    regla2 = [k == (1 if pista == 1 else 2) for _, pista, k in pistas]
    mejor = max(regla1, regla2, key=sum)
    delatadas = [p["id"] for (p, pista, k), ok in zip(pistas, mejor) if ok and pista is not None]
    # Si la gramática no añade nada a "marcar siempre el número más frecuente", no delata (eso lo mide el reparto).
    base = max(Counter(k for _, _, k in pistas).values()) / len(pistas)
    acierto = sum(mejor) / len(pistas)
    return (acierto if acierto > base else 0.0), delatadas


def reparto_multi(datos) -> dict | None:
    """Recuentos de las preguntas de varias correctas (para los errores, los avisos y el informe)."""
    multis = [p for p in datos["preguntas"] if p["tipo"] == "multirrespuesta"]
    if not multis:
        return None
    modo = datos["meta"].get("puntuacion_multirrespuesta", "todo_o_nada")
    combos = Counter(combinacion(correctas_de(p)) for p in multis)
    frecuente, _ = combos.most_common(1)[0]
    marcas_frecuente = {LETRAS.index(x) for x in frecuente.split(",")}
    return {
        "multis": multis, "n": len(multis), "modo": modo, "rango": rango_correctas(datos["meta"]),
        "por_k": Counter(len(correctas_de(p)) for p in multis),
        "letras": Counter(i for p in multis for i in correctas_de(p)),
        "combos": combos,
        "ciega": [(frecuente.replace(",", ", "), nota_ciega(multis, marcas_frecuente, modo)),
                  ("solo A", nota_ciega(multis, {0}, modo))],
    }


# --------------------------------------------------------------------------
# Errores de esquema
# --------------------------------------------------------------------------

def errores_esquema(datos) -> list[str]:
    err: list[str] = []
    if not isinstance(datos, dict):
        return ["El archivo debe ser un objeto JSON con 'meta' y 'preguntas'."]
    meta = datos.get("meta")
    if not isinstance(meta, dict):
        err.append("Falta 'meta' o no es un objeto.")
    else:
        for clave in ("titulo", "asignatura", "nivel", "penalizacion", "fuente"):
            if not isinstance(meta.get(clave), str) or not meta.get(clave, "").strip():
                err.append(f"meta.{clave}: falta o no es un texto.")
        if isinstance(meta.get("penalizacion"), str) and meta["penalizacion"] not in PENALIZACIONES:
            err.append(f"meta.penalizacion debe ser una de {sorted(PENALIZACIONES)}.")
        if isinstance(datos.get("preguntas"), list) and any(
            isinstance(p, dict) and p.get("tipo") == "multirrespuesta" for p in datos["preguntas"]
        ):
            if rango_correctas(meta) is None:
                err.append("meta.correctas_por_pregunta es obligatoria con preguntas de varias correctas: "
                           "\"1-2\", \"1-3\" o \"2-3\" (nunca todas ni ninguna).")
            if meta.get("puntuacion_multirrespuesta", "todo_o_nada") not in PUNTUACIONES_MULTI:
                err.append(f"meta.puntuacion_multirrespuesta debe ser una de {sorted(PUNTUACIONES_MULTI)}.")
        if "banco_palabras" in meta and not isinstance(meta["banco_palabras"], bool):
            err.append("meta.banco_palabras debe ser true o false.")
        if "secciones" in meta and (
            not isinstance(meta["secciones"], list)
            or not all(isinstance(s, str) and s.strip() for s in meta["secciones"])
        ):
            err.append("meta.secciones debe ser una lista de textos.")
    preguntas = datos.get("preguntas")
    if not isinstance(preguntas, list) or not preguntas:
        err.append("Falta 'preguntas' o está vacía.")
        return err

    vistos: set = set()
    for n, p in enumerate(preguntas, 1):
        if not isinstance(p, dict):
            err.append(f"[#{n}] La pregunta no es un objeto.")
            continue
        pid = p.get("id", f"#{n}")
        e = lambda msg: err.append(f"[{pid}] {msg}")  # noqa: E731
        if not isinstance(p.get("id"), str) or not p["id"].strip():
            e("'id' falta o no es un texto.")
        elif p["id"] in vistos:
            e("'id' repetido.")
        vistos.add(p.get("id"))
        tipo = p.get("tipo")
        if tipo not in TIPOS:
            e(f"'tipo' debe ser uno de {sorted(TIPOS)}.")
            continue
        if p.get("nivel_cognitivo") not in NIVELES:
            e(f"'nivel_cognitivo' debe ser uno de {sorted(NIVELES)}.")
        for clave in ("enunciado", "explicacion", "seccion"):
            if clave == "explicacion" and tipo == "respuesta_corta" and "explicacion" not in p:
                continue  # en respuesta corta, la respuesta modelo hace de explicación
            if not isinstance(p.get(clave), str) or not p[clave].strip():
                e(f"'{clave}' falta o está vacío.")
        dif = p.get("dificultad")
        if isinstance(dif, bool) or dif not in (1, 2, 3):
            e("'dificultad' debe ser 1, 2 o 3.")
        if tipo == "caso":
            if not isinstance(p.get("contexto"), str) or not p["contexto"].strip():
                e("Los casos prácticos necesitan 'contexto'.")
        elif "contexto" in p and tipo not in CON_CONTEXTO_OPCIONAL:
            e("'contexto' solo se usa en preguntas de tipo 'caso', 'multirrespuesta' o 'respuesta_corta'.")
        elif "contexto" in p and (not isinstance(p["contexto"], str) or not p["contexto"].strip()):
            e("'contexto', si está, no puede estar vacío.")

        correcta = p.get("correcta")
        tecnica = p.get("tecnica_distractor")
        if tipo in CUATRO_OPCIONES:
            opciones = p.get("opciones")
            if not isinstance(opciones, list) or len(opciones) != 4:
                e("Debe tener exactamente 4 opciones.")
                continue
            if not all(isinstance(o, str) and o.strip() for o in opciones):
                e("Todas las opciones deben ser textos no vacíos.")
                continue
            normal = [" ".join(palabras(o)) for o in opciones]
            if len(set(normal)) != 4:
                e("Hay opciones repetidas.")
            for o in opciones:
                if PROHIBIDAS.search(normalizar(o)):
                    e(f"Opción prohibida: \"{o}\" (todas/ninguna de las anteriores).")
            if tipo == "multirrespuesta":
                if (
                    not isinstance(correcta, list) or not correcta
                    or any(isinstance(c, bool) or not isinstance(c, int) or not 0 <= c <= 3 for c in correcta)
                    or len(set(correcta)) != len(correcta)
                ):
                    e("En varias correctas, 'correcta' es una lista de índices distintos entre 0 y 3.")
                    continue
                rango = rango_correctas(datos.get("meta") or {})
                if len(correcta) == 4:
                    e("Las 4 opciones no pueden ser correctas: como mucho 3.")
                    continue
                if rango and not rango[0] <= len(correcta) <= rango[1]:
                    e(f"Tiene {len(correcta)} correctas, fuera de meta.correctas_por_pregunta "
                      f"(\"{datos['meta']['correctas_por_pregunta']}\").")
                if CUANTAS_EXACTAS.search(normalizar(p.get("enunciado", ""))):
                    e("El enunciado dice cuántas correctas hay exactamente. El test indica solo el rango "
                      "(\"1 o 2 correctas\"), nunca cuántas tiene cada pregunta.")
                buenas = set(correcta)
            else:
                if isinstance(correcta, bool) or not isinstance(correcta, int) or not 0 <= correcta <= 3:
                    e("'correcta' debe ser UN índice entre 0 y 3 (una sola respuesta correcta)."
                      + (" Para varias correctas, usa el tipo 'multirrespuesta'." if isinstance(correcta, list) else ""))
                    continue
                buenas = {correcta}
            if not isinstance(tecnica, list) or len(tecnica) != 4:
                e("'tecnica_distractor' debe ser una lista de 4 (null en la posición de cada correcta).")
            else:
                for i, t in enumerate(tecnica):
                    if i in buenas and t is not None:
                        e("'tecnica_distractor' debe ser null en la posición de cada correcta.")
                    elif i not in buenas and t not in TECNICAS:
                        e(f"'tecnica_distractor[{i}]' debe ser una de {sorted(TECNICAS)}.")
        else:
            if "opciones" in p:
                e(f"Las preguntas '{tipo}' no llevan 'opciones'.")
            if tipo == "vf":
                if not isinstance(correcta, bool):
                    e("En verdadero/falso, 'correcta' debe ser true o false.")
                elif correcta is False and tecnica not in TECNICAS:
                    e("Un enunciado falso necesita 'tecnica_distractor' (la trampa que contiene).")
                elif correcta is True and tecnica is not None:
                    e("Un enunciado verdadero lleva 'tecnica_distractor': null.")
            elif tipo == "huecos":
                if len(HUECO.findall(p.get("enunciado", ""))) != 1:
                    e("Los huecos llevan exactamente un hueco marcado con ___ en el enunciado.")
                if (
                    not isinstance(correcta, list) or not correcta
                    or not all(isinstance(r, str) and r.strip() for r in correcta)
                ):
                    e("En huecos, 'correcta' es una lista no vacía de respuestas aceptadas.")
                if tecnica is not None:
                    e("Los huecos llevan 'tecnica_distractor': null.")
            elif tipo == "huecos_texto":
                n_huecos = len(HUECO.findall(p.get("enunciado", "")))
                if not HUECOS_TEXTO[0] <= n_huecos <= HUECOS_TEXTO[1]:
                    e(f"Un texto con huecos lleva entre {HUECOS_TEXTO[0]} y {HUECOS_TEXTO[1]} huecos (___); tiene {n_huecos}.")
                if (
                    not isinstance(correcta, list) or len(correcta) != n_huecos
                    or not all(isinstance(h, list) and h and all(isinstance(r, str) and r.strip() for r in h) for h in correcta)
                ):
                    e("En un texto con huecos, 'correcta' es una lista con una lista de respuestas aceptadas por hueco, "
                      "en el orden del texto.")
                if tecnica is not None:
                    e("Los huecos llevan 'tecnica_distractor': null.")
            else:  # respuesta_corta
                if "correcta" in p:
                    e("La respuesta corta no lleva 'correcta': lleva 'respuesta_modelo' y 'puntos_clave'.")
                if tecnica is not None:
                    e("La respuesta corta lleva 'tecnica_distractor': null.")
                modelo, puntos = p.get("respuesta_modelo"), p.get("puntos_clave")
                if not isinstance(modelo, str) or not modelo.strip():
                    e("Falta 'respuesta_modelo' (1-2 frases que contengan todos los puntos clave).")
                    modelo = ""
                if (
                    not isinstance(puntos, list) or not PUNTOS_CLAVE[0] <= len(puntos) <= PUNTOS_CLAVE[1]
                    or not all(isinstance(x, str) and x.strip() for x in puntos)
                ):
                    e(f"'puntos_clave' es una lista de {PUNTOS_CLAVE[0]} a {PUNTOS_CLAVE[1]} textos.")
                else:
                    if len({normalizar(x).strip() for x in puntos}) != len(puntos):
                        e("Hay puntos clave repetidos.")
                    for x in puntos:
                        if modelo and punto_en_modelo(x, modelo) < MIN_PUNTO_EN_MODELO:
                            faltan = sorted(raices(x) - raices(modelo))
                            e(f"El punto clave \"{x}\" no está en la respuesta modelo (no aparece: {', '.join(faltan)}).")
            if tipo in CON_HUECOS and banco_activo(datos.get("meta")):
                extra = p.get("distractores_banco")
                if not isinstance(extra, list) or not 1 <= len(extra) <= 2 or not all(isinstance(x, str) and x.strip() for x in extra):
                    e("Con banco de palabras, cada pregunta de huecos lleva 'distractores_banco': 1 o 2 palabras que no van en ningún hueco.")
                elif isinstance(correcta, list) and all(isinstance(h, (list, str)) for h in correcta):
                    aceptadas = {normalizar(r).strip() for h in (correcta if tipo == "huecos_texto" else [correcta])
                                 for r in (h if isinstance(h, list) else [h]) if isinstance(r, str)}
                    for x in extra:
                        if normalizar(x).strip() in aceptadas:
                            e(f"El distractor del banco \"{x}\" es una respuesta aceptada.")
    return err


# --------------------------------------------------------------------------
# Errores de reparto en varias correctas
# --------------------------------------------------------------------------

def errores_reparto(datos) -> list[str]:
    """Reparto del número de correctas, de las letras y de las combinaciones (multirrespuesta)."""
    r = reparto_multi(datos)
    if not r or not r["rango"]:
        return []
    err: list[str] = []
    n, multis = r["n"], r["multis"]
    a, b = r["rango"]
    m = b - a + 1
    bajo, alto = REPARTO_K[0] / m, REPARTO_K[1] / m
    minimo, maximo = math.floor(bajo * n), math.ceil(alto * n)
    for k in range(a, b + 1):
        veces = r["por_k"].get(k, 0)
        if not minimo <= veces <= maximo:
            grupo = [p["id"] for p in multis if len(correctas_de(p)) == k]
            err.append(
                f"[reparto] Con \"{a}-{b}\" correctas, {veces} de {n} preguntas tienen {k} "
                f"(deben ser entre {minimo} y {maximo}, {bajo:.0%}-{alto:.0%})"
                + (f": {ids(grupo)}" if grupo else "")
            )
    if n >= MIN_LETRAS_ESTRICTO:
        escala = (a + b) / 8 / 0.375
        pmin, pmax = LETRA_ESTRICTO[0] * escala, LETRA_ESTRICTO[1] * escala
        lmin, lmax = math.ceil(pmin * n - 1e-9), math.floor(pmax * n + 1e-9)
    elif n >= MIN_LETRAS_MULTI:
        pmin, pmax = LETRA_MULTI
        lmin, lmax = math.floor(pmin * n), math.ceil(pmax * n)
    if n >= MIN_LETRAS_MULTI:
        for i, letra in enumerate(LETRAS):
            veces = r["letras"].get(i, 0)
            if not lmin <= veces <= lmax:
                err.append(
                    f"[letras] La {letra} es correcta en {veces} de {n} preguntas ({veces / n:.0%}; "
                    f"debe estar entre {lmin} y {lmax}, {pmin:.0%}-{pmax:.0%})"
                )
    cmax = max(2, math.floor(MAX_COMBINACION * n))
    for combo, veces in r["combos"].most_common():
        if veces > cmax:
            grupo = [p["id"] for p in multis if combinacion(correctas_de(p)) == combo]
            err.append(
                f"[combinacion] Las correctas son {combo.replace(',', ', ')} en {veces} de {n} preguntas "
                f"(máx. {cmax}, {MAX_COMBINACION:.0%}): {ids(grupo)}"
            )
    return err


# --------------------------------------------------------------------------
# Avisos de patrón
# --------------------------------------------------------------------------

def avisos_patron(datos) -> dict[str, list[str]]:
    meta = datos["meta"]
    preguntas = datos["preguntas"]
    total = len(preguntas)
    av: dict[str, list[str]] = defaultdict(list)
    con_opc = [p for p in preguntas if p["tipo"] in CON_OPCIONES]
    cuatro = [p for p in preguntas if p["tipo"] in CUATRO_OPCIONES]
    vfs = [p for p in preguntas if p["tipo"] == "vf"]

    # 1. Mismo inicio de enunciado
    inicios = defaultdict(list)
    for p in preguntas:
        clave = " ".join(palabras(p["enunciado"])[:3])
        inicios[clave].append(p["id"])
    for clave, grupo in inicios.items():
        if len(grupo) > MAX_MISMO_INICIO:
            av["inicio_enunciado"].append(
                f"{len(grupo)} enunciados empiezan por \"{clave}\" (máx. {MAX_MISMO_INICIO}): {ids(grupo)}"
            )

    # 2. Enunciados casi idénticos
    conjuntos = [(p["id"], contenido(p.get("contexto", "") + " " + p["enunciado"])) for p in preguntas]
    for (ida, a), (idb, b) in combinations(conjuntos, 2):
        if a and b:
            sim = len(a & b) / len(a | b)
            if sim > UMBRAL_SIMILITUD:
                av["similitud"].append(f"{ida} y {idb} se parecen demasiado (similitud {sim:.2f} > {UMBRAL_SIMILITUD})")

    # 3 y 4. Longitud de las opciones
    # (con varias correctas: cuenta si las correctas son más largas que todas las incorrectas)
    larga = []
    for p in cuatro:
        lon = [longitud(o) for o in p["opciones"]]
        buenas = correctas_de(p)
        if min(lon[i] for i in buenas) > max(lon[i] for i in range(4) if i not in buenas):
            larga.append(p["id"])
        if max(lon) / min(lon) > MAX_RATIO_LONGITUD:
            av["longitud_opciones"].append(
                f"{p['id']}: la opción más larga mide {max(lon) / min(lon):.1f} veces la más corta (máx. {MAX_RATIO_LONGITUD:.0f}x)"
            )
    if cuatro and len(larga) / len(cuatro) > MAX_CORRECTA_LARGA:
        av["longitud_correcta"].append(
            f"La correcta es la más larga en {len(larga)} de {len(cuatro)} preguntas "
            f"({len(larga) / len(cuatro):.0%} > {MAX_CORRECTA_LARGA:.0%}): {ids(larga)}"
        )

    # 5. Posición de la correcta
    if con_opc:
        n = len(con_opc)
        maximo = max(math.ceil(n / 4), math.floor(MAX_LETRA * n))
        cuenta = Counter(p["correcta"] for p in con_opc)
        for indice, veces in sorted(cuenta.items()):
            if veces > maximo:
                grupo = [p["id"] for p in con_opc if p["correcta"] == indice]
                av["posicion"].append(
                    f"La letra {LETRAS[indice]} es la correcta en {veces} de {n} preguntas "
                    f"(máx. {maximo}, {MAX_LETRA:.0%}): {ids(grupo)}"
                )
        if n >= MIN_UNIFORME and len(cuenta) == len(LETRAS) and len(set(cuenta.values())) == 1:
            av["posicion"].append(
                f"Reparto perfectamente uniforme: cada letra es la correcta en {n // len(LETRAS)} "
                f"de {n} preguntas. En papel se explota contando; hazlo irregular"
            )
        racha = [con_opc[0]]
        for p in con_opc[1:] + [None]:
            if p is not None and p["correcta"] == racha[-1]["correcta"]:
                racha.append(p)
                continue
            if len(racha) > MAX_RACHA:
                av["posicion"].append(
                    f"Racha de {len(racha)} preguntas seguidas con la correcta en "
                    f"{LETRAS[racha[0]['correcta']]}: {ids(q['id'] for q in racha)}"
                )
            racha = [p] if p is not None else []

    # 6. Verdadero / falso
    if vfs:
        n = len(vfs)
        verdaderas = sum(1 for p in vfs if p["correcta"] is True)
        minimo, maximo = math.floor(VF_MIN * n), math.ceil(VF_MAX * n)
        if not minimo <= verdaderas <= maximo:
            av["vf_equilibrio"].append(
                f"{verdaderas} de {n} enunciados V/F son verdaderos "
                f"(deben ser entre {minimo} y {maximo}, {VF_MIN:.0%}-{VF_MAX:.0%}): {ids(p['id'] for p in vfs)}"
            )

    # 7. Niveles cognitivos
    niveles = Counter(p["nivel_cognitivo"] for p in preguntas)
    for nivel, veces in niveles.items():
        if veces / total > MAX_NIVEL:
            grupo = [p["id"] for p in preguntas if p["nivel_cognitivo"] == nivel]
            av["nivel_cognitivo"].append(
                f"Nivel \"{nivel}\" en {veces} de {total} preguntas ({veces / total:.0%} > {MAX_NIVEL:.0%}): {ids(grupo)}"
            )

    # 8. Técnicas de distractor
    usos = defaultdict(list)
    for p in preguntas:
        t = p.get("tecnica_distractor")
        for tec in (t if isinstance(t, list) else [t]):
            if tec:
                usos[tec].append(p["id"])
    n_tec = sum(len(v) for v in usos.values())
    for tec, grupo in usos.items():
        if n_tec and len(grupo) / n_tec > MAX_TECNICA:
            av["tecnica_distractor"].append(
                f"Técnica \"{tec}\" en {len(grupo)} de {n_tec} distractores "
                f"({len(grupo) / n_tec:.0%} > {MAX_TECNICA:.0%}): {ids(dict.fromkeys(grupo))}"
            )

    # 9. Negativas
    negativas, minusculas = [], []
    for p in preguntas:
        if p["tipo"] == "vf":
            continue
        texto = p["enunciado"]
        if re.search(r"\b(NO|EXCEPTO|SALVO|INCORRECTA|FALSA)\b", texto):
            negativas.append(p["id"])
        elif re.search(r"^\W*(cu[aá]l|qu[eé])\b[^?]*\b(no|excepto|salvo)\b", texto, re.I):
            minusculas.append(p["id"])
            negativas.append(p["id"])
    limite = math.floor(MAX_NEGATIVAS * total)
    if len(negativas) > limite:
        av["negativas"].append(
            f"{len(negativas)} preguntas negativas de {total} (máx. {limite}, {MAX_NEGATIVAS:.0%}): {ids(negativas)}"
        )
    if minusculas:
        av["negativas"].append(f"Negativa sin \"NO\" en mayúsculas: {ids(minusculas)}")

    # 10, 11 y 12. Pistas dentro de la pregunta
    for p in cuatro:
        buenas = correctas_de(p)
        distractores = [o for i, o in enumerate(p["opciones"]) if i not in buenas]
        texto_buenas = " ".join(p["opciones"][i] for i in sorted(buenas))
        pal_correcta = set(palabras(texto_buenas))
        pal_distr = set().union(*(set(palabras(o)) for o in distractores))
        abs_distr = (pal_distr & ABSOLUTAS) - pal_correcta
        if abs_distr:
            av["absolutas"].append(
                f"{p['id']}: \"{', '.join(sorted(abs_distr))}\" solo aparece en los distractores"
            )
        enun = contenido(p.get("contexto", "") + " " + p["enunciado"], minimo=4)
        delatoras = (enun & contenido(texto_buenas, minimo=4)) - pal_distr
        if delatoras:
            av["literal"].append(
                f"{p['id']}: \"{', '.join(sorted(delatoras))}\" está en el enunciado y solo en la opción correcta"
            )
        ultimas = palabras(p["enunciado"])
        if ultimas and ultimas[-1] in ARTICULOS:
            av["pista_gramatical"].append(
                f"{p['id']}: el enunciado termina en \"{ultimas[-1]}\"; el artículo puede delatar la correcta"
            )

    # 13. Inicio de las explicaciones
    exp = defaultdict(list)
    for p in preguntas:
        if p.get("explicacion"):
            exp[" ".join(palabras(p["explicacion"])[:3])].append(p["id"])
    for clave, grupo in exp.items():
        if len(grupo) > MAX_MISMO_INICIO:
            av["explicaciones"].append(
                f"{len(grupo)} explicaciones empiezan por \"{clave}\" (máx. {MAX_MISMO_INICIO}): {ids(grupo)}"
            )

    # 14. Secciones sin preguntas
    if meta.get("secciones"):
        usadas = {normalizar(p["seccion"]).strip() for p in preguntas}
        for s in meta["secciones"]:
            if normalizar(s).strip() not in usadas:
                av["secciones"].append(f"La sección \"{s}\" no tiene ninguna pregunta")
        declaradas = {normalizar(s).strip() for s in meta["secciones"]}
        for p in preguntas:
            if normalizar(p["seccion"]).strip() not in declaradas:
                av["secciones"].append(f"{p['id']}: la sección \"{p['seccion']}\" no está en meta.secciones")

    # 17. Huecos: concepto clave y que la frase no lo delate
    banco = banco_activo(meta)
    for p in preguntas:
        if p["tipo"] not in CON_HUECOS:
            continue
        partes = HUECO.split(p["enunciado"])
        resto = normalizar(" ".join(partes))
        for n, aceptadas in enumerate(respuestas_huecos(p), 1):
            cual = f"hueco {n}" if p["tipo"] == "huecos_texto" else "el hueco"
            primera = aceptadas[0]
            if all(w in TRIVIALES for w in palabras(primera)):
                av["huecos"].append(f"{p['id']}, {cual}: \"{primera}\" no es un concepto clave; pon el hueco en un término del tema")
            for r in aceptadas:
                if len(normalizar(r).strip()) >= 3 and re.search(rf"(?<![a-z0-9]){re.escape(normalizar(r).strip())}(?![a-z0-9])", resto):
                    av["huecos"].append(f"{p['id']}, {cual}: \"{r}\" ya aparece escrito en el texto")
                    break
            antes = palabras(partes[n - 1])
            if banco and antes and antes[-1] in ARTICULOS | {"del", "al"}:
                av["huecos"].append(
                    f"{p['id']}, {cual}: \"{antes[-1]}\" justo delante; con banco de palabras permite descartar por "
                    "género o número. Reformula o pon el artículo dentro del hueco"
                )

    # 18. Respuesta corta: puntos clave concretos
    for p in preguntas:
        if p["tipo"] != "respuesta_corta":
            continue
        for x in p["puntos_clave"]:
            if GENERICOS.search(normalizar(x)) or len(contenido(x)) < 2:
                av["respuesta_corta"].append(
                    f"{p['id']}: el punto clave \"{x}\" es genérico; di qué dato o idea concreta tiene que aparecer"
                )

    # 15 y 16. Varias correctas: forma de las combinaciones y estrategia ciega
    r = reparto_multi(datos)
    if r:
        varias = [p for p in r["multis"] if len(correctas_de(p)) >= 2]
        contiguas = [p for p in varias if max(correctas_de(p)) - min(correctas_de(p)) == len(correctas_de(p)) - 1]
        if len(varias) >= 3 and len(contiguas) == len(varias):
            av["multirrespuesta"].append(
                f"Las correctas son siempre letras seguidas ({ids(p['id'] for p in varias)}); "
                "mezcla combinaciones como A, C o B, D"
            )
        empiezan_a = [p for p in r["multis"] if min(correctas_de(p)) == 0]
        if r["n"] >= 3 and len(empiezan_a) == r["n"]:
            av["multirrespuesta"].append(f"Las correctas empiezan siempre por la A ({r['n']} de {r['n']} preguntas)")
        if r["n"] >= MIN_PREDECIBLE:
            acierto, delatadas = prediccion_por_enunciado(r["multis"])
            if acierto > MAX_PREDECIBLE:
                av["multirrespuesta"].append(
                    f"Por la gramática del enunciado se adivina cuántas correctas hay en el {acierto:.0%} de las preguntas "
                    f"(máx. {MAX_PREDECIBLE:.0%}): las de dos partes (\"dos\", \"X y Y\", plural) tienen 2 y las de "
                    f"singular, 1. Usa enunciados neutros (\"Sobre X:\", \"Señala lo que corresponde a…\") y mezcla. "
                    f"Delatan: {ids(delatadas)}"
                )
        for nombre, nota in r["ciega"]:
            if nota > MAX_CIEGA:
                av["estrategia_ciega"].append(
                    f"Marcando siempre \"{nombre}\" sin leer se saca un {nota:.1f}/10 en las {r['n']} preguntas "
                    f"de varias correctas (máx. {MAX_CIEGA:g}; puntuación {r['modo'].replace('_', ' ')})".replace(".", ",", 1)
                )
    return dict(av)


def aplicables(datos) -> list[str]:
    preguntas = datos["preguntas"]
    cats = [c for c, _ in CATEGORIAS]
    if not any(p["tipo"] in CUATRO_OPCIONES for p in preguntas):
        cats = [c for c in cats if c not in
                {"longitud_correcta", "longitud_opciones", "absolutas", "literal", "pista_gramatical"}]
    if not any(p["tipo"] in CON_OPCIONES for p in preguntas):
        cats.remove("posicion")
    if not any(p["tipo"] in CUATRO_OPCIONES | {"vf"} for p in preguntas):
        cats.remove("tecnica_distractor")  # huecos y respuesta corta no tienen distractores
    tipos = {p["tipo"] for p in preguntas}
    cats += [c for c, _, activan in CATEGORIAS_COND if tipos & activan]
    if not any(p["tipo"] == "vf" for p in preguntas):
        cats.remove("vf_equilibrio")
    if not datos["meta"].get("secciones"):
        cats.remove("secciones")
    return cats


def analizar(datos) -> tuple[list[str], dict[str, list[str]], float | None, list[str]]:
    """Devuelve (errores, avisos por categoría, puntuación de variedad, categorías aplicables)."""
    errores = errores_esquema(datos)
    if errores:
        return errores, {}, None, []
    avisos = avisos_patron(datos)
    cats = aplicables(datos)
    ok = sum(1 for c in cats if c not in avisos)
    return errores_reparto(datos), avisos, round(10 * ok / len(cats), 1), cats


def resumen_multi(datos) -> list[str]:
    r = reparto_multi(datos)
    if not r:
        return []
    por_k = " · ".join(f"{k} correcta{'s' if k > 1 else ''}: {v}" for k, v in sorted(r["por_k"].items()))
    letras = " · ".join(f"{l} {r['letras'].get(i, 0)}" for i, l in enumerate(LETRAS))
    combos = ", ".join(f"{c.replace(',', '+')} ({v})" for c, v in sorted(r["combos"].items(), key=lambda x: (-x[1], x[0])))
    ciega = " · ".join(f"siempre \"{nombre}\" {nota:.1f}/10".replace(".", ",") for nombre, nota in r["ciega"])
    return [
        f"Varias correctas: {r['n']} preguntas, pedidas \"{datos['meta'].get('correctas_por_pregunta', '?')}\", "
        f"puntuación {r['modo'].replace('_', ' ')}",
        f"  Nº de correctas: {por_k}",
        f"  Letra correcta (preguntas en que lo es): {letras}",
        f"  Combinaciones: {combos}",
        f"  Respuesta a ciegas: {ciega}",
        f"  Nº de correctas adivinado por la gramática del enunciado: "
        f"{prediccion_por_enunciado(r['multis'])[0]:.0%} (máx. {MAX_PREDECIBLE:.0%})",
    ]


def informe(nombre: str, datos, errores, avisos, nota, cats) -> str:
    n = len(datos.get("preguntas", [])) if isinstance(datos, dict) else 0
    lineas = [f"Validando {nombre} ({n} preguntas)", ""]
    if errores and nota is None:
        lineas.append(f"ERRORES ({len(errores)}):")
        lineas += [f"  - {e}" for e in errores]
        lineas += ["", "Corrige los errores y vuelve a validar (los avisos de patrón se calculan después)."]
        return "\n".join(lineas)
    if errores:  # reparto de varias correctas: el esquema está bien y el resto del informe sí se calcula
        lineas.append(f"ERRORES ({len(errores)}): el reparto de las correctas permite aprobar sin leer")
        lineas += [f"  - {e}" for e in errores]
    else:
        lineas.append("ERRORES: ninguno")
    total_av = sum(len(v) for v in avisos.values())
    if total_av:
        lineas.append(f"AVISOS DE PATRÓN ({total_av}): también hay que corregirlos")
        for cat, _ in CATEGORIAS + CATEGORIAS_MULTI:
            for a in avisos.get(cat, []):
                lineas.append(f"  - [{cat}] {a}")
    else:
        lineas.append("AVISOS DE PATRÓN: ninguno")
    lineas += ["", f"Variedad: {nota:g}/10"]
    for cat, texto in CATEGORIAS + [c for c in CATEGORIAS_MULTI if c[0] in cats]:
        if cat not in cats:
            lineas.append(f"  [ -- ] {texto} (no aplica)")
        elif cat in avisos:
            lineas.append(f"  [FALLA] {texto} ({len(avisos[cat])} aviso{'s' if len(avisos[cat]) > 1 else ''})")
        else:
            lineas.append(f"  [ OK ] {texto}")
    multi = resumen_multi(datos)
    if multi:
        lineas += [""] + multi
    return "\n".join(lineas)


def main(argv: list[str]) -> int:
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if len(argv) != 2:
        print("Uso: python validar.py test.json", file=sys.stderr)
        return 1
    ruta = Path(argv[1])
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"No existe el archivo: {ruta}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"JSON mal formado en {ruta}: {exc}", file=sys.stderr)
        return 1
    errores, avisos, nota, cats = analizar(datos)
    print(informe(ruta.name, datos, errores, avisos, nota, cats))
    if errores:
        return 1
    return 2 if avisos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
