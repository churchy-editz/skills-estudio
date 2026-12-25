# Estructuras según el contenido

Cada sección se maqueta según el tipo de contenido que tiene, no según una plantilla. Las clases y su CSS completo están en `assets/plantilla-base.html`; aquí va el HTML mínimo, el CSS esencial y cómo queda en Word. El CSS de las plantillas no se amplía ni se redefine en un segundo bloque: solo cambia la paleta.

`scripts/html_a_docx.py` solo reconoce estas clases. Cualquier otra se convierte en texto normal (no se pierde contenido, pero sí la forma).

| Contenido | Estructura | Clase |
|---|---|---|
| Proceso, procedimiento, algoritmo | Pasos numerados | `ol.pasos` |
| Hechos con fecha, evolución | Línea de tiempo | `ol.linea-tiempo` |
| Conceptos parecidos que se confunden | Tabla comparativa | `table.comparativa` |
| Clasificación, tipos, jerarquía | Árbol | `ul.arbol` |
| Causas y consecuencias, mecanismo | Cadena de flechas | `ol.cadena` |
| Teoría densa para memorizar | Cornell | `div.cornell` |
| Reglas o convenciones que se suelen romper | Tabla bien / mal | `table.bien-mal` |
| Diagramas UML, entidad-relación o de flujo | Diagrama técnico | `figure.diagrama` |
| Lo que cae en el examen (solo con exámenes del usuario) | Qué pide el examen | `.caja.examen` |
| Ejercicios para el alumno (siempre) | Practica tú | `section.practica` |
| Asignatura de problemas (examen de ejercicios) | Examen de problemas | `assets/plantilla-problemas.html` |

## Pasos numerados

Cuándo: hay un orden y saltarse un paso cambia el resultado (fases de un proceso biológico, procedimiento administrativo, resolución de un problema tipo).

```html
<ol class="pasos">
  <li><span class="paso-titulo">Vasoconstricción.</span> El vaso se contrae.</li>
  <li><span class="paso-titulo">Tapón plaquetario.</span> Las plaquetas se pegan al colágeno.</li>
</ol>
```

```css
ol.pasos { list-style: none; counter-reset: paso; display: grid; gap: .65rem; padding: 0; }
ol.pasos > li { counter-increment: paso; position: relative; padding: .95rem 1.15rem .95rem 4.1rem;
  border-radius: var(--r-control); background: var(--papel); box-shadow: var(--sombra); }
ol.pasos > li::before { content: counter(paso); position: absolute; left: 1rem;
  width: 2.1rem; height: 2.1rem; border-radius: 50%; background: var(--c-def); color: var(--sobre); }
```

En Word: lista numerada (estilo "Lista con números"), que empieza en 1 en cada bloque. El título del paso va en negrita y el detalle en la línea siguiente.

## Línea de tiempo

Cuándo: lo que importa es el orden en el tiempo y las fechas son evaluables. Máximo una idea por hito; si un hito necesita un párrafo, va después en una sección propia.

```html
<ol class="linea-tiempo">
  <li><span class="fecha">20 nov 1975</span> Muere Franco.</li>
  <li><span class="fecha">15 jun 1977</span> Primeras elecciones libres desde 1936.</li>
</ol>
```

```css
ol.linea-tiempo { list-style: none; border-radius: var(--r-tarjeta); background: var(--papel); box-shadow: var(--sombra); }
ol.linea-tiempo > li { position: relative; padding-left: 1.5rem; border-left: 3px solid …; }
ol.linea-tiempo > li::before { /* punto sobre la línea */ }
.fecha { display: block; font-weight: 700; color: var(--c-def); }
```

En Word: tabla de dos columnas (Fecha | Hecho) con la fila de cabecera sombreada. La línea vertical y los puntos se pierden; el orden y las fechas no.

## Tabla comparativa

Cuándo: dos o más conceptos que el alumno suele mezclar (mitosis y meiosis, dolo y culpa, ser y estar). Las filas son los criterios de comparación; las columnas, los conceptos. Si solo hay un criterio, sobra la tabla: basta una frase.

```html
<table class="comparativa">
  <thead><tr><th></th><th>Primaria</th><th>Secundaria</th></tr></thead>
  <tbody>
    <tr><th>Qué forma</th><td>Tapón de plaquetas</td><td>Red de fibrina</td></tr>
  </tbody>
</table>
```

