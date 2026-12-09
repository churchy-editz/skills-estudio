"""Tests de tutor-explicativo: progreso.py, el formato de los errores conceptuales y los ejemplos.

Ejecutar desde la raíz del repo (o desde tutor-explicativo):
    python -m unittest discover -s skills/tutor-explicativo/tests -v
Solo librería estándar.
"""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REFERENCIAS = RAIZ / "references"
EJEMPLOS = RAIZ / "examples"
sys.path.insert(0, str(RAIZ / "scripts"))
progreso = importlib.import_module("progreso")

AREAS = ("Bioquímica", "Informática", "Matemáticas y estadística", "Física y química de bachillerato")
CAMPOS = ("Error", "Realidad", "Pregunta que lo destapa")
MAPA = ["Velocidad inicial", "Saturación=Velocidad inicial", "Vmax=Saturación", "Km=Saturación,Vmax"]


def nuevo(**extra) -> dict:
    return progreso.crear("Cinética", MAPA, fecha="2026-12-01", **extra)


class TestCrear(unittest.TestCase):
    def test_mapa_con_dependencias(self):
        p = nuevo(material="Apuntes tema 4", objetivo="examen")
        self.assertEqual([c["nombre"] for c in p["conceptos"]], ["Velocidad inicial", "Saturación", "Vmax", "Km"])
        self.assertEqual(p["conceptos"][3]["depende_de"], ["Saturación", "Vmax"])
        self.assertTrue(all(c["estado"] == "no_visto" for c in p["conceptos"]))
        self.assertEqual(p["sesiones"], [{"numero": 1, "fecha": "2026-12-01"}])
        self.assertEqual(p["modo"], "guiado")

    def test_errores_de_mapa(self):
        casos = {
            "no está antes": ["Km=Vmax", "Vmax"],
            "repetido": ["A", "A"],
            "entre 1 y 12": [],
        }
        for esperado, mapa in casos.items():
            with self.subTest(esperado):
                with self.assertRaisesRegex(progreso.ErrorProgreso, esperado):
                    progreso.crear("Tema", mapa)
        with self.assertRaisesRegex(progreso.ErrorProgreso, "modo"):
            progreso.crear("Tema", ["A"], modo="magistral")


class TestActualizar(unittest.TestCase):
    def test_estados_e_historial(self):
        p = nuevo()
        progreso.cambiar_estado(p, "velocidad inicial", "explicado", fecha="2026-12-01")  # sin distinguir mayúsculas
        progreso.cambiar_estado(p, "Velocidad inicial", "comprobado", fecha="2026-12-01")
        c = progreso.buscar(p, "Velocidad inicial")
        self.assertEqual(c["estado"], "comprobado")
        self.assertEqual(c["intentos"], 1)
        self.assertEqual([h["estado"] for h in c["historial"]], ["explicado", "comprobado"])

    def test_falla_necesita_motivo(self):
        p = nuevo()
        with self.assertRaisesRegex(progreso.ErrorProgreso, "motivo"):
            progreso.cambiar_estado(p, "Km", "falla")
        progreso.cambiar_estado(p, "Km", "falla", motivo="cree que depende de [E]")
        self.assertEqual(progreso.buscar(p, "Km")["motivo"], "cree que depende de [E]")
        progreso.cambiar_estado(p, "Km", "comprobado")
        self.assertEqual(progreso.buscar(p, "Km")["motivo"], "")
        self.assertEqual(progreso.buscar(p, "Km")["intentos"], 2)

    def test_errores_y_avisos(self):
        p = nuevo()
        with self.assertRaisesRegex(progreso.ErrorProgreso, "no está en el mapa"):
            progreso.cambiar_estado(p, "Glucólisis", "explicado")
        with self.assertRaisesRegex(progreso.ErrorProgreso, "estado"):
            progreso.cambiar_estado(p, "Km", "entendido")
        avisos = progreso.cambiar_estado(p, "Km", "comprobado")
        self.assertTrue(any("Saturación" in a and "Vmax" in a for a in avisos))

    def test_malentendidos(self):
        p = nuevo()
        progreso.anadir_malentendido(p, "Km", "cree que Km depende de [E]")
        self.assertEqual(progreso.resolver(p, "Km"), 1)
        self.assertTrue(p["malentendidos"][0]["resuelto"])
        self.assertEqual(progreso.resolver(p, "Km"), 0)
        with self.assertRaises(progreso.ErrorProgreso):
            progreso.anadir_malentendido(p, "Km", "  ")


