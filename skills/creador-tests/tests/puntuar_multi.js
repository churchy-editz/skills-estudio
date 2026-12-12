// Ejecuta la lógica de resultados del HTML (bloque <script id="logica-resultados">) con casos
// de varias correctas y escribe el resultado en JSON por stdout.
//
// Uso: node puntuar_multi.js test.html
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

const casos = [];
for (const modo of ["todo_o_nada", "parcial"]) {
  for (const [correctas, marcadas] of [
    [[0, 2], [0, 2]], [[0, 2], [2, 0]], [[0, 2], [0]], [[0, 2], [0, 1]], [[0, 2], [0, 1, 2]],
    [[0, 2], [1, 3]], [[0, 2], []], [[1], [1]], [[1], [1, 2]], [[0, 1, 3], [0, 1]], [[0, 1, 3], [0, 2]],
  ]) {
    const r = R.puntuarMulti(correctas, marcadas, modo);
    casos.push({ modo, correctas, marcadas, estado: r.estado, puntos: r.puntos });
  }
}
// Un intento de 4 preguntas de varias correctas en modo parcial, con penalización 1/3 (que no se aplica a estas).
const p = (id, correcta) => ({ id, tipo: "multirrespuesta", enunciado: "¿" + id + "?", opciones: ["a", "b", "c", "d"],
  correcta, explicacion: "x", seccion: "S" });
const meta = { titulo: "T", penalizacion: "1/3", correctas_por_pregunta: "1-2", puntuacion_multirrespuesta: "parcial" };
const preguntas = [p("q1", [0, 2]), p("q2", [0, 2]), p("q3", [1]), p("q4", [3])];
const marcas = [[0, 2], [0], [2], []];
const intento = preguntas.map((q, i) => {
  const r = R.puntuarMulti(q.correcta, marcas[i], "parcial");
  return { p: q, estado: r.estado, respuesta: marcas[i].length ? marcas[i].join(",") : null, marcadas: marcas[i], puntos: r.puntos };
});
const res = R.resumir(meta, intento, new Date(2026, 11, 9, 10, 30));
// El mismo intento en todo o nada (la penalización 1/3 sí resta en los fallos).
const meta2 = Object.assign({}, meta, { puntuacion_multirrespuesta: "todo_o_nada" });
const intento2 = preguntas.map((q, i) => {
  const r = R.puntuarMulti(q.correcta, marcas[i], "todo_o_nada");
  return { p: q, estado: r.estado, respuesta: null, marcadas: marcas[i], puntos: r.puntos === null ? undefined : r.puntos };
});
const res2 = R.resumir(meta2, intento2, new Date(2026, 11, 9, 10, 30));
console.log(JSON.stringify({
  casos,
  parcial: { nota: res.notaTexto, linea: res.lineaRecuento, cuenta: res.cuenta, penalizacion: res.penalizacionTexto,
    markdown: R.markdown(res) },
  todo_o_nada: { nota: res2.notaTexto, linea: res2.lineaRecuento, penalizacion: res2.penalizacionTexto },
  indicaciones: ["1-2", "1-3", "2-3"].map(c => R.indicacion({ correctas_por_pregunta: c }))
}));