```css
table { width: 100%; border-collapse: separate; border-spacing: 0; overflow: hidden;
  border-radius: var(--r-control); background: var(--papel); box-shadow: var(--sombra); }
thead th { background: var(--banda); color: var(--sobre-banda); }
```

Con más de 4 columnas, la tabla va dentro de `<div class="scroll">`: la página no tiene scroll horizontal y, sin ese contenedor, lo que no quepa se corta.

En Word: tabla con bordes y la cabecera sombreada y en negrita. Se mantiene igual.

## Árbol (clasificación)

Cuándo: hay categorías y subcategorías (tipos de tejidos, clases de contratos, géneros literarios). Más de tres niveles se lee mal: partir en dos árboles.

```html
<ul class="arbol">
  <li><strong>Tejidos</strong>
    <ul>
      <li>Epitelial</li>
      <li>Conectivo
        <ul><li>Óseo</li><li>Sanguíneo</li></ul>
      </li>
    </ul>
  </li>
</ul>
```

```css
ul.arbol, ul.arbol ul { list-style: none; padding: 0; }
ul.arbol ul { margin-left: .5rem; padding-left: 1rem; border-left: 2px solid color-mix(in srgb, var(--c-def) 35%, var(--papel)); }
ul.arbol ul > li::before { content: "— "; color: var(--c-def); }
```

En Word: lista con viñetas anidada (niveles 1, 2 y 3). Se pierden las líneas verticales; la jerarquía se ve por la sangría.

## Cadena causa → efecto

Cuándo: cada elemento provoca el siguiente (cascada de la coagulación, causas de una guerra, efecto de una subida de tipos de interés). Si las causas no están encadenadas sino en paralelo, usar una lista normal.

```html
<ol class="cadena">
  <li>Factor X activado</li>
  <li>Protrombina → trombina</li>
  <li>Fibrinógeno → fibrina</li>
</ol>
```

```css
ol.cadena { list-style: none; display: grid; gap: 1.7rem; padding: 0; }
ol.cadena > li { position: relative; padding: .7rem 1rem; border-radius: var(--r-control); text-align: center;
  background: var(--papel); box-shadow: var(--sombra); }
ol.cadena > li:not(:last-child)::after { content: "↓"; position: absolute; left: 50%; bottom: -1.65rem; }
```

En Word: lista numerada. Las flechas se pierden; el número marca el orden de la cadena. Dentro de un elemento se puede escribir "→" como texto y sí se conserva.

## Cornell

Cuándo: teoría densa sin un orden claro (un tema de filosofía, un bloque de derecho) que hay que memorizar y luego poder recitar. La columna izquierda son preguntas que el propio alumno se haría; la derecha, la respuesta breve. Abajo, una síntesis de dos o tres frases.

```html
<div class="cornell">
  <div class="fila">
    <div class="pregunta">¿Qué es el imperativo categórico?</div>
    <div class="notas">Un mandato moral que vale sin condiciones.</div>
  </div>
  <div class="sintesis"><strong>Síntesis:</strong> …</div>
</div>
```

```css
.cornell .fila { display: grid; grid-template-columns: 30% 1fr; }
.cornell .pregunta { font-weight: 650; background: color-mix(in srgb, var(--c-clave) var(--tinte), var(--papel)); }
```

En Word: tabla de dos columnas, preguntas a la izquierda con fondo de color, y una última fila a todo el ancho con la síntesis.

## Practica tú

Cuándo: siempre, en los tres formatos (teoría, problemas y mixto). Al final del documento o, si tiene varios temas largos, al final de cada tema. De 2 a 4 ejercicios o preguntas, con la solución plegada.

- Si el material trae ejercicios sin resolver, se usan esos. Si no trae, o ya están resueltos en los apuntes, se crean y se marcan como propuestos.
- En teoría: preguntas que obliguen a razonar (ordenar, explicar un caso, predecir qué pasa si falta algo), no "¿qué es…?". En problemas: el mismo tipo que los resueltos, con otros datos.
- El enunciado lleva su procedencia y la solución, la suya: un ejercicio del material puede tener una solución propuesta.
- No cuenta para la extensión.

```html
<section class="practica" id="practica">
  <h2>Practica tú</h2>
  <p>Intenta cada uno antes de abrir la solución.</p>
  <div class="reto">
    <h3>1. Un paciente sin vitamina K</h3>
    <span class="procedencia propuesta">Propuesta (no está en el material)</span>
    <p>Enunciado.</p>
    <details><summary>Ver solución</summary>
      <span class="procedencia propuesta">Propuesta (no está en el material)</span>
      <p>Solución.</p>
    </details>
  </div>
</section>

<section class="soluciones"><h2>Soluciones</h2></section>
```