class TestRetomar(unittest.TestCase):
    def test_sigue_por_lo_que_falla_y_luego_por_lo_pendiente(self):
        p = nuevo()
        for c in ("Velocidad inicial", "Saturación"):
            progreso.cambiar_estado(p, c, "comprobado")
        progreso.cambiar_estado(p, "Vmax", "falla", motivo="confunde Vmax con v₀")
        sig = progreso.retomar(p, fecha="2026-12-02")
        self.assertEqual(sig["nombre"], "Vmax")
        self.assertEqual(p["sesiones"][-1], {"numero": 2, "fecha": "2026-12-02"})
        progreso.cambiar_estado(p, "Vmax", "comprobado")
        self.assertEqual(progreso.siguiente(p)["nombre"], "Km")
        self.assertEqual(progreso.buscar(p, "Vmax")["historial"][-1]["sesion"], 2)
        progreso.cambiar_estado(p, "Km", "comprobado")
        self.assertIsNone(progreso.siguiente(p))
        self.assertIn("Mapa completo", progreso.texto_ver(p))

    def test_repasar(self):
        p = nuevo()
        progreso.cambiar_estado(p, "Saturación", "falla", motivo="no ve por qué se aplana")
        progreso.cambiar_estado(p, "Vmax", "comprobado")
        progreso.cambiar_estado(p, "Km", "explicado")
        progreso.anadir_malentendido(p, "Saturación", "cree que más sustrato siempre es más velocidad")
        texto = " | ".join(progreso.repasar(p))
        self.assertIn("Saturación: no ve por qué se aplana", texto)
        self.assertIn("Vmax: comprobado, pero se apoya en Saturación", texto)
        self.assertIn("Km: explicado", texto)
        self.assertIn("Malentendido sin resolver", texto)


class TestResumen(unittest.TestCase):
    def test_html(self):
        p = nuevo(material="Apuntes <tema 4>")
        progreso.cambiar_estado(p, "Velocidad inicial", "comprobado")
        progreso.cambiar_estado(p, "Saturación", "falla", motivo="no ve por qué se aplana")
        progreso.anadir_malentendido(p, "Saturación", "cree que la curva sube siempre")
        html = progreso.generar_html(p)
        for fragmento in ("<title>Resumen: Cinética</title>", "Lo que dominas", "Qué repasar",
                          "Malentendidos detectados", "Sin resolver", "Mapa del tema", "Próxima sesión",
                          "empezar por Saturación", "Apuntes &lt;tema 4&gt;", "1 de 4 conceptos comprobados"):
            self.assertIn(fragmento, html)
        self.assertNotIn("<script", html)  # autocontenido y sin JavaScript
        self.assertNotRegex(html, r"https?://")

    def test_linea_de_ordenes(self):
        with tempfile.TemporaryDirectory() as tmp:
            j, h = str(Path(tmp) / "p.json"), str(Path(tmp) / "r.html")
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                self.assertEqual(progreso.main(["x", "crear", j, "--tema", "Recursión", "--concepto", "Caso base",
                                                "--concepto", "Pila=Caso base", "--modo", "socratico",
                                                "--fecha", "2026-12-01"]), 0)
                self.assertEqual(progreso.main(["x", "estado", j, "Caso base", "comprobado"]), 0)
                self.assertEqual(progreso.main(["x", "malentendido", j, "Pila", "cree que la llamada termina"]), 0)
                self.assertEqual(progreso.main(["x", "retomar", j, "--fecha", "2026-12-02"]), 0)
                self.assertEqual(progreso.main(["x", "resumen", j, h]), 0)
            datos = json.loads(Path(j).read_text(encoding="utf-8"))
            self.assertEqual(datos["modo"], "socratico")
            self.assertEqual(len(datos["sesiones"]), 2)
            self.assertIn("Siguiente: Pila", salida.getvalue())
            self.assertTrue(Path(h).read_text(encoding="utf-8").startswith("<!doctype html>"))
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(progreso.main(["x", "crear", j, "--tema", "Otro", "--concepto", "A"]), 1)
                self.assertEqual(progreso.main(["x", "estado", j, "Nada", "comprobado"]), 1)
            self.assertIn("ya existe", err.getvalue())


