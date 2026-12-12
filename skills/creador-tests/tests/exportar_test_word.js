// Genera el Word del botón "Descargar test en Word" con el mismo código que usa el HTML
// (bloque <script id="logica-resultados">), para compararlo con exportar.py --formato docx.
//
// Uso: node exportar_test_word.js test.html salida.docx
"use strict";
const fs = require("fs");
const vm = require("vm");

const [html, salida] = process.argv.slice(2);
const texto = fs.readFileSync(html, "utf8");
const logica = /<script id="logica-resultados">([\s\S]*?)<\/script>/.exec(texto)[1];
const datos = JSON.parse(/<script type="application\/json" id="datos-test">([\s\S]*?)<\/script>/.exec(texto)[1]);
const contexto = { TextEncoder, Uint8Array, DataView, ArrayBuffer, Date, Math, String, JSON };
contexto.globalThis = contexto;
vm.createContext(contexto);
vm.runInContext(logica, contexto);
const R = contexto.ResultadosTest;
fs.writeFileSync(salida, R.construirTestDocx(datos, {}, new Date(2026, 11, 9, 10, 30)));
console.log(R.nombreTest(datos));