`section.soluciones` va una sola vez, al final del documento, vacía y con su `<h2>`. En pantalla no se ve. Al imprimir, el script de la plantilla copia ahí las soluciones, en página aparte, y las de arriba desaparecen; si el navegador no ejecuta scripts, salen desplegadas debajo de cada ejercicio. Con dos secciones "Practica tú", la segunda cambia el `id` y numera los ejercicios de seguido.

En Word: cada ejercicio con su enunciado y la nota "Solución: al final, en «Soluciones»"; las soluciones, en una sección aparte que empieza en página nueva.

Un `<details>` fuera de "Practica tú" también vale (por ejemplo, una demostración larga). En papel y en Word sale desplegado en su sitio, y si es una solución lleva su procedencia.

## Etiquetas de procedencia

Cuándo: en cada caja Ejemplo, en cada solución (la hoja del formato de problemas y las de "Practica tú") y en cada enunciado de "Practica tú". Dicen de dónde sale, para que el alumno sepa de qué puede fiarse en el examen.

| Etiqueta | Clase | Cuándo |
|---|---|---|
| Solución oficial · examen de junio de 2024 | `oficial` | La publicó el profesor o el tribunal, y está en lo que ha dado el usuario. Tras el "·", siempre de dónde sale |
| Del material | `material` | El ejemplo, el enunciado o la solución están en la fuente. Se puede concretar: "Del material · ejercicio de clase" |
| Propuesta (no está en el material) | `propuesta` | La ha escrito el asistente: soluciones y ejercicios |
| Ejemplo añadido | `anadido` | Ejemplo que ha puesto el asistente para explicar algo |

```html
<div class="caja ejemplo">
  <span class="etiqueta">Ejemplo</span> <span class="procedencia material">Del material</span>
  <p>…</p>
</div>
<div class="hoja">
  <span class="procedencia propuesta">Propuesta (no está en el material)</span>
  <p>…</p>
</div>
```

- Nada se presenta como oficial sin serlo. Con la duda, "Propuesta".
- Que el enunciado sea de examen no hace oficial la solución: si el usuario solo dio el enunciado, la solución es propuesta.
- El texto de la etiqueta no cambia, solo lo que va tras el "·".

En Word: una línea en cursiva bajo la etiqueta de la caja.

## Qué pide el examen

Cuándo: SOLO si el usuario aporta exámenes anteriores o cuenta cómo son. Sin exámenes no se pone, ni con un "suele caer".

Va al principio, tras la cabecera y el índice (en el formato de problemas, antes de la tabla de decisión). Dice qué ejercicio o tipo de pregunta cae, cuántos puntos vale y cómo ha cambiado con los años. Una caja por documento.

```html
<div class="caja examen">
  <span class="etiqueta">Qué pide el examen</span>
  <p>El ejercicio 2, siempre: un diagrama de componentes. Desde 2023 lleva una segunda parte.</p>
  <table>
    <thead><tr><th>Examen</th><th>Diagrama</th><th>Segunda parte</th></tr></thead>
    <tbody><tr><th>Junio de 2023</th><td>4 puntos</td><td>Operaciones de una interfaz, 2 puntos</td></tr></tbody>
  </table>
</div>
```

- Una fila por examen. Lo que no se sabe (los puntos, por ejemplo) se deja como "no consta".
- Si solo hay un examen, no se habla de evolución: "en el de 2024 cayó…".
- No va en la leyenda ni cuenta para el límite de cajas.

En Word: caja con el color de Dato clave y su tabla dentro.

## Tabla bien / mal

Cuándo: el material tiene reglas o convenciones que se suelen romper (notación, nombres, sintaxis, unidades, redacción, ortografía). No sirve para comparar dos conceptos válidos: eso es la tabla comparativa.

```html
<table class="bien-mal">
  <thead><tr><th>Regla</th><th>Bien</th><th>Mal</th></tr></thead>
  <tbody>
    <tr><th>La ruta nombra recursos, no acciones</th><td>GET /libros</td><td>GET /verLibros</td></tr>
  </tbody>
</table>
```

- Siempre esas tres columnas, en ese orden. Una regla por fila y un ejemplo corto en cada celda: el mismo caso, bien y mal escrito.
- El "Mal" es un fallo que alguien cometería, no un disparate. Si el ejemplo no está en la fuente, se dice debajo de la tabla.