# --- errores-conceptuales.md ---------------------------------------------------------

def leer_errores() -> dict[str, list[dict]]:
    areas: dict[str, list[dict]] = {}
    area = entrada = None
    for linea in (REFERENCIAS / "errores-conceptuales.md").read_text(encoding="utf-8").splitlines():
        if linea.startswith("## "):
            area = linea[3:].strip()
            areas[area] = []
        elif linea.startswith("### ") and area:
            entrada = {"titulo": linea[4:].strip()}
            areas[area].append(entrada)
        elif entrada is not None:
            m = re.match(r"^- \*\*(.+?):\*\* (.+)$", linea)
            if m:
                entrada[m.group(1)] = m.group(2).strip()
    return areas


class TestErroresConceptuales(unittest.TestCase):
    def test_diez_por_area_con_formato(self):
        areas = leer_errores()
        for area in AREAS:
            with self.subTest(area):
                self.assertIn(area, areas)
                self.assertGreaterEqual(len(areas[area]), 10, f"{area}: {len(areas[area])} entradas")
                for e in areas[area]:
                    for campo in CAMPOS:
                        self.assertTrue(e.get(campo), f"{area} · {e['titulo']}: falta «{campo}»")
                    self.assertTrue(e["Pregunta que lo destapa"].rstrip().endswith("?"),
                                    f"{area} · {e['titulo']}: la pregunta no acaba en «?»")

    def test_titulos_unicos(self):
        titulos = [e["titulo"] for entradas in leer_errores().values() for e in entradas]
        self.assertEqual(len(titulos), len(set(titulos)))


# --- Ejemplos ----------------------------------------------------------------------------

def turnos_asistente(texto: str) -> list[str]:
    turnos, actual = [], None
    for linea in texto.splitlines():
        if linea.startswith("**Asistente:**"):
            actual = [linea]
            turnos.append(actual)
        elif linea.startswith("**Usuario:**") or linea.startswith("*["):
            actual = None
        elif actual is not None:
            actual.append(linea)
    return ["\n".join(t) for t in turnos]


class TestEjemplos(unittest.TestCase):
    PROHIBIDAS = re.compile(r"excelente pregunta|gran pregunta|muy buena pregunta|¡muy bien|¡genial|¡perfecto|"
                            r"es importante destacar|cabe mencionar|juega un papel|en resumen|"
                            r"¿lo has entendido\?|¿tiene sentido\?|¿alguna duda\?", re.I)
    EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")

    def test_tres_sesiones_con_tono(self):
        sesiones = sorted(EJEMPLOS.glob("sesion-*.md"))
        self.assertEqual(len(sesiones), 3)
        for s in sesiones:
            with self.subTest(s.name):
                turnos = turnos_asistente(s.read_text(encoding="utf-8"))
                self.assertGreater(len(turnos), 4)
                for t in turnos:
                    self.assertIsNone(self.PROHIBIDAS.search(t), t[:80])
                    self.assertIsNone(self.EMOJI.search(t), t[:80])

    def test_progreso_y_resumen_de_la_sesion_1(self):
        p = json.loads((EJEMPLOS / "progreso-cinetica-enzimatica.json").read_text(encoding="utf-8"))
        estados = {c["nombre"]: c["estado"] for c in p["conceptos"]}
        self.assertEqual(estados["Km"], "comprobado")
        self.assertEqual(progreso.buscar(p, "Km")["intentos"], 2)
        self.assertTrue(p["malentendidos"] and all(m["resuelto"] for m in p["malentendidos"]))
        self.assertIn("no_visto", estados.values())
        # El HTML del ejemplo es el que genera el script con ese JSON.
        self.assertEqual((EJEMPLOS / "resumen-cinetica-enzimatica.html").read_text(encoding="utf-8"),
                         progreso.generar_html(p))


if __name__ == "__main__":
    unittest.main()
