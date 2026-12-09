// Simula un intento sobre un test generado y exporta sus resultados con el mismo
// código que usa el HTML (el bloque <script id="logica-resultados">).
//
// Uso: node exportar_intento.js test.html carpeta-salida [nombre-base]
//
// Intento fijo, en el orden del archivo: la pregunta i (desde 0) se deja en blanco si
// i % 5 == 2, se falla si i % 4 == 3 y se acierta en los demás casos. La fecha es fija
// (9/12/2026 10:30) para que las salidas sean reproducibles. Escribe <base>.docx,
// <base>.md y <base>.json (el resumen, para los tests).
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const [html, salida, base = "resultados"] = process.argv.slice(2);
const texto = fs.readFileSync(html, "utf8");
const logica = /<script id="logica-resultados">([\s\S]*?)<\/script>/.exec(texto)[1];
const datos = JSON.parse(/<script type="application\/json" id="datos-test">([\s\S]*?)<\/script>/.exec(texto)[1]);

const contexto = { TextEncoder, Uint8Array, DataView, ArrayBuffer, Date, Math, String, JSON };
contexto.globalThis = contexto;
vm.createContext(contexto);
vm.runInContext(logica, contexto);
const R = contexto.ResultadosTest;

function estadoDe(i) { return i % 5 === 2 ? "blanco" : i % 4 === 3 ? "fallo" : "acierto"; }
function respuestaMal(p) {
  if (p.tipo === "vf") return p.correcta ? "Falso" : "Verdadero";
  if (p.tipo === "huecos") return "no lo sé";
  return p.opciones[(p.correcta + 1) % p.opciones.length];
}
const intento = datos.preguntas.map((p, i) => {
  const estado = estadoDe(i);
  const respuesta = estado === "blanco" ? null
    : estado === "fallo" ? respuestaMal(p)
    : p.tipo === "vf" ? (p.correcta ? "Verdadero" : "Falso")
    : p.tipo === "huecos" ? p.correcta[0] : p.opciones[p.correcta];
  return { p, estado, respuesta };
});
const r = R.resumir(datos.meta, intento, new Date(2026, 11, 9, 10, 30));
fs.mkdirSync(salida, { recursive: true });
fs.writeFileSync(path.join(salida, base + ".docx"), R.construirDocx(r, {
  texto: "#18261f", def: "#0b6e69", ejemplo: "#3d6b1f", ojo: "#b02a1f", clave: "#6b3fa0" }));
fs.writeFileSync(path.join(salida, base + ".md"), R.markdown(r));
fs.writeFileSync(path.join(salida, base + ".json"), JSON.stringify({
  nombre: R.nombreArchivo(r), n: r.n, cuenta: r.cuenta, nota: r.notaTexto,
  estados: r.preguntas.map(q => [q.p.id, q.p.tipo, q.estado]),
  repasar: r.repasar.map(s => s.nombre), mensaje: r.mensaje }, null, 1));
console.log(R.nombreArchivo(r) + ": " + r.lineaRecuento + " · " + r.notaTexto);