En Word: tabla normal con las mismas columnas (sin el fondo verde y rojo; las cabeceras ya lo dicen).

## Diagramas técnicos

Cuándo: la asignatura los usa y el alumno tiene que leerlos o dibujarlos (diseño de software, bases de datos, programación, redes). Si basta con una lista o una cadena de flechas, sobra el diagrama.

El HTML lleva los datos en `data-diagrama` (JSON) y el script de `assets/diagramas.js` dibuja el SVG, sin librerías. No va en las plantillas: al terminar el HTML,

`python scripts/insertar_diagramas.py apuntes-<tema>.html`

lo incrusta si hay diagramas. Sin código, se copia el archivo dentro de `<script id="diagramas">…</script>`, antes de `</body>`.

Cada figura tiene cuatro partes obligatorias: `data-tipo`, `data-diagrama`, `figcaption` (que es también el `aria-label` del SVG) y `details.en-texto`, con una lista o una tabla que nombre todos los elementos y diga cómo se unen.

**Nodos:** `id`, `texto`, `col` y `fila` (la casilla, desde 1; dos nodos no comparten casilla).
**Enlaces:** `de`, `a` y, opcionales, `tipo`, `texto`, `deTexto` y `aTexto` (lo que va junto a cada extremo: multiplicidades, cardinalidades).
**Grupos** (opcional): `texto` y `nodos`, un recuadro discontinuo que los rodea.
Tamaños, recorrido de las líneas y sitio de las etiquetas los calcula el script.

| `data-tipo` | `tipo` de nodo (el primero, por defecto) | Otros campos del nodo | `tipo` de enlace |
|---|---|---|---|
| `componentes` | `componente`, `interfaz` (bola) | `estereotipo` | `ofrece` (línea a la bola), `usa` (semicírculo), `dependencia` |
| `despliegue` | `nodo` (cubo) | `estereotipo`, `artefactos` | `linea`, con el protocolo en `texto` |
| `clases` | `clase` | `estereotipo`, `atributos`, `metodos` | `linea`, `herencia`, `realizacion`, `composicion`, `agregacion`, `dependencia` |
| `er` | `entidad`, `relacion` (rombo) | `atributos`, `clave` (los que se subrayan) | `linea`, con la cardinalidad en `deTexto` o `aTexto` |
| `flujo` | `proceso`, `inicio`, `fin`, `decision`, `datos` | | `flecha`, con "sí" o "no" en `texto` |

En `herencia` y `realizacion`, `de` es la clase hija y `a`, la madre o la interfaz. En `composicion` y `agregacion`, `de` es el todo (donde va el rombo).

Componentes:

```html
<figure class="diagrama" data-tipo="componentes" data-diagrama='{
  "nodos": [
    {"id": "app", "texto": "App", "col": 1, "fila": 1},
    {"id": "api", "tipo": "interfaz", "texto": "API Pedidos", "col": 2, "fila": 1},
    {"id": "pedidos", "texto": "Pedidos", "col": 3, "fila": 1}
  ],
  "enlaces": [{"de": "app", "a": "api", "tipo": "usa"}, {"de": "pedidos", "a": "api", "tipo": "ofrece"}],
  "grupos": [{"texto": "Servidor", "nodos": ["pedidos"]}]
}'>
  <figcaption>La app usa la API que ofrece Pedidos.</figcaption>
  <details class="en-texto"><summary>El diagrama en texto</summary>
    <ul><li><strong>App</strong>: usa API Pedidos.</li><li><strong>Pedidos</strong> (en el servidor): ofrece API Pedidos.</li></ul>
  </details>
</figure>
```

Despliegue:

```html
<figure class="diagrama" data-tipo="despliegue" data-diagrama='{
  "nodos": [
    {"id": "m", "texto": "Móvil", "estereotipo": "device", "col": 1, "fila": 1, "artefactos": ["app.apk"]},
    {"id": "s", "texto": "Servidor web", "estereotipo": "server", "col": 2, "fila": 1, "artefactos": ["pedidos.jar"]},
    {"id": "b", "texto": "Base de datos", "col": 2, "fila": 2}
  ],
  "enlaces": [{"de": "m", "a": "s", "texto": "HTTPS"}, {"de": "s", "a": "b", "texto": "TCP/IP"}]
}'>
  <figcaption>Dónde se instala cada parte.</figcaption>
  <details class="en-texto"><summary>El diagrama en texto</summary>
    <ul><li><strong>Móvil</strong> (app.apk): habla con Servidor web por HTTPS.</li><li><strong>Servidor web</strong> (pedidos.jar): habla con Base de datos por TCP/IP.</li></ul>
  </details>
</figure>
```

