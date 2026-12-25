/* Diagramas técnicos en SVG inline, sin librerías. Lo incrusta scripts/insertar_diagramas.py, solo si hay diagramas.
   <figure class="diagrama" data-tipo="componentes|despliegue|clases|er|flujo" data-diagrama='{"nodos": […], "enlaces": […], "grupos": […]}'>
   - nodo: {"id", "texto", "col", "fila"} y, según el diagrama, "tipo", "estereotipo", "atributos", "metodos", "clave", "artefactos"
   - enlace: {"de", "a"} y, opcionales, "tipo", "texto", "deTexto" y "aTexto" (multiplicidades junto a cada extremo)
   - grupo: {"texto", "nodos": [ids]}: un recuadro que los rodea
   El autor da la casilla de cada nodo (col y fila, desde 1); el tamaño, el recorrido de las líneas y el sitio de las
   etiquetas los calcula el script. Los colores salen del CSS de la plantilla. */
var Diagramas = (function () {
  var T = 13, L = 18, PAD = 12, BOLA = 8, ZOCALO = 14, FONDO = 12;  // letra, interlineado, margen interior, interfaz, cubo
  var POR_DEFECTO = { componentes: "componente", despliegue: "nodo", clases: "clase", er: "entidad", flujo: "proceso" };
  var ROMBOS = { decision: 1, relacion: 1 };
  /* Remate de cada tipo de enlace: [en el origen, en el destino, discontinuo] */
  var ENLACES = {
    linea: ["", ""], flecha: ["", "abierta"], dependencia: ["", "abierta", 1], herencia: ["", "triangulo"], realizacion: ["", "triangulo", 1],
    composicion: ["rombo-lleno", ""], agregacion: ["rombo", ""], ofrece: ["", ""], usa: ["", ""]
  };

  function esc(t) { return String(t == null ? "" : t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
  function f(v) { return String(Math.round(v * 10) / 10); }
  /* Ancho aproximado, por exceso: no mide en el DOM, así sale igual en cualquier navegador y en los tests. */
  function ancho(texto) {
    return String(texto).split("").reduce(function (s, c) {
      return s + (/[ilI.,:;'|!()\[\]jtfr ]/.test(c) ? 0.38 : /[mwMW@%…—→]/.test(c) ? 0.95 : /[A-ZÁÉÍÓÚÑ0-9<>=+−]/.test(c) ? 0.7 : 0.62);
    }, 0) * T;
  }
  function envolver(texto, max) {
    var lineas = [];
    String(texto || "").split("\n").forEach(function (parrafo) {
      var actual = "";
      parrafo.split(" ").forEach(function (p) {
        if (actual && (actual + " " + p).length > max) { lineas.push(actual); actual = p; } else actual = actual ? actual + " " + p : p;
      });
      lineas.push(actual);
    });
    return lineas;
  }
  function maximo(lista) { return Math.max.apply(null, [0].concat(lista)); }

  /* ---- Tamaño de cada nodo ---- */
  function medir(n, tipo) {
    n.tipo = n.tipo || POR_DEFECTO[tipo];
    n.lineas = envolver(n.texto, ROMBOS[n.tipo] ? 16 : 24);
    n.estereo = n.estereotipo ? "«" + n.estereotipo + "»" : n.tipo === "componente" ? "«component»" : "";
    var w = maximo(n.lineas.map(ancho).concat(ancho(n.estereo))), h = (n.lineas.length + (n.estereo ? 1 : 0)) * L;
    n.cuerpo = [];
    if (n.tipo === "interfaz") { n.w = n.h = 2 * ZOCALO; return; }
    if (n.tipo === "componente") w = Math.max(w, ancho(n.estereo) + 52);
    if (n.tipo === "clase" || n.tipo === "entidad") {
      n.cuerpo = [n.atributos || [], n.metodos || []].filter(function (b, i) { return b.length || (!i && n.tipo === "clase"); });
      n.cuerpo.forEach(function (b) { w = Math.max(w, maximo(b.map(ancho))); h += b.length * L + 12; });
    }
    if (n.tipo === "nodo") (n.artefactos || []).forEach(function (a) { w = Math.max(w, ancho("«artifact» " + a) + 16); h += 32; });
    if (ROMBOS[n.tipo]) { n.w = Math.max(96, (w + 8) * 1.6); n.h = (h + 4) / (1 - (w + 8) / n.w); return; }
    n.w = Math.max(76, w + 2 * PAD + (n.tipo === "datos" ? 28 : 0) + (n.tipo === "inicio" || n.tipo === "fin" ? 12 : 0));
    n.h = Math.max(40, h + 2 * PAD);
    if (n.tipo === "nodo") { n.w += FONDO; n.h += FONDO; }
  }

  /* ---- Colocación en la rejilla ---- */
  function colocar(d) {
    var porId = {}, cols = {}, filas = {}, conGrupos = d.grupos.length > 0;
    d.nodos.forEach(function (n) {
      porId[n.id] = n;
      cols[n.col] = Math.max(cols[n.col] || 0, n.w);
      filas[n.fila] = Math.max(filas[n.fila] || 0, n.h);
    });
    function ejes(medidas, base, clave) {
      var orden = Object.keys(medidas).map(Number).sort(function (a, b) { return a - b; }), centro = {}, pos = 0;
      orden.forEach(function (k, i) {
        if (i) {
          var hueco = base;
          if (clave === "col") d.enlaces.forEach(function (e) {  // entre columnas tiene que caber el texto del enlace
            var a = porId[e.de], b = porId[e.a];
            if (Math.min(a.col, b.col) === orden[i - 1] && Math.max(a.col, b.col) === k)
              hueco = Math.max(hueco, 44 + [e.texto, e.deTexto, e.aTexto].reduce(function (s, t) { return s + (t ? ancho(t) + 6 : 0); }, 0));
          });
          pos += hueco;
        }
        centro[k] = pos + medidas[k] / 2;
        pos += medidas[k];
      });
      return centro;
    }
    var cx = ejes(cols, conGrupos ? 92 : 68, "col"), cy = ejes(filas, conGrupos ? 88 : 60, "fila");
    d.nodos.forEach(function (n) { n.x = cx[n.col] - n.w / 2; n.y = cy[n.fila] - n.h / 2; });
    d.grupos.forEach(function (g) {
      var ns = g.nodos.map(function (id) { return porId[id]; });
      g.x = Math.min.apply(null, ns.map(function (n) { return n.x; })) - 18;
      g.y = Math.min.apply(null, ns.map(function (n) { return n.y; })) - 38;
      g.w = Math.max(maximo(ns.map(function (n) { return n.x + n.w - g.x; })) + 18, ancho(g.texto) * 1.05 + 28);
      g.h = maximo(ns.map(function (n) { return n.y + n.h - g.y; })) + 18;
    });
    return porId;
  }

  /* ---- Recorrido de las líneas: se prueban varios y gana el más corto que no cruce nodos ---- */
  var DIR = { d: [1, 0], i: [-1, 0], s: [0, -1], b: [0, 1] };
  function puerto(n, lado, desp, radio) {  // redondeado: así un tramo recto tiene las dos coordenadas iguales
    return puntoDe(n, lado, desp, radio).map(function (v) { return Math.round(v * 10) / 10; });
  }
  function puntoDe(n, lado, desp, radio) {
    var cx = n.x + n.w / 2, cy = n.y + n.h / 2, v = DIR[lado];
    if (n.tipo === "interfaz") return [cx + v[0] * radio, cy + v[1] * radio];
    if (n.tipo === "datos" && v[0]) return [cx + v[0] * (n.w / 2 - 7), cy];
    return [cx + v[0] * n.w / 2 + (v[1] ? desp * n.w : 0), cy + v[1] * n.h / 2 + (v[0] ? desp * n.h : 0)];
  }
  function caminos(p, lp, q, lq) {
    var u = DIR[lp], v = DIR[lq], salida = [];
    function vale(pts) {  // sale de p y llega a q en la dirección de su lado
      var a = pts[1], b = pts[pts.length - 2];
      return (a[0] - p[0]) * u[0] + (a[1] - p[1]) * u[1] > 9 && (b[0] - q[0]) * v[0] + (b[1] - q[1]) * v[1] > 9;
    }
    if (u[0] && v[0]) {
      if (Math.abs(p[1] - q[1]) < 0.5) salida.push([p, [q[0], p[1]]]);
      else [0.5, 0.3, 0.7].forEach(function (k) { var x = p[0] + (q[0] - p[0]) * k; salida.push([p, [x, p[1]], [x, q[1]], q]); });
      if (lp === lq) [26, 44].forEach(function (k) { var x = u[0] * (Math.max(u[0] * p[0], u[0] * q[0]) + k); salida.push([p, [x, p[1]], [x, q[1]], q]); });
    } else if (u[1] && v[1]) {
      if (Math.abs(p[0] - q[0]) < 0.5) salida.push([p, [p[0], q[1]]]);
      else [0.5, 0.3, 0.7].forEach(function (k) { var y = p[1] + (q[1] - p[1]) * k; salida.push([p, [p[0], y], [q[0], y], q]); });
      if (lp === lq) [26, 44].forEach(function (k) { var y = u[1] * (Math.max(u[1] * p[1], u[1] * q[1]) + k); salida.push([p, [p[0], y], [q[0], y], q]); });
    } else salida.push([p, u[0] ? [q[0], p[1]] : [p[0], q[1]], q]);
    return salida.filter(vale);
  }
  function tramos(pts) { return pts.slice(1).map(function (p, i) { return [pts[i][0], pts[i][1], p[0], p[1]]; }); }
  /* ¿El segmento toca la caja [x0, y0, x1, y1], con un margen m? (Liang-Barsky) */
  function toca(s, b, m) {
    var dx = s[2] - s[0], dy = s[3] - s[1], t0 = 0, t1 = 1;
    var p = [-dx, dx, -dy, dy], q = [s[0] - b[0] + m, b[2] + m - s[0], s[1] - b[1] + m, b[3] + m - s[1]];
    for (var i = 0; i < 4; i++) {
      if (!p[i]) { if (q[i] < 0) return false; continue; }
      var r = q[i] / p[i];
      if (p[i] < 0) t0 = Math.max(t0, r); else t1 = Math.min(t1, r);
      if (t0 > t1) return false;
    }
    return true;
  }
  function cajaDe(n) { return [n.x, n.y, n.x + n.w, n.y + n.h]; }
  function lados(b) { return [[b[0], b[1], b[2], b[1]], [b[2], b[1], b[2], b[3]], [b[0], b[3], b[2], b[3]], [b[0], b[1], b[0], b[3]]]; }

  function trazarEnlaces(d, porId) {
    var hechos = [];
    var bordes = [].concat.apply([], d.grupos.map(function (g) { return lados(cajaDe(g)); }));
    function coste(e, pts, extra) {
      var total = extra + (pts.length - 2) * 45, ts = tramos(pts);
      ts.forEach(function (s) {
        total += Math.abs(s[2] - s[0]) + Math.abs(s[3] - s[1]);
        d.nodos.forEach(function (n) { if (toca(s, cajaDe(n), n === porId[e.de] || n === porId[e.a] ? -3 : 7)) total += 4000; });
        hechos.forEach(function (h) {
          if (!toca(s, [Math.min(h[0], h[2]), Math.min(h[1], h[3]), Math.max(h[0], h[2]), Math.max(h[1], h[3])], 5)) return;
          var paralelos = (s[0] === s[2]) === (h[0] === h[2]);
          total += paralelos ? 900 : 130;
        });
        bordes.forEach(function (h) {
          if ((s[0] === s[2]) === (h[0] === h[2]) && toca(s, [Math.min(h[0], h[2]), Math.min(h[1], h[3]), Math.max(h[0], h[2]), Math.max(h[1], h[3])], 4)) total += 600;
        });
      });
      return total;
    }
    function lejos(e) { var a = porId[e.de], b = porId[e.a]; return Math.abs(a.col - b.col) + Math.abs(a.fila - b.fila); }
    d.enlaces.slice().sort(function (a, b) { return lejos(a) - lejos(b); }).forEach(function (e) {
      var a = porId[e.de], b = porId[e.a], radio = e.tipo === "usa" ? ZOCALO : BOLA, mejor = Infinity;
      function desps(n) { return ROMBOS[n.tipo] || n.tipo === "interfaz" ? [0] : [0, -0.28, 0.28]; }
      Object.keys(DIR).forEach(function (la) {
        Object.keys(DIR).forEach(function (lb) {
          desps(a).forEach(function (da) {
            desps(b).forEach(function (db) {
              caminos(puerto(a, la, da, radio), la, puerto(b, lb, db, radio), lb).forEach(function (pts) {
                var c = coste(e, pts, (da ? 25 : 0) + (db ? 25 : 0));
                if (c < mejor) { mejor = c; e.pts = pts; e.la = la; e.lb = lb; }
              });
            });
          });
        });
      });
      if (!e.pts) { e.pts = [puerto(a, "d", 0, radio), puerto(b, "i", 0, radio)]; e.la = "d"; e.lb = "i"; }
      hechos = hechos.concat(tramos(e.pts));
    });
  }

  /* ---- Etiquetas: cada una, en el primer sitio libre ---- */
  function cajaTexto(p, texto) {
    var w = ancho(texto), x = p[2] === "end" ? p[0] - w : p[2] === "middle" ? p[0] - w / 2 : p[0];
    return [x, p[1] - 0.82 * T, x + w, p[1] + 0.26 * T];
  }
  function rotular(texto, sitios, ocupado, clase, margen) {
    if (!texto) return "";
    var mejor = sitios[0], menos = Infinity;
    sitios.forEach(function (p) {
      if (!menos) return;
      var b = cajaTexto(p, texto);
      var n = ocupado.segs.filter(function (s) { return toca(s, b, margen || 2); }).length +
        10 * ocupado.cajas.filter(function (c) { return b[0] < c[2] + 3 && b[2] > c[0] - 3 && b[1] < c[3] + 2 && b[3] > c[1] - 2; }).length;
      if (n < menos) { menos = n; mejor = p; }
    });
    ocupado.cajas.push(cajaTexto(mejor, texto));
    return txt(mejor[0], mejor[1], texto, mejor[2], clase || "rotulo");
  }
  function junto(s, distancias, desdeInicio) {  // sitios a los dos lados de un tramo
    var largo = Math.abs(s[2] - s[0]) + Math.abs(s[3] - s[1]) || 1, ux = (s[2] - s[0]) / largo, uy = (s[3] - s[1]) / largo, sitios = [];
    distancias.forEach(function (k) {
      var q = desdeInicio ? k : k * largo, x = s[0] + ux * q, y = s[1] + uy * q;
      if (ux) sitios.push([x, y - 7, desdeInicio ? (ux > 0 ? "start" : "end") : "middle"], [x, y + 16, desdeInicio ? (ux > 0 ? "start" : "end") : "middle"]);
      else sitios.push([x + 8, y + 4 + (desdeInicio ? uy * 7 : 0), "start"], [x - 8, y + 4 + (desdeInicio ? uy * 7 : 0), "end"]);
    });
    return sitios;
  }

  /* ---- Dibujo ---- */
  function txt(x, y, texto, ancla, clase) {
    return '<text x="' + f(x) + '" y="' + f(y) + '" font-size="' + T + '" text-anchor="' + (ancla || "middle") + '"' + (clase ? ' class="' + clase + '"' : "") + ">" + esc(texto) + "</text>";
  }
  function rect(x, y, w, h, clase, rx) {
    return '<rect x="' + f(x) + '" y="' + f(y) + '" width="' + f(w) + '" height="' + f(h) + '"' + (rx ? ' rx="' + f(rx) + '"' : "") + (clase ? ' class="' + clase + '"' : "") + "/>";
  }
  function linea(pts, clase, cerrada) {
    return '<path d="M' + pts.map(function (p) { return f(p[0]) + " " + f(p[1]); }).join("L") + (cerrada ? "Z" : "") + '"' + (clase ? ' class="' + clase + '"' : "") + "/>";
  }
  function dibujarNodo(n) {
    var x = n.x, y = n.y, w = n.w, h = n.h, s = '<g class="nodo ' + n.tipo + '">', cx, ty;
    if (n.tipo === "interfaz") return s + '<circle cx="' + f(x + w / 2) + '" cy="' + f(y + h / 2) + '" r="' + BOLA + '"/></g>';
    if (n.tipo === "nodo") {
      w -= FONDO; h -= FONDO; y += FONDO;
      s += linea([[x, y], [x + FONDO, y - FONDO], [x + w + FONDO, y - FONDO], [x + w, y]], "lado", 1);
      s += linea([[x + w, y], [x + w + FONDO, y - FONDO], [x + w + FONDO, y + h - FONDO], [x + w, y + h]], "lado", 1);
    }
    cx = x + w / 2;
    if (ROMBOS[n.tipo]) s += linea([[cx, y], [x + w, y + h / 2], [cx, y + h], [x, y + h / 2]], "", 1);
    else if (n.tipo === "datos") s += linea([[x + 14, y], [x + w, y], [x + w - 14, y + h], [x, y + h]], "", 1);
    else s += rect(x, y, w, h, "", n.tipo === "inicio" || n.tipo === "fin" ? h / 2 : n.tipo === "proceso" ? 6 : 0);
    if (n.tipo === "componente") {
      s += rect(x + w - 22, y + 8, 13, 15) + rect(x + w - 26, y + 11, 8, 3.5) + rect(x + w - 26, y + 17, 8, 3.5);
    }
    var bloque = (n.lineas.length + (n.estereo ? 1 : 0)) * L;
    ty = (n.cuerpo.length || n.tipo === "nodo" ? y + PAD : y + (h - bloque) / 2) + 13.5;
    if (n.estereo) { s += txt(cx, ty, n.estereo); ty += L; }
    n.lineas.forEach(function (l) { s += txt(cx, ty, l, "middle", "nombre"); ty += L; });
    n.cuerpo.forEach(function (b) {
      s += linea([[x, ty - 7], [x + w, ty - 7]]);
      ty += 11;
      b.forEach(function (l) {
        s += txt(x + PAD, ty, l, "start", (n.clave || []).indexOf(l) >= 0 ? "pk" : "");
        ty += L;
      });
      ty += 1;
    });
    if (n.tipo === "nodo") (n.artefactos || []).forEach(function (a) {
      s += rect(x + PAD, ty - 8, w - 2 * PAD, 25, "artefacto") + txt(cx, ty + 9, "«artifact» " + a);
      ty += 32;
    });
    return s + "</g>";
  }
  function remate(tipo, p, lado) {  // punta en p, mirando hacia el nodo
    if (!tipo) return "";
    var v = DIR[lado], g = function (a, b) { return [p[0] + v[0] * a - v[1] * b, p[1] + v[1] * a + v[0] * b]; };
    if (tipo === "abierta") return linea([g(10, -5), p, g(10, 5)]);
    if (tipo === "triangulo") return linea([p, g(13, -7), g(13, 7)], "hueco", 1);
    return linea([p, g(9, -5.5), g(18, 0), g(9, 5.5)], tipo === "rombo" ? "hueco" : "lleno", 1);
  }
  function zocalo(n, lado) {  // semicírculo de «usa», que abraza la bola por el lado de la línea
    var c = [n.x + n.w / 2, n.y + n.h / 2], v = DIR[lado], k = Math.cos(1.35) * ZOCALO, m = Math.sin(1.35) * ZOCALO;
    return '<path d="M' + f(c[0] + v[0] * k - v[1] * m) + " " + f(c[1] + v[1] * k + v[0] * m) + "A" + ZOCALO + " " + ZOCALO + " 0 0 0 " +
      f(c[0] + v[0] * k + v[1] * m) + " " + f(c[1] + v[1] * k - v[0] * m) + '"/>';
  }

  function dibujar(datos, tipo, titulo) {
    if (!POR_DEFECTO[tipo]) throw new Error("tipo de diagrama desconocido: " + tipo);
    var d = JSON.parse(JSON.stringify(datos));
    d.enlaces = d.enlaces || [];
    d.grupos = d.grupos || [];
    d.nodos.forEach(function (n) { medir(n, tipo); });
    d.enlaces.forEach(function (e) { e.tipo = e.tipo || (tipo === "flujo" ? "flecha" : "linea"); });
    var porId = colocar(d);
    trazarEnlaces(d, porId);

    var ocupado = { segs: [], cajas: d.nodos.map(cajaDe) }, cuerpo = "", rotulos = "";
    d.enlaces.forEach(function (e) { ocupado.segs = ocupado.segs.concat(tramos(e.pts)); });
    d.grupos.forEach(function (g) {
      ocupado.segs = ocupado.segs.concat(lados(cajaDe(g)));
      cuerpo += rect(g.x, g.y, g.w, g.h, "grupo", 10);
    });
    d.grupos.forEach(function (g) {  // el título, en la franja de arriba, donde no lo cruce ningún enlace
      var sitios = [];
      for (var x = g.x + 14; !sitios.length || x + ancho(g.texto) < g.x + g.w - 12; x += 6) sitios.push([x, g.y + 21, "start"]);
      rotulos += rotular(g.texto, sitios, ocupado, "rotulo nombre", 6);
    });
    d.enlaces.forEach(function (e) {
      var r = ENLACES[e.tipo];
      if (!r) throw new Error("tipo de enlace desconocido: " + e.tipo);
      cuerpo += '<g class="enlace">' + linea(e.pts, r[2] ? "punteado" : "") + remate(r[0], e.pts[0], e.la) + remate(r[1], e.pts[e.pts.length - 1], e.lb);
      if (e.tipo === "usa") cuerpo += porId[e.a].tipo === "interfaz" ? zocalo(porId[e.a], e.lb) : zocalo(porId[e.de], e.la);
      cuerpo += "</g>";
    });
    d.nodos.forEach(function (n) { cuerpo += dibujarNodo(n); });

    /* Primero lo que tiene menos sitios posibles: extremos, interfaces y, al final, el texto de los enlaces. */
    d.enlaces.forEach(function (e) {
      var ts = tramos(e.pts), u = ts[ts.length - 1], r = ENLACES[e.tipo];
      rotulos += rotular(e.deTexto, junto(ts[0], r[0] ? [22, 28, 34] : [6, 12, 20], true), ocupado);
      rotulos += rotular(e.aTexto, junto([u[2], u[3], u[0], u[1]], r[1] ? [17, 23, 30] : [6, 12, 20], true), ocupado);
    });
    d.nodos.forEach(function (n) {
      if (n.tipo !== "interfaz") return;
      var x = n.x + n.w / 2, y = n.y + n.h / 2;
      rotulos += rotular(n.texto, [[x, y + 30, "middle"], [x, y - 21, "middle"], [x + 20, y + 4, "start"], [x - 20, y + 4, "end"],
        [x + 18, y + 24, "start"], [x - 18, y + 24, "end"], [x + 18, y - 16, "start"], [x - 18, y - 16, "end"]], ocupado);
    });
    d.enlaces.forEach(function (e) {
      var sitios = [];
      tramos(e.pts).sort(function (a, b) { return Math.hypot(b[2] - b[0], b[3] - b[1]) - Math.hypot(a[2] - a[0], a[3] - a[1]); })
        .forEach(function (s) { sitios = sitios.concat(junto(s, [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8])); });
      rotulos += rotular(e.texto, sitios, ocupado);
    });

    /* Lienzo: todo lo dibujado, con un margen */
    var cajas = ocupado.cajas.concat(ocupado.segs.map(function (s) { return [Math.min(s[0], s[2]), Math.min(s[1], s[3]), Math.max(s[0], s[2]), Math.max(s[1], s[3])]; }));
    var x0 = Math.min.apply(null, cajas.map(function (c) { return c[0]; })) - 8, y0 = Math.min.apply(null, cajas.map(function (c) { return c[1]; })) - 8;
    var w = Math.max.apply(null, cajas.map(function (c) { return c[2]; })) + 8 - x0, h = Math.max.apply(null, cajas.map(function (c) { return c[3]; })) + 8 - y0;
    return '<svg viewBox="' + [x0, y0, w, h].map(f).join(" ") + '" width="' + f(w) + '" style="--w:' + f(w) + 'px" role="img" aria-label="' +
      esc(titulo || "Diagrama") + '">' + cuerpo + rotulos + "</svg>";
  }
  return { dibujar: dibujar };
})();

if (typeof document !== "undefined") document.querySelectorAll("figure.diagrama").forEach(function (fig) {
  var pie = fig.querySelector("figcaption"), texto = fig.querySelector("details.en-texto");
  try {
    fig.insertAdjacentHTML("afterbegin", Diagramas.dibujar(JSON.parse(fig.dataset.diagrama), fig.dataset.tipo, pie ? pie.textContent.trim() : ""));
  } catch (e) {  /* sin dibujo: se abre la versión en texto */
    if (texto) texto.open = true;
  }
});
