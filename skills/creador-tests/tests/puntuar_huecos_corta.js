// Ejecuta la lógica de resultados del HTML con huecos (sueltos y en texto) y respuestas cortas,
// y escribe por stdout un JSON con las correcciones, el resumen, el Markdown y un DOCX en base64.
//
// Uso: node puntuar_huecos_corta.js test.html
"use strict";
const fs = require("fs");
const vm = require("vm");

const texto = fs.readFileSync(process.argv[2], "utf8");
const logica = /<script id="logica-resultados">([\s\S]*?)<\/script>/.exec(texto)[1];
const contexto = { TextEncoder, Uint8Array, DataView, ArrayBuffer, Date, Math, String, JSON };
contexto.globalThis = contexto;
vm.createContext(contexto);
vm.runInContext(logica, contexto);
const R = contexto.ResultadosTest;

const huecos = [
  [["fibrinógeno"], "FIBRINOGENO"], [["fibrinógeno"], "  fibrinógeno. "], [["tromboxano A2", "tromboxano"], "Tromboxano"],
  [["fibrinógeno"], "fibrinojeno"], [["plasminógeno"], "plasminogenos"], [["plasmina"], "trombina"], [["VII", "7", "siete"], "7"],
  [["fibrina"], ""], [["X"], "Y"],
].map(([aceptadas, valor]) => Object.assign({ aceptadas, valor }, R.corregirHueco(aceptadas, valor)));

const pt = { id: "t1", tipo: "huecos_texto", enunciado: "a ___ b ___ c ___ d ___.", correcta: [["uno"], ["dos"], ["tres"], ["cuatro"]],
  explicacion: "x", seccion: "S" };
const textoP = R.puntuarTexto(pt, ["uno", "dos", "tes", ""], 1 / 3);

const pc = { id: "c1", tipo: "respuesta_corta", enunciado: "¿Por qué?", respuesta_modelo: "Porque A y B y C.",
  puntos_clave: ["A", "B", "C"], seccion: "S" };
const escrito = "Porque A.\nY también B, creo.";
const meta = { titulo: "T", asignatura: "Biología", penalizacion: "1/3" };
const intento = [
  { p: pt, estado: textoP.estado, respuesta: "(1) uno · (2) dos · (3) tes · (4) —", valores: ["uno", "dos", "tes", ""],
    puntos: textoP.puntos, peso: textoP.peso },
  Object.assign({ p: pc, respuesta: escrito, marcados: [0, 1] }, R.puntuarCorta(pc, escrito, [0, 1])),
  Object.assign({ p: Object.assign({}, pc, { id: "c2" }), respuesta: null, marcados: [] }, R.puntuarCorta(pc, "", [])),
  { p: { id: "h1", tipo: "huecos", enunciado: "El ___.", correcta: ["fibrinógeno"], explicacion: "x", seccion: "S" },
    estado: "fallo", respuesta: "fibrinojeno" },
];
const r = R.resumir(meta, intento, new Date(2026, 11, 9, 10, 30));
console.log(JSON.stringify({
  huecos, texto: { estado: textoP.estado, puntos: textoP.puntos, peso: textoP.peso, aciertos: textoP.aciertos,
    detalle: textoP.detalle },
  corta: ["", "algo"].map(t => [0, 1, 2, 3].map(m => R.puntuarCorta(pc, t, [0, 1, 2].slice(0, m)))),
  resumen: { nota: r.notaTexto, linea: r.lineaRecuento, penalizacion: r.penalizacionTexto, mensaje: r.mensaje,
    filas: r.preguntas.map(q => R.filasExtra(q, r.modo)) },
  markdown: R.markdown(r),
  docx: Buffer.from(R.construirDocx(r, {})).toString("base64"),
  sinHuecos: [R.sinHuecos("a ___ b"), R.sinHuecos("a ___ b ___ c")],
}));