Clases:

```html
<figure class="diagrama" data-tipo="clases" data-diagrama='{
  "nodos": [
    {"id": "u", "texto": "Usuario", "estereotipo": "abstract", "col": 1, "fila": 1, "atributos": ["correo: String"]},
    {"id": "c", "texto": "Cliente", "col": 1, "fila": 2, "metodos": ["comprar(carrito)"]},
    {"id": "p", "texto": "Pedido", "col": 2, "fila": 2, "atributos": ["fecha: Date"]},
    {"id": "l", "texto": "Línea", "col": 2, "fila": 3, "atributos": ["cantidad: int"]}
  ],
  "enlaces": [
    {"de": "c", "a": "u", "tipo": "herencia"},
    {"de": "c", "a": "p", "texto": "hace", "deTexto": "1", "aTexto": "0..*"},
    {"de": "p", "a": "l", "tipo": "composicion", "deTexto": "1", "aTexto": "1..*"}
  ]
}'>
  <figcaption>Clases de un pedido.</figcaption>
  <details class="en-texto"><summary>El diagrama en texto</summary>
    <ul><li><strong>Usuario</strong> (abstracta): correo.</li><li><strong>Cliente</strong>: hereda de Usuario; hace de 0 a muchos pedidos.</li><li><strong>Pedido</strong>: fecha; se compone de una o más líneas.</li><li><strong>Línea</strong>: cantidad.</li></ul>
  </details>
</figure>
```

Entidad-relación:

```html
<figure class="diagrama" data-tipo="er" data-diagrama='{
  "nodos": [
    {"id": "c", "texto": "CLIENTE", "col": 1, "fila": 1, "atributos": ["dni", "nombre"], "clave": ["dni"]},
    {"id": "h", "tipo": "relacion", "texto": "hace", "col": 2, "fila": 1},
    {"id": "p", "texto": "PEDIDO", "col": 3, "fila": 1, "atributos": ["numero", "fecha"], "clave": ["numero"]}
  ],
  "enlaces": [{"de": "c", "a": "h", "deTexto": "1"}, {"de": "h", "a": "p", "aTexto": "N"}]
}'>
  <figcaption>Un cliente hace muchos pedidos.</figcaption>
  <details class="en-texto"><summary>El diagrama en texto</summary>
    <ul><li><strong>CLIENTE</strong>: dni (clave), nombre.</li><li><strong>PEDIDO</strong>: numero (clave), fecha.</li><li>CLIENTE hace PEDIDO: 1 a N.</li></ul>
  </details>
</figure>
```

Flujo:

```html
<figure class="diagrama" data-tipo="flujo" data-diagrama='{
  "nodos": [
    {"id": "i", "tipo": "inicio", "texto": "Inicio", "col": 1, "fila": 1},
    {"id": "n", "tipo": "datos", "texto": "Leer n", "col": 1, "fila": 2},
    {"id": "q", "tipo": "decision", "texto": "¿n es par?", "col": 1, "fila": 3},
    {"id": "a", "texto": "Dividir entre 2", "col": 1, "fila": 4},
    {"id": "b", "texto": "Sumar 1", "col": 2, "fila": 3},
    {"id": "f", "tipo": "fin", "texto": "Fin", "col": 1, "fila": 5}
  ],
  "enlaces": [
    {"de": "i", "a": "n"}, {"de": "n", "a": "q"}, {"de": "q", "a": "a", "texto": "sí"},
    {"de": "q", "a": "b", "texto": "no"}, {"de": "a", "a": "f"}, {"de": "b", "a": "f"}
  ]
}'>
  <figcaption>Qué se hace con n según sea par o impar.</figcaption>
  <details class="en-texto"><summary>El diagrama en texto</summary>
    <ol><li>Inicio. Leer n.</li><li>¿n es par? Sí: Dividir entre 2. No: Sumar 1.</li><li>Fin.</li></ol>
  </details>
</figure>
```

- Mejor alto que ancho: hasta 3 o 4 columnas caben sin desplazar; en el móvil, la figura se desplaza por dentro.
- Más de unos 12 nodos no se leen: partir en dos diagramas.
- Un apóstrofo dentro del JSON se escribe `&#39;`, porque el atributo va entre comillas simples.
- La notación es la del profesor. Si en su material usa otra (Chen, pata de gallo), se dice en el pie qué cambia.

En Word y al imprimir sin scripts: el pie y la versión en texto. Al imprimir con el SVG, la versión en texto se omite.

## Índice en píldoras

Barra fija arriba al hacer scroll, con desplazamiento horizontal en el móvil. Va justo después de la cabecera (en el formato de problemas, después de la tabla de decisión). Con dos o más secciones, un enlace por `<h2 id="…">`, con textos de una a cuatro palabras. Con una sola sección no se pone.

```html
<nav class="tipos" aria-label="Secciones">
  <a href="#fases">Las cuatro fases</a>
  <a href="#cadena">La cadena</a>
</nav>
```

`nav.tipos` es solo de pantalla: ni se imprime ni pasa a Word. En los navegadores que admiten `:target-current`, la sección que se está leyendo sale marcada; en el resto, la barra funciona igual sin la marca.

En documentos de más de 30 páginas se usa `nav.indice`, con el mismo aspecto en pantalla, que sí se imprime (como lista) y pasa a Word:

```html
<nav class="indice" aria-label="Índice">
  <h2>Índice</h2>
  <ol><li><a href="#tema-1">Tema 1. …</a></li></ol>
</nav>
<section id="tema-1"><h2>Tema 1. …</h2> …</section>
```

El `<h2>` del índice no se ve en pantalla: es para Word y los lectores de pantalla. En Word: lista numerada con los títulos (sin enlaces). Los títulos usan estilos de título, así que Word puede generar un índice automático con Referencias > Tabla de contenido.

## Patrones de uso probados

Decisiones que funcionaron en apuntes reales. Combinan las estructuras de arriba con las cajas.

### Ejemplo con valores de la fuente → tabla dentro de la caja Ejemplo

Cuándo: la fuente trae un caso concreto con datos (un diagrama con valores, una traza, un antes y un después).
- Pasar el caso a una tabla pequeña dentro de `.caja.ejemplo`: una fila por caso y una columna por cada valor que se compara (por ejemplo, "antes" y "después"). Las celdas sin valor se marcan con "(vacío)", no se dejan en blanco.
- Debajo de la tabla, una frase sobre qué se hace con cada columna. Sin ella, la tabla es un dibujo y no se entiende para qué sirve.
- Si esas columnas se usan después en otras secciones, cerrar con un `p.porque` que diga qué sección usa cada columna.

### Pares de conceptos que se confunden → tabla con filas de criterio

Cuándo: la fuente presenta dos variantes de lo mismo (dos clases, dos técnicas, dos niveles).
- Filas de criterio ordenadas de la situación a la acción, elegidas según la asignatura. Ejemplos: técnico → qué es / cuándo se usa / cómo funciona / qué pasa si falla; historia → cuándo / quién / causas / consecuencias; lengua → definición / rasgos / ejemplo / con qué se confunde.
- Celdas de una frase corta. Si una celda necesita un párrafo, ese criterio va en texto debajo de la tabla.
- No repetir en la tabla una fila que ya se desarrolla en su propia sección más abajo. Se queda en la sección.
- Un mismo tema puede tener varias tablas así, una por par.

### Clasificación de dos o tres elementos → árbol corto como mapa

Cuándo: la fuente enumera las piezas que se explican en las secciones siguientes ("instrumentos", "tipos", "fases").
- Un `ul.arbol` de un solo nivel, con la categoría en negrita y sus elementos debajo. Hace de mapa: el lector sabe qué viene.
- Las definiciones no van en el árbol, sino en cada sección.

### Procedimiento con alternativas dentro de un paso → paso único con "de dos maneras"

Cuándo: un paso de un proceso se puede hacer de varias formas.
- Mantener `ol.pasos` con los pasos reales. Las alternativas van dentro del mismo paso, en una frase ("de dos maneras: A o B"), sin sublistas. Si fueran subpasos, parecería que hay que hacer las dos.

### Lista de campos o atributos → lista simple, sin caja

Cuándo: la fuente enumera lo que contiene algo (campos de un registro, partes de un documento, requisitos).
- Lista normal con un elemento por línea. Las abreviaturas que se van a usar después se definen aquí, entre paréntesis.
- No va en caja: no es una definición ni un dato suelto, y una caja con seis viñetas pesa demasiado.

## Qué formato según el tipo de asignatura

El formato se elige por el tipo de asignatura y de material, no por defecto. Lo normal son los formatos de arriba (condensado, pasos, Cornell…); el de examen de problemas solo cuando el examen es de resolver ejercicios.

| Tipo de asignatura | Formato recomendado | Por qué | Ejemplos |
|---|---|---|---|
| De teoría o memoria | Los de arriba, según el contenido de cada sección; tabla bien / mal si hay normas de redacción, ortografía o cita | El examen pide explicar, definir o recitar: la estructura tiene que seguir al contenido | Historia, biología descriptiva, derecho, lengua, filosofía |
| De problemas o cálculo | Examen de problemas (`assets/plantilla-problemas.html`), con gráficas; tabla bien / mal para notación y unidades; diagramas de flujo en programación | El examen pide elegir un método y aplicarlo: lo que más puntúa es la decisión y la forma de entregar la solución | Matemáticas, estadística, física, química de cálculos, economía con ejercicios, programación con ejercicios tipo |
| Mixta | Por secciones, en el mismo documento: teoría con el formato habitual y los bloques de ejercicios con el de problemas | Cada parte se examina de una forma distinta | Bioquímica (rutas y cálculos), bases de datos (teoría y SQL), física con conceptos y problemas |
| De diseño técnico | Los de arriba, con el diagrama en el centro de cada caso: diagramas técnicos (componentes, despliegue, clases, ER, flujo) y tabla bien / mal para las convenciones | El examen pide dibujar o leer un modelo y justificarlo | Diseño de software, modelado de bases de datos, redes, análisis de sistemas |

En todos: "Practica tú" al final y etiquetas de procedencia en ejemplos y soluciones. "Qué pide el examen", al principio y solo si el usuario aporta exámenes.

Señales para decidir:
- proporción de fórmulas y de ejercicios resueltos en el material;
- si hay exámenes anteriores y traen problemas;
- lo que diga el usuario ("es de problemas", "es todo teoría").

Si no está claro, se pregunta en la misma pregunta inicial de extensión, en una línea: "¿Es más de teoría, de problemas o mixta?".

## Formato "examen de problemas"

Cuándo: asignaturas de problemas o cálculo (tabla anterior). Parte de `assets/plantilla-problemas.html`, que ya trae el CSS, el script de las gráficas y el del plan de hoy. Usa la misma paleta, el mismo tono y las mismas cajas que el resto.

Orden fijo del documento:

1. **Tabla de decisión** arriba (`table.decision`): qué método o fórmula usar según los datos que te dan, que es la decisión que resuelve medio examen. Columnas: te preguntan por… / lo que sabes / qué usas / resultado o distribución. Una fila por situación de examen, no por fórmula.
2. **Navegación fija por tipo de ejercicio** (`nav.tipos`), no por tema: el alumno busca "el de encuentros", no "el tema 1".
3. **Teoría**: cada tema (`div.tema`) en el mismo orden:
   - caja **La idea** (`.caja.idea`): una frase y una analogía cotidiana marcada (`p.analogia`);
   - el porqué de cada fórmula (`p.porque`): por qué ese divisor, ese signo o ese término, y no otro;
   - la fórmula destacada (`p.formula`; varias fórmulas, separadas por espacios dobles);
   - un ejemplo pequeño con números (`.caja.ejemplo`), con su procedencia;
   - tabla resumen del tema (`table.resumen`).
4. **Ejercicios por tipo** (`article.ejercicio`, con `id` para la navegación), cada uno con:
   - etiqueta (`span.etiqueta-ej`): tema · frecuencia en exámenes anteriores si el usuario los aporta ("cae en 3 de 4 ordinarios") · puntuación si se conoce. Sin exámenes anteriores no hay frecuencia: se escribe "ejercicio de ejemplo", nunca una frecuencia inventada;
   - enunciado en caja (`div.enunciado`), con su origen si es de examen ("Ordinaria 2024");
   - solución en la **hoja** (`div.hoja`, fondo rayado con margen), que empieza por su etiqueta de procedencia y va escrita como se entrega en el examen: datos, planteamiento, cálculos (`p.apartado` para cada apartado), resultado resaltado (`span.resultado`) y conclusión en palabras del enunciado (`p.conclusion`);
   - caja **Ojo** con el error típico de ese tipo de ejercicio.
5. **Gráficas**, solo cuando el examen las pida (regiones críticas, x–t, v–t, dispersión, trayectorias): `figure.grafica` con los datos en `data-series` y el SVG lo dibuja el script de la plantilla, sin librerías. Debajo, siempre, la tabla de datos (accesible, imprimible y lo que llega a Word).
   Tres tipos, con `data-tipo` (los dibuja el mismo script; cada uno es una función que devuelve el SVG):
   - `lineas` (por defecto): `data-series='[{"nombre":"A","puntos":[[x,y],…],"relleno":false}]'`. Para x–t, v–t, trayectorias.
   - `dispersion`: solo puntos, `data-puntos='[[x,y],…]'`, y una recta opcional `data-recta='[a,b]'` (y = a + b·x). Para medidas de laboratorio o regresión.
   - `region`: curva con una o dos zonas sombreadas y una marca vertical con etiqueta. La curva sale de una función (`data-f="Math.exp(-x*x/2)"` con `data-desde` y `data-hasta`) o de `data-puntos`; las zonas, de `data-regiones='[[a,b],[c,d]]'`; la marca, de `data-marca='{"x":1.73,"texto":"t = 1,73"}'`. Para regiones críticas, áreas bajo v–t, integrales.
   Las etiquetas (nombre de cada serie, texto de la marca) las coloca el script donde no pisan curvas, ejes ni rejilla. Mejor cortas: con más de unos 20 caracteres puede no haber hueco.

```html
<figure class="grafica" data-tipo="region" data-x="z" data-y="densidad"
        data-f="Math.exp(-x*x/2)" data-desde="-3.5" data-hasta="3.5"
        data-regiones='[[-3.5,-1.96],[1.96,3.5]]' data-marca='{"x":-0.89,"texto":"z = −0,89"}'>
  <figcaption>Región crítica de dos colas al 5 %.</figcaption>
  <table>…datos…</table>
</figure>
```

6. **Practica tú** (`section.practica`): 2-4 ejercicios de los mismos tipos, con otros datos.
7. **Antes de entregar** (`ul.checklist`): los fallos que más puntos quitan, en forma de pregunta.
8. **Plan de hoy** (`section.plan-hoy`), OPCIONAL: solo si el usuario da fecha y tiempo disponible. Tareas con casilla, duración y enlace a la sección; el estado se guarda en `localStorage` dentro de `try/catch`. Si no hay fecha, se borra la sección.

```html
<article class="ejercicio" id="e1">
  <span class="etiqueta-ej">Tema 1 · ejercicio de ejemplo</span>
  <h3>1. Encuentro de dos móviles</h3>
  <div class="enunciado"><p>…</p></div>
  <div class="hoja">
    <span class="procedencia propuesta">Propuesta (no está en el material)</span>
    <p>x₁ = 20·t     x₂ = 1400 − 15·t</p>
    <figure class="grafica" data-x="t (s)" data-y="x (m)"
            data-series='[{"nombre":"1","puntos":[[0,0],[70,1400]]}]'>
      <figcaption>…</figcaption>
      <table>…datos…</table>
    </figure>
    <p class="conclusion">Se cruzan a los <span class="resultado">40 s</span>.</p>
  </div>
  <div class="caja ojo"><span class="etiqueta">Ojo</span><p>…</p></div>
</article>
```

Reglas:
- Cada cálculo de los ejemplos y las soluciones se comprueba ejecutando código si se puede; si no, se rehace a mano dos veces.
- Nada inventado: un ejercicio que no es de examen se dice ("ejercicio de ejemplo", "datos de ejemplo"); las frecuencias y puntuaciones solo salen de exámenes que haya dado el usuario.
- Sin Google Fonts ni dependencias externas: fuentes del sistema de `paletas.md`.

Tablas en el móvil (las dos plantillas): en pantallas estrechas cada fila pasa a tarjeta con la etiqueta de su columna. Es solo CSS: cada `<td>` lleva `data-l` con el texto de su cabecera, que escribe `python scripts/etiquetar_tablas.py apuntes-<tema>.html` al terminar el HTML (o a mano, sin código). Las tablas de datos de las gráficas se quedan como tabla. El conversor a Word ignora el atributo.

En Word: la tabla de decisión y las resumen, como tablas; La idea, como caja con el color de `--def`; fórmula y enunciado, recuadros; la hoja rayada se degrada a un recuadro con borde y la etiqueta "Solución"; cada gráfica, a su tabla de datos (el SVG se omite); las casillas del plan y la checklist, a "☐"; la navegación se omite.
