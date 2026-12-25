# creador-apuntes (versión portable)

<!-- Generado por tools/generar_portables.py a partir de SKILL.md, references/ y assets/. No lo edites a mano: regenéralo. -->

Estas son las instrucciones completas de la skill, en un solo texto para usarlas en un chat sin soporte de skills (un GPT, un Gem o un proyecto). Donde se habla de scripts (`scripts/…`): si puedes ejecutar código pero no tienes los scripts, o no puedes ejecutar código, aplica a mano las comprobaciones de la sección «Si no puedes ejecutar código», al final de las instrucciones. Los archivos de referencia van como anexos al final.

**Cuándo usarla:** Convierte material de estudio (PDF, DOCX, texto pegado, transcripciones de clase o fotos de apuntes) en apuntes para aprender el tema, con una estructura propia para cada contenido, tono cercano y sin aspecto de texto generado. Entrega un HTML imprimible y un DOCX con cajas de color para definiciones, ejemplos, errores frecuentes y datos clave. Usar cuando el usuario diga cosas como "hazme apuntes de este PDF", "resume este tema para estudiar", "haz un esquema de este documento", "make study notes from this" o "summarize this chapter for exam", o pida apuntes, resúmenes o esquemas para estudiar, repasar o preparar exámenes y oposiciones.

**Requisitos:** Python 3.11 o posterior y python-docx para generar el DOCX. Sin ejecución de código, entrega solo el HTML.

## Creador de apuntes

Convierte un material de estudio en apuntes que sirvan para aprender el tema, no solo para repasarlo. La forma de cada sección la decide su contenido; no hay plantilla fija de apartados.

### 1. Entrada

Acepta PDF, DOCX, texto pegado, transcripciones de clase y fotos de apuntes.
- Leer el material entero antes de escribir nada y contar sus palabras (1 página ≈ 500 palabras).
- Fotos o PDF escaneados: transcribir primero. Lo ilegible se marca como `[ilegible]`, sin rellenarlo.
- Transcripciones de clase: quitar muletillas y repeticiones, pero conservar los ejemplos del profesor y los avisos del tipo "esto cae" (van a una caja Dato clave).

### 2. Nivel

Deducir el nivel por la fuente, el vocabulario y lo que diga el usuario, y ajustar el lenguaje:

| Nivel | Señales | Ajuste |
|---|---|---|
| ESO / Bachillerato | libro de texto, temario de curso | definir cada término técnico la primera vez; ejemplos cotidianos |
| Universidad | manuales, artículos, apuntes de cátedra | terminología de la disciplina sin rebajarla; definir solo lo nuevo |
| Oposiciones / normativa | leyes, temario oficial, BOE | literalidad: los artículos clave se copian tal cual, entre comillas, citados por número ("art. 14 CE"); no parafrasear plazos, cifras ni requisitos |
| Profesional | manuales técnicos, procedimientos | orientado a aplicar: pasos, criterios de decisión, excepciones |

Con dudas entre dos niveles: vocabulario del más alto, explicaciones del más bajo.

### 3. Extensión

Si el usuario no ha dicho qué extensión quiere, hacer UNA sola pregunta antes de generar, con las cifras calculadas sobre el original (N = páginas del original × porcentaje, redondeado; si sale menos de una página, darlo en palabras):

> El material tiene ~X páginas. ¿Qué extensión quieres para los apuntes?
> a) Repaso rápido (~10 %, ~N págs.)
> b) Estándar (~25 %, ~N págs.) — recomendado
> c) Detallado (~50 %, ~N págs.)
> d) Otra: dime páginas o palabras
>
> ¿Es más de teoría, de problemas o mixta?

La última línea solo se añade si el tipo de asignatura no está claro (sección 6).

- Si ya indicó la extensión, no preguntar.
- Si no responde o dice "da igual", usar la estándar.
- Oposiciones o normativa: añadir a la pregunta que por debajo del 25 % pueden quedar fuera artículos evaluables.
- Objetivo = palabras del original × porcentaje, con margen de ±15 %. No cuentan la leyenda, las etiquetas de las cajas ni el índice.

### 4. Salida

Generar siempre dos archivos con el mismo contenido (`<tema>` en minúsculas, con guiones y sin tildes):

1. `apuntes-<tema>.html`: partir de el anexo `plantilla-base.html` (o de el anexo `plantilla-problemas.html` si la asignatura es de problemas, sección 6). Autocontenido: CSS inline, sin fuentes, scripts ni imágenes externas. El diseño ya viene hecho (cabecera en banda, índice en píldoras, tarjetas, modo oscuro e impresión en blanco y negro): se cambia la paleta y se escribe el contenido, sin añadir CSS.
   Al terminarlo, `python scripts/etiquetar_tablas.py apuntes-<tema>.html` escribe en cada `<td>` la cabecera de su columna (`data-l`), para que en el móvil cada fila se lea como tarjeta. Sin código, se escribe a mano.
2. `apuntes-<tema>.docx`: generarlo desde el HTML con
   `python scripts/html_a_docx.py apuntes-<tema>.html apuntes-<tema>.docx`
   Requiere python-docx; si falta, el script dice el comando `pip` exacto. Los títulos salen con los estilos de Word Título 1, 2 y 3, y cada caja como una tabla de una celda con fondo de color y su etiqueta.

Usar solo las clases de la plantilla y de el anexo `estructuras.md`. El conversor convierte cualquier otra cosa en texto normal: no se pierde contenido, pero sí la forma.

- Si no se puede ejecutar código: entregar solo el HTML y decir que puede abrirse con Word y usar "Guardar como" > .docx.
- Si no se pueden crear archivos: entregar Markdown con la misma estructura; cada caja como cita que empieza por su etiqueta en negrita (`> **Ojo.** …`).

### 5. Paleta y cajas

- Elegir la paleta de la asignatura en el anexo `paletas.md` (la neutra si ninguna encaja) y copiar sus valores en el `:root` de la plantilla. Todas cumplen contraste WCAG AA.
- Cuatro cajas con significado fijo: **Definición** (`.def`), **Ejemplo** (`.ejemplo`), **Ojo**, para errores frecuentes o datos que hay que verificar (`.ojo`), y **Dato clave** (`.clave`).
- En la cabecera, una leyenda con los tipos de caja que aparezcan en el documento.
- Con dos o más secciones, índice en píldoras bajo la cabecera (`nav.tipos`), con un enlace por `<h2 id="…">`. Con una sola, se borra.
- Cada caja lleva siempre su etiqueta de texto (`<span class="etiqueta">`) además del color, para que se entienda impresa en blanco y negro.
- Máximo 3-4 cajas por página (~500 palabras). Lo que no sea definición, ejemplo, error o dato clave va en texto normal.

### 6. Estructura según el contenido

Decidir la forma sección a sección según el tipo de contenido. El HTML, el CSS y cómo queda cada una en Word están en el anexo `estructuras.md`; al final de ese archivo hay patrones probados para combinar estructuras y cajas. Los ajustes según el formato de la fuente (por ejemplo, diapositivas) están en el anexo `patrones.md`.

| Si el contenido es… | Estructura |
|---|---|
| un proceso o procedimiento | pasos numerados (`ol.pasos`) |
| una cronología | línea de tiempo (`ol.linea-tiempo`) |
| conceptos parecidos que se confunden | tabla comparativa (`table.comparativa`) |
| una clasificación | árbol (`ul.arbol`) |
| causas y consecuencias encadenadas | cadena de flechas (`ol.cadena`) |
| teoría densa para memorizar | Cornell (`div.cornell`) |

Un tema puede mezclar varias. Si dos temas distintos acaban con el mismo esqueleto, se está aplicando una plantilla: rehacer la estructura.

#### Asignaturas de problemas

La tabla anterior es la forma normal. Solo si la asignatura es de problemas o cálculo (matemáticas, estadística, física, química de cálculos, economía con ejercicios, programación con ejercicios tipo) se usa el formato **examen de problemas**, que parte de el anexo `plantilla-problemas.html`: tabla de decisión arriba, navegación por tipo de ejercicio, teoría (la idea → porqué → fórmula → ejemplo → tabla resumen), ejercicios resueltos en una "hoja" con caja Ojo, gráficas SVG si el examen las pide y checklist "Antes de entregar". Detalle en el anexo `estructuras.md`.
- Teoría o memoria (historia, derecho, lengua, filosofía, biología descriptiva): formatos de la tabla anterior.
- Mixta (bioquímica, bases de datos, física con teoría): por secciones, la teoría con el formato habitual y los ejercicios con el de problemas, en el mismo documento.
- Señales: proporción de fórmulas y ejercicios resueltos, exámenes anteriores con problemas y lo que diga el usuario. Si no está claro, preguntarlo en la pregunta de extensión.
- Frecuencia ("cae en 3 de 4") y puntuación solo con exámenes anteriores del usuario; si no, "ejercicio de ejemplo". Los cálculos se comprueban ejecutando código si se puede.
- "Plan de hoy" con casillas solo si el usuario da fecha y tiempo disponible.

### 7. Tono

Escribir como un buen compañero que explica bien. Lista de prohibiciones y ejemplos en el anexo `tono.md`.
- Frases cortas, una idea por frase.
- Cada bloque empieza con la idea en una frase sencilla; después, el detalle.
- "Por qué importa" (`p.porque`) en una o dos líneas, solo cuando aporte: para qué sirve, qué explica o por qué cae en el examen.
- Analogías cotidianas solo para conceptos abstractos, marcadas como tales (`p.analogia`, que empieza por "Analogía:").
- Conectar ideas entre secciones ("es el factor que falta en la hemofilia, más abajo").
- Prohibido: emojis, "Es importante destacar", "En resumen", "Cabe mencionar", "En conclusión" y el resto de la lista de `tono.md`. Sin introducciones ni cierres genéricos: se empieza por el contenido y se termina con la última idea útil.

### 8. Fidelidad a la fuente

- No inventar nada que no esté en la fuente: ni datos, ni fechas, ni ejemplos presentados como del temario.
- Las analogías y los ejemplos que añada el asistente se marcan como tales.
- Si la fuente tiene una errata, una contradicción o un dato dudoso: caja Ojo con la palabra "verificar" y qué hay que comprobar.

### 9. Documentos largos

Más de 30 páginas: trabajar por secciones (capítulos o bloques de 10-15 páginas) aplicando a cada una la extensión elegida. Unirlas en un solo HTML con `nav.indice` en lugar de `nav.tipos` (mismo aspecto, pero también se imprime y pasa a Word) y generar un único DOCX.

### 10. Autorrevisión antes de entregar

Comprobar y corregir lo que falle:
1. ¿Falta algún concepto evaluable? Recorrer los títulos, las negritas y las definiciones de la fuente.
2. ¿Hay algo inventado? Cada dato tiene que poder señalarse en la fuente.
3. ¿Se respeta la extensión? Contar las palabras (sin leyenda ni etiquetas) y compararlas con el objetivo ±15 %.
4. ¿Suena a IA? Buscar las muletillas y los patrones de el anexo `tono.md`.
5. ¿La estructura sigue al contenido o es genérica?
6. ¿Hay como mucho 3-4 cajas por página y todas llevan etiqueta?
7. Formato de problemas: ¿cada resultado está recalculado y ninguna frecuencia o puntuación es inventada?

### 11. Entrega

Dar las rutas de los dos archivos. Sin extras por defecto. Terminar con una sola línea que ofrezca más, por ejemplo:
"Si te sirve, puedo añadir un glosario, preguntas de autoevaluación, una regla mnemotécnica o un diagrama, o convertir esto en un test con creador-tests."

## Si no puedes ejecutar código

Esta skill no tiene validador automático; `scripts/html_a_docx.py` convierte el HTML en Word y `scripts/etiquetar_tablas.py` añade `data-l` a las celdas.

- **Sin ejecutar código:** entrega solo el HTML, partiendo de la plantilla del anexo `assets/plantilla-base.html`, y di que se abre con Word y se guarda como .docx con "Guardar como".
- **Sin poder crear archivos:** entrega Markdown con la misma estructura. Cada caja va como cita que empieza por su etiqueta en negrita (`> **Ojo.** …`).
- **Extensión:** cuenta a mano las palabras de los apuntes, sin la leyenda ni las etiquetas, y compáralas con el objetivo (±15 %).
- **Cajas:** como mucho 3-4 por cada ~500 palabras, y todas con su etiqueta de texto.
- **Tono:** repasa la lista de prohibiciones del anexo `tono.md` frase a frase.
- **Examen de problemas:** rehaz a mano dos veces cada cálculo de los ejemplos y las soluciones. Sin el script de gráficas, deja la tabla de datos de cada gráfica.
- **Tablas en el móvil:** sin `etiquetar_tablas.py`, escribe en cada `<td>` el atributo `data-l` con el texto de la cabecera de su columna.

---

## Anexo: `estructuras.md`

### Estructuras según el contenido

Cada sección se maqueta según el tipo de contenido que tiene, no según una plantilla. Las clases y su CSS completo están en el anexo `plantilla-base.html`; aquí va el HTML mínimo, el CSS esencial y cómo queda en Word. El CSS de las plantillas no se amplía ni se redefine en un segundo bloque: solo cambia la paleta.

`scripts/html_a_docx.py` solo reconoce estas clases. Cualquier otra se convierte en texto normal (no se pierde contenido, pero sí la forma).

| Contenido | Estructura | Clase |
|---|---|---|
| Proceso, procedimiento, algoritmo | Pasos numerados | `ol.pasos` |
| Hechos con fecha, evolución | Línea de tiempo | `ol.linea-tiempo` |
| Conceptos parecidos que se confunden | Tabla comparativa | `table.comparativa` |
| Clasificación, tipos, jerarquía | Árbol | `ul.arbol` |
| Causas y consecuencias, mecanismo | Cadena de flechas | `ol.cadena` |
| Teoría densa para memorizar | Cornell | `div.cornell` |
| Asignatura de problemas (examen de ejercicios) | Examen de problemas | el anexo `plantilla-problemas.html` |

#### Pasos numerados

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

#### Línea de tiempo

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

#### Tabla comparativa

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

#### Árbol (clasificación)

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

#### Cadena causa → efecto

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

#### Cornell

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

#### Soluciones plegables

Cuándo: ejercicios para practicar ("Practica tú"), si el usuario los pide o la fuente los trae. El enunciado queda a la vista y la solución, dentro de un `<details>` cerrado. Va suelto o dentro de una caja Ejemplo. Los ejercicios resueltos en la hoja (`div.hoja`) no se pliegan.

```html
<div class="caja ejemplo"><span class="etiqueta">Ejercicio 1</span>
  <p>Enunciado.</p>
  <details><summary>Ver solución</summary><p>…</p></details>
</div>
```

Se abre con clic, Intro o espacio, sin JS. En papel sale siempre desplegada. En Word: el texto del `summary` y, debajo, la solución entera.

#### Índice en píldoras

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

#### Patrones de uso probados

Decisiones que funcionaron en apuntes reales. Combinan las estructuras de arriba con las cajas.

##### Ejemplo con valores de la fuente → tabla dentro de la caja Ejemplo

Cuándo: la fuente trae un caso concreto con datos (un diagrama con valores, una traza, un antes y un después).
- Pasar el caso a una tabla pequeña dentro de `.caja.ejemplo`: una fila por caso y una columna por cada valor que se compara (por ejemplo, "antes" y "después"). Las celdas sin valor se marcan con "(vacío)", no se dejan en blanco.
- Debajo de la tabla, una frase sobre qué se hace con cada columna. Sin ella, la tabla es un dibujo y no se entiende para qué sirve.
- Si esas columnas se usan después en otras secciones, cerrar con un `p.porque` que diga qué sección usa cada columna.

##### Pares de conceptos que se confunden → tabla con filas de criterio

Cuándo: la fuente presenta dos variantes de lo mismo (dos clases, dos técnicas, dos niveles).
- Filas de criterio ordenadas de la situación a la acción, elegidas según la asignatura. Ejemplos: técnico → qué es / cuándo se usa / cómo funciona / qué pasa si falla; historia → cuándo / quién / causas / consecuencias; lengua → definición / rasgos / ejemplo / con qué se confunde.
- Celdas de una frase corta. Si una celda necesita un párrafo, ese criterio va en texto debajo de la tabla.
- No repetir en la tabla una fila que ya se desarrolla en su propia sección más abajo. Se queda en la sección.
- Un mismo tema puede tener varias tablas así, una por par.

##### Clasificación de dos o tres elementos → árbol corto como mapa

Cuándo: la fuente enumera las piezas que se explican en las secciones siguientes ("instrumentos", "tipos", "fases").
- Un `ul.arbol` de un solo nivel, con la categoría en negrita y sus elementos debajo. Hace de mapa: el lector sabe qué viene.
- Las definiciones no van en el árbol, sino en cada sección.

##### Procedimiento con alternativas dentro de un paso → paso único con "de dos maneras"

Cuándo: un paso de un proceso se puede hacer de varias formas.
- Mantener `ol.pasos` con los pasos reales. Las alternativas van dentro del mismo paso, en una frase ("de dos maneras: A o B"), sin sublistas. Si fueran subpasos, parecería que hay que hacer las dos.

##### Lista de campos o atributos → lista simple, sin caja

Cuándo: la fuente enumera lo que contiene algo (campos de un registro, partes de un documento, requisitos).
- Lista normal con un elemento por línea. Las abreviaturas que se van a usar después se definen aquí, entre paréntesis.
- No va en caja: no es una definición ni un dato suelto, y una caja con seis viñetas pesa demasiado.

#### Qué formato según el tipo de asignatura

El formato se elige por el tipo de asignatura y de material, no por defecto. Lo normal son los formatos de arriba (condensado, pasos, Cornell…); el de examen de problemas solo cuando el examen es de resolver ejercicios.

| Tipo de asignatura | Formato recomendado | Por qué | Ejemplos |
|---|---|---|---|
| De teoría o memoria | Los de arriba, según el contenido de cada sección | El examen pide explicar, definir o recitar: la estructura tiene que seguir al contenido | Historia, biología descriptiva, derecho, lengua, filosofía |
| De problemas o cálculo | Examen de problemas (el anexo `plantilla-problemas.html`) | El examen pide elegir un método y aplicarlo: lo que más puntúa es la decisión y la forma de entregar la solución | Matemáticas, estadística, física, química de cálculos, economía con ejercicios, programación con ejercicios tipo |
| Mixta | Por secciones, en el mismo documento: teoría con el formato habitual y los bloques de ejercicios con el de problemas | Cada parte se examina de una forma distinta | Bioquímica (rutas y cálculos), bases de datos (teoría y SQL), física con conceptos y problemas |

Señales para decidir:
- proporción de fórmulas y de ejercicios resueltos en el material;
- si hay exámenes anteriores y traen problemas;
- lo que diga el usuario ("es de problemas", "es todo teoría").

Si no está claro, se pregunta en la misma pregunta inicial de extensión, en una línea: "¿Es más de teoría, de problemas o mixta?".

#### Formato "examen de problemas"

Cuándo: asignaturas de problemas o cálculo (tabla anterior). Parte de el anexo `plantilla-problemas.html`, que ya trae el CSS, el script de las gráficas y el del plan de hoy. Usa la misma paleta, el mismo tono y las mismas cajas que el resto.

Orden fijo del documento:

1. **Tabla de decisión** arriba (`table.decision`): qué método o fórmula usar según los datos que te dan, que es la decisión que resuelve medio examen. Columnas: te preguntan por… / lo que sabes / qué usas / resultado o distribución. Una fila por situación de examen, no por fórmula.
2. **Navegación fija por tipo de ejercicio** (`nav.tipos`), no por tema: el alumno busca "el de encuentros", no "el tema 1".
3. **Teoría**: cada tema (`div.tema`) en el mismo orden:
   - caja **La idea** (`.caja.idea`): una frase y una analogía cotidiana marcada (`p.analogia`);
   - el porqué de cada fórmula (`p.porque`): por qué ese divisor, ese signo o ese término, y no otro;
   - la fórmula destacada (`p.formula`; varias fórmulas, separadas por espacios dobles);
   - un ejemplo pequeño con números (`.caja.ejemplo`);
   - tabla resumen del tema (`table.resumen`).
4. **Ejercicios por tipo** (`article.ejercicio`, con `id` para la navegación), cada uno con:
   - etiqueta (`span.etiqueta-ej`): tema · frecuencia en exámenes anteriores si el usuario los aporta ("cae en 3 de 4 ordinarios") · puntuación si se conoce. Sin exámenes anteriores no hay frecuencia: se escribe "ejercicio de ejemplo", nunca una frecuencia inventada;
   - enunciado en caja (`div.enunciado`), con su origen si es de examen ("Ordinaria 2024");
   - solución en la **hoja** (`div.hoja`, fondo rayado con margen), escrita como se entrega en el examen: datos, planteamiento, cálculos (`p.apartado` para cada apartado), resultado resaltado (`span.resultado`) y conclusión en palabras del enunciado (`p.conclusion`);
   - caja **Ojo** con el error típico de ese tipo de ejercicio.
5. **Gráficas**, solo cuando el examen las pida (regiones críticas, x–t, v–t, dispersión, trayectorias): `figure.grafica` con los datos en `data-series` y el SVG lo dibuja el script de la plantilla, sin librerías. Debajo, siempre, la tabla de datos (accesible, imprimible y lo que llega a Word).
   Tres tipos, con `data-tipo` (los dibuja el mismo script; cada uno es una función que devuelve el SVG):
   - `lineas` (por defecto): `data-series='[{"nombre":"A","puntos":[[x,y],…],"relleno":false}]'`. Para x–t, v–t, trayectorias.
   - `dispersion`: solo puntos, `data-puntos='[[x,y],…]'`, y una recta opcional `data-recta='[a,b]'` (y = a + b·x). Para medidas de laboratorio o regresión.
   - `region`: curva con una o dos zonas sombreadas y una marca vertical con etiqueta. La curva sale de una función (`data-f="Math.exp(-x*x/2)"` con `data-desde` y `data-hasta`) o de `data-puntos`; las zonas, de `data-regiones='[[a,b],[c,d]]'`; la marca, de `data-marca='{"x":1.73,"texto":"t = 1,73"}'`. Para regiones críticas, áreas bajo v–t, integrales.

```html
<figure class="grafica" data-tipo="region" data-x="z" data-y="densidad"
        data-f="Math.exp(-x*x/2)" data-desde="-3.5" data-hasta="3.5"
        data-regiones='[[-3.5,-1.96],[1.96,3.5]]' data-marca='{"x":-0.89,"texto":"z = −0,89"}'>
  <figcaption>Región crítica de dos colas al 5 %.</figcaption>
  <table>…datos…</table>
</figure>
```

6. **Antes de entregar** (`ul.checklist`): los fallos que más puntos quitan, en forma de pregunta.
7. **Plan de hoy** (`section.plan-hoy`), OPCIONAL: solo si el usuario da fecha y tiempo disponible. Tareas con casilla, duración y enlace a la sección; el estado se guarda en `localStorage` dentro de `try/catch`. Si no hay fecha, se borra la sección.

```html
<article class="ejercicio" id="e1">
  <span class="etiqueta-ej">Tema 1 · ejercicio de ejemplo</span>
  <h3>1. Encuentro de dos móviles</h3>
  <div class="enunciado"><p>…</p></div>
  <div class="hoja">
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

---

## Anexo: `paletas.md`

### Paletas por asignatura

Cada paleta tiene 6 valores: 4 colores semánticos, fondo y texto. Se copian tal cual en el `:root` de el anexo `plantilla-base.html`.

#### Significado fijo de los colores

| Variable    | Caja        | Etiqueta impresa | Para qué                                        |
|-------------|-------------|------------------|-------------------------------------------------|
| `--def`     | `.def`      | DEFINICIÓN       | Qué es algo. De él salen también la banda de la cabecera, el índice y el subrayado de los títulos. |
| `--ejemplo` | `.ejemplo`  | EJEMPLO          | Un caso concreto de la fuente.                  |
| `--ojo`     | `.ojo`      | OJO              | Error frecuente, confusión típica o "verificar". |
| `--clave`   | `.clave`    | DATO CLAVE       | Lo que hay que saberse sí o sí.                 |

No hay que elegir más colores: el resto se calcula en la plantilla a partir de estos 6 con `color-mix`. En modo oscuro (automático, según el sistema) los colores semánticos se aclaran al 50 % con blanco; al imprimir, todo pasa a blanco y negro. Los seis valores se escriben siempre en claro.

El fondo de cada caja no es un color aparte: es el 10 % del color semántico mezclado con `--fondo` (`color-mix` en CSS; el conversor a DOCX hace la misma cuenta).

#### Paletas

| Paleta | `--fondo` | `--texto` | `--def` | `--ejemplo` | `--ojo` | `--clave` | Fuente sugerida |
|---|---|---|---|---|---|---|---|
| **Neutra (por defecto)** | `#ffffff` | `#1f1f1f` | `#1f5f8b` | `#2e6b30` | `#a3261b` | `#7a4b00` | sans |
| **Ciencias** (biología, química, física) | `#fbfdfb` | `#18261f` | `#0b6e69` | `#3d6b1f` | `#b02a1f` | `#6b3fa0` | sans |
| **Matemáticas** (y estadística) | `#fdfdfd` | `#1a1c24` | `#1d4e89` | `#2f6b4f` | `#b3261e` | `#8a4b00` | sans |
| **Historia** (y geografía) | `#fcf9f2` | `#2b2118` | `#7a3e12` | `#4f6228` | `#9e1c1c` | `#23527c` | serif |
| **Lengua y literatura** | `#fffdf9` | `#241b26` | `#6a2c70` | `#1f6f6b` | `#a8321e` | `#8a5a00` | serif |
| **Idiomas** | `#fafcff` | `#1a2230` | `#1560a0` | `#1b7340` | `#b4261a` | `#7b3f98` | sans |
| **Derecho / oposiciones** | `#ffffff` | `#1b1b1b` | `#1c3d6e` | `#3f5f3a` | `#8f1d1d` | `#6b4e16` | serif |
| **Economía** (y empresa) | `#fbfcfd` | `#1c2329` | `#0f5c6e` | `#2f6b2f` | `#b03a12` | `#5b3d99` | sans |
| **Arte y humanidades** (filosofía, música) | `#fdfbf8` | `#2a2226` | `#8a2f4c` | `#2d6a5e` | `#a32d1a` | `#5a4a8a` | serif |

Fuentes (sin descargas, solo fuentes del sistema):
- sans: `--fuente: system-ui, "Segoe UI", Roboto, Arial, sans-serif;`
- serif: `--fuente: Georgia, Cambria, "Times New Roman", serif;`

Si la asignatura no encaja en ninguna, usar la neutra. Si el tema mezcla dos (historia del derecho, por ejemplo), elegir la del examen para el que se estudia.

#### Contraste verificado (WCAG 2.1 AA, mínimo 4,5:1)

`tests/test_diseno.py` calcula el contraste sobre el CSS de la plantilla, en claro y en oscuro: texto, texto suave y enlaces sobre la página, las tarjetas y las cuatro cajas; etiquetas y números de paso (texto sobre el color sólido); cabecera, índice y cabecera de las tablas (blanco sobre la banda). La tabla da el peor valor de cada paleta.

| Paleta | Peor caso en claro | Peor caso en oscuro |
|---|---|---|
| Neutra | 5,63 | 5,97 |
| Ciencias | 4,93 | 5,87 |
| Matemáticas | 6,07 | 5,75 |
| Historia | 5,49 | 5,37 |
| Lengua y literatura | 5,83 | 5,38 |
| Idiomas | 5,25 | 5,83 |
| Derecho / oposiciones | 6,12 | 5,39 |
| Economía | 5,68 | 5,57 |
| Arte y humanidades | 5,51 | 5,25 |

Si se cambia un color o se añade una paleta, volver a pasar ese test antes de usarla.

---

## Anexo: `patrones.md`

### Patrones según el tipo de fuente

Ajustes que dependen de cómo viene el material, no del contenido.

#### Fuente en diapositivas

- **Contar las palabras, no las páginas.** Una presentación de 15-20 diapositivas puede tener unas 1.500 palabras (unas 3 páginas de texto). La extensión se calcula con las palabras.
- **Avisar en la pregunta de extensión.** Las diapositivas ya están resumidas: con el 25 % salen apuntes muy escuetos. Decirlo en la opción estándar para que el usuario pueda elegir la detallada.
- **Diagramas con texto suelto.** Al extraer el texto de un diagrama, las etiquetas salen desordenadas (columnas, flechas, leyendas mezcladas). Reconstruir qué relaciona el diagrama y llevarlo a una tabla (ver "Ejemplo con valores de la fuente" en `estructuras.md`). Lo que no se pueda reconstruir con seguridad va en una caja Ojo.
- **Numeración saltada.** Si las diapositivas saltan números, es que faltan páginas en el PDF o hay diapositivas ocultas. No se menciona en los apuntes salvo que falte contenido que la propia fuente da por visto.
- **Preguntas de repaso de la fuente.** Si la presentación termina con preguntas de repaso, sirven como lista de comprobación en la autorrevisión: cada pregunta tiene que poder responderse con los apuntes. No se copian en los apuntes, salvo que el usuario lo pida.
- **Referencias a un libro.** Si la fuente remite a un libro o una página ("libro de apuntes, pág. N"), esa es la referencia que se da en las cajas Ojo de "verificar".

---

## Anexo: `tono.md`

### Tono: un compañero que explica bien

La referencia es el compañero de clase que te explica el tema la víspera del examen. Va al grano, usa frases cortas, te dice qué suele caer y en qué se equivoca todo el mundo. No adorna ni hace introducciones, y tampoco se despide con una moraleja.

#### Muletillas prohibidas

Si aparece alguna, se reescribe la frase entera; no basta con cambiar el conector por un sinónimo.

##### Español

- "Es importante destacar / señalar / mencionar que…"
- "Cabe mencionar / destacar / señalar que…"
- "En resumen…", "En conclusión…", "En definitiva…", "Para concluir…"
- "En este tema exploraremos / veremos / abordaremos…"
- "A lo largo de este documento…"
- "Juega un papel fundamental / crucial / clave"
- "Desempeña un papel…"
- "Es fundamental / crucial / esencial comprender…"
- "No solo… sino también…" (como fórmula repetida)
- "Sumérgete en…", "Adentrémonos en…", "Vamos a desglosar…"
- "Un fascinante / apasionante mundo de…"
- "Sin lugar a dudas…", "Cabe destacar que…"
- "Esto nos lleva a…", "Dicho esto…"
- "En el vasto / amplio panorama de…"
- "Ni más ni menos que…"
- "¿Alguna vez te has preguntado…?" como arranque
- "Espero que estos apuntes te sean de ayuda" y cualquier despedida

##### Inglés

- "It's important to note / worth noting that…"
- "In summary", "In conclusion", "To sum up", "Overall"
- "Let's dive into…", "Let's delve into…", "Let's break it down"
- "In this section we will explore…"
- "Plays a crucial / pivotal / vital role"
- "A testament to…", "Navigating the landscape of…"
- "Not only… but also…" (como fórmula repetida)
- "Unlock", "harness", "leverage", "seamless", "robust" fuera de contexto técnico
- "In today's fast-paced world…"
- "Whether you're a student or…"
- "I hope this helps", "Happy studying!"

##### Patrones (en cualquier idioma)

- Emojis, en cualquier sitio.
- Tríadas de adjetivos por inercia: "claro, conciso y eficaz".
- Abrir cada sección con una frase que anuncia lo que viene en vez de decirlo.
- Cerrar cada sección con una frase redonda que repite lo dicho.
- Negrita en media frase de cada párrafo. La negrita es para términos que hay que memorizar, uno o dos por bloque.
- Guiones largos (—) para meter incisos en cada frase.
- Todas las secciones con el mismo esqueleto: definición, lista de 3 puntos, ejemplo, resumen.
- Preguntas retóricas que el texto responde justo después.
- Párrafos de longitud idéntica y frases de ritmo idéntico.

#### Pares de ejemplo (mismo contenido)

##### 1. Abrir un tema (biología)

**Robótica:**
> En este tema exploraremos el fascinante proceso de la hemostasia, un mecanismo fundamental que desempeña un papel crucial en la supervivencia del organismo. Es importante destacar que se trata de un proceso complejo, preciso y altamente regulado.

**Humana:**
> La hemostasia es lo que hace que un corte deje de sangrar. Tiene dos trabajos: tapar el vaso roto y, cuando ya está curado, quitar el tapón.

Qué cambia: empieza por la idea, no por el anuncio. Fuera "fascinante", "fundamental", "crucial" y la tríada final, que no dicen nada que se pueda estudiar.

##### 2. Explicar una causa (historia)

**Robótica:**
> Cabe mencionar que la legalización del Partido Comunista de España no solo supuso un hito en el proceso de democratización, sino que también generó tensiones significativas con determinados sectores del Ejército. En definitiva, se trató de una decisión clave.

**Humana:**
> El Gobierno legalizó el PCE en abril de 1977, en pleno Sábado Santo. Sin él no había elecciones creíbles. Al Ejército le sentó muy mal.

Qué cambia: frases cortas, la fecha concreta, la consecuencia dicha con sus palabras. Sin "hito", sin "no solo… sino también", sin cierre.

##### 3. Un error frecuente (matemáticas)

**Robótica:**
> Es esencial comprender que la derivada de un producto no es igual al producto de las derivadas. Este es un error común que muchos estudiantes cometen, por lo que resulta fundamental prestar especial atención a este aspecto.

**Humana:**
> Ojo: (f·g)' no es f'·g'. Es f'·g + f·g'. Si te sale más corto de lo que esperabas, probablemente lo has hecho mal.

Qué cambia: va en una caja Ojo, da la fórmula correcta y un truco para detectar el fallo. Las tres frases de advertencia sobraban: la caja ya avisa.

#### Comprobación rápida

Antes de entregar, leer en voz alta (mentalmente) el primer párrafo de cada sección. Si podría pegarse en apuntes de otro tema cambiando solo el nombre, es relleno: reescribirlo con algo que solo sea verdad para este tema.

#### Decisiones de redacción probadas

- **Títulos de sección propios.** No copiar el título de la diapositiva o del epígrafe. El título dice de qué va la sección ("Por qué se estropea…", "Clases de… e instrumentos"). Las diapositivas que llevan el mismo título con (1), (2), (3) se funden en una sola sección.
- **Viñetas telegráficas → frases.** Las viñetas de una diapositiva se reescriben como frases completas y cortas. Las listas de la fuente se mantienen como listas, con el término en negrita, dos puntos y una frase.
- **Introducción de lista mínima.** Antes de una lista basta "Causas de…:" o "Factores a considerar:". Frases como "Para medirlo se tienen en cuenta tres factores" no aportan nada.
- **Abreviaturas.** Se definen una vez, entre paréntesis, en el sitio donde aparecen por primera vez, y desde ahí se usan sin repetir la forma larga.
- **Conexiones con número de apartado.** Cuando una sección usa algo de otra, se cita como "(apartado N)". Es más corto que "como veremos más adelante" y se puede comprobar.
- **El Dato clave es lo que comparten las variantes.** Después de una tabla comparativa, la caja Dato clave no repite una fila. Dice qué tienen en común las dos columnas y por qué importa.
- **Ojo de "verificar" con cuatro partes.** Una cita literal de la fuente entre comillas, qué parte de ella es segura, qué hay que comprobar y dónde (libro, página, apartado). Sin la ubicación, el aviso no se puede resolver.
- **Recortar sin perder contenido.** Si los apuntes se pasan de extensión, recortar en este orden: frases de transición e introducciones de lista, después `p.porque` que repiten algo ya dicho, después filas de tabla que se desarrollan en otra sección. Las definiciones, las listas de la fuente y las cajas Ojo se recortan las últimas.

---

## Anexo: `plantilla-base.html`

```html
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Apuntes: TEMA</title>
<style>
/* Plantilla base. Solo fuentes del sistema: nada de Google Fonts ni recursos externos. */
:root {
  /* Paleta: copiar aquí los 6 valores de references/paletas.md (y la fuente). Es lo único que cambia por asignatura. */
  --fondo: #ffffff;
  --texto: #1f1f1f;
  --def: #1f5f8b;
  --ejemplo: #2e6b30;
  --ojo: #a3261b;
  --clave: #7a4b00;
  --fuente: system-ui, "Segoe UI", Roboto, Arial, sans-serif;

  /* Derivados de la paleta: no se tocan. Los componentes usan solo estos; el modo oscuro y la impresión los cambian. */
  --papel: var(--fondo);
  --pagina: color-mix(in srgb, var(--def) 7%, var(--fondo));
  --tinta: var(--texto);
  --suave: color-mix(in srgb, var(--texto) 74%, var(--fondo));
  --linea: color-mix(in srgb, var(--texto) 16%, var(--fondo));
  --c-def: var(--def);
  --c-ejemplo: var(--ejemplo);
  --c-ojo: var(--ojo);
  --c-clave: var(--clave);
  --sobre: var(--fondo);
  --banda: color-mix(in srgb, var(--def) 50%, #000);
  --sobre-banda: #fff;
  --tinte: 10%;

  /* Mismas medidas que creador-tests: tarjetas 20px, controles 12px, etiquetas en píldora */
  --ancho: 48rem;
  --r-tarjeta: 20px;
  --r-control: 12px;
  --sombra: 0 1px 2px color-mix(in srgb, var(--def) 8%, transparent), 0 12px 32px -10px color-mix(in srgb, var(--def) 24%, transparent);
  --ui: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color-scheme: light dark;
}
@media screen and (prefers-color-scheme: dark) {
  :root {
    --papel: color-mix(in srgb, var(--texto) 85%, #000);
    --pagina: color-mix(in srgb, var(--texto) 62%, #000);
    --tinta: color-mix(in srgb, #fff 90%, var(--texto));
    --suave: color-mix(in srgb, #fff 66%, var(--texto));
    --linea: color-mix(in srgb, #fff 18%, var(--texto));
    --c-def: color-mix(in srgb, var(--def) 50%, #fff);
    --c-ejemplo: color-mix(in srgb, var(--ejemplo) 50%, #fff);
    --c-ojo: color-mix(in srgb, var(--ojo) 50%, #fff);
    --c-clave: color-mix(in srgb, var(--clave) 50%, #fff);
    --sobre: var(--pagina);
    --sombra: 0 1px 2px rgb(0 0 0 / .3), 0 12px 32px -10px rgb(0 0 0 / .55);
  }
}

* { box-sizing: border-box; }
html, body { overflow-x: clip; }
html { scroll-padding-top: 4.75rem; }
body { margin: 0; background: var(--pagina); color: var(--tinta); font: 17px/1.55 var(--fuente); overflow-wrap: break-word; }
main { max-width: var(--ancho); margin: 0 auto; padding: 0 1rem 3.5rem; }
h1, h2, h3, h4 { line-height: 1.2; text-wrap: balance; }
h1 { margin: 0; font-size: clamp(1.8rem, 1.2rem + 3vw, 2.6rem); letter-spacing: -.015em; }
h2 { width: fit-content; margin: 2.6rem 0 .9rem; padding-bottom: .3rem; font-size: 1.55rem; letter-spacing: -.01em;
     border-bottom: 3px solid var(--c-def); }
h3 { margin: 1.8rem 0 .5rem; font-size: 1.2rem; }
h4 { margin: 1.2rem 0 .3rem; font-size: 1.02rem; }
p { margin: .6rem 0; }
a { color: var(--c-def); text-underline-offset: .15em; }
sub, sup { line-height: 0; }
pre { overflow-x: auto; }
:focus-visible { outline: 3px solid var(--c-def); outline-offset: 3px; border-radius: 4px; }

/* Color de cada tipo: lo usan cajas, leyenda y etiquetas */
.def, .idea { --c: var(--c-def); }
.ejemplo { --c: var(--c-ejemplo); }
.ojo { --c: var(--c-ojo); }
.clave { --c: var(--c-clave); }

/* Cabecera: banda a todo el ancho. La pinta border-image, que sobresale sin ensanchar la página */
main > header { margin-bottom: 1.6rem; padding: 2.6rem 0 1.8rem; color: var(--sobre-banda);
                border-image: conic-gradient(var(--banda) 0 0) fill 0 / 0 / 0 100vmax; }
.subtitulo { margin: .5rem 0 0; font-size: .97rem; color: var(--suave); }
header .subtitulo { color: color-mix(in srgb, var(--sobre-banda) 82%, var(--banda)); }
/* Leyenda: solo con los tipos de caja que aparezcan */
.leyenda { display: flex; flex-wrap: wrap; gap: .45rem; margin-top: 1.2rem; font: 600 .82rem/1.35 var(--ui); }
.leyenda span { display: inline-flex; align-items: center; gap: .45rem; padding: .28rem .8rem; border-radius: 999px;
                background: color-mix(in srgb, var(--sobre-banda) 13%, var(--banda)); }
.leyenda span::before { content: ""; width: .6rem; height: .6rem; border-radius: 50%; background: color-mix(in srgb, var(--c) 50%, #fff); }

/* Índice en píldoras, fijo al hacer scroll. nav.tipos es solo de pantalla; nav.indice (documentos largos) también va a Word */
nav.indice, nav.tipos { position: sticky; top: .5rem; z-index: 2; width: fit-content; max-width: 100%; margin: 0 auto 1.6rem; padding: .3rem;
                        overflow-x: auto; scrollbar-width: none; scroll-target-group: auto; border-radius: 999px;
                        background: var(--banda); box-shadow: var(--sombra); font: 600 .88rem/1.2 var(--ui); }
nav.indice::-webkit-scrollbar, nav.tipos::-webkit-scrollbar { display: none; }
nav.tipos, nav.indice ol { display: flex; gap: .2rem; }
nav.indice ol { list-style: none; margin: 0; padding: 0; }
nav.indice h2 { position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; border: 0; overflow: hidden; clip-path: inset(50%); }
nav.indice a, nav.tipos a { flex: none; display: inline-flex; align-items: center; min-height: 2.5rem; padding: .35rem 1rem; border-radius: 999px;
                            color: var(--sobre-banda); text-decoration: none; white-space: nowrap; transition: background-color .15s; }
nav.indice a:hover, nav.tipos a:hover { background: color-mix(in srgb, var(--sobre-banda) 14%, var(--banda)); }
nav.indice a:focus-visible, nav.tipos a:focus-visible { outline-color: var(--sobre-banda); outline-offset: -4px; }
nav.indice a:target-current, nav.tipos a:target-current { background: var(--sobre-banda); color: var(--banda); }
nav.indice a:target-current:focus-visible, nav.tipos a:target-current:focus-visible { outline-color: var(--banda); }

/* Cajas semánticas: siempre con <span class="etiqueta"> */
.caja { margin: 1.1rem 0; padding: 1.05rem 1.25rem 1.1rem; border-radius: var(--r-tarjeta); box-shadow: var(--sombra);
        border: 1px solid color-mix(in srgb, var(--c) 28%, var(--papel)); background: color-mix(in srgb, var(--c) var(--tinte), var(--papel)); }
.caja > :last-child { margin-bottom: 0; }
.etiqueta { display: table; margin-bottom: .5rem; padding: .16rem .75rem; border-radius: 999px; font: 700 .8rem/1.45 var(--ui);
            background: var(--c); color: var(--sobre); }

.porque { margin: .8rem 0; padding-left: .9rem; border-left: 3px dotted var(--c-clave); font-size: .96rem; }
.analogia { margin: 1.1rem 0; padding: .8rem 1.1rem; border: 2px dashed color-mix(in srgb, var(--c-def) 45%, var(--papel));
            border-radius: var(--r-control); background: var(--papel); font-style: italic; }

/* Pasos numerados */
ol.pasos { list-style: none; counter-reset: paso; display: grid; gap: .65rem; margin: 1.1rem 0; padding: 0; }
ol.pasos > li { counter-increment: paso; position: relative; min-height: 4rem; padding: .95rem 1.15rem .95rem 4.1rem;
                border-radius: var(--r-control); background: var(--papel); box-shadow: var(--sombra); }
ol.pasos > li::before { content: counter(paso); position: absolute; left: 1rem; top: .95rem; width: 2.1rem; height: 2.1rem;
                        display: grid; place-items: center; border-radius: 50%; font: 700 1rem/1 var(--ui);
                        background: var(--c-def); color: var(--sobre); }
.paso-titulo { display: block; font-weight: 700; }

/* Línea de tiempo: una tarjeta con la línea dentro */
ol.linea-tiempo { list-style: none; margin: 1.1rem 0; padding: 1.3rem 1.25rem .3rem 1.6rem; border-radius: var(--r-tarjeta);
                  background: var(--papel); box-shadow: var(--sombra); }
ol.linea-tiempo > li { position: relative; padding: 0 0 1.05rem 1.5rem; border-left: 3px solid color-mix(in srgb, var(--c-def) 35%, var(--papel)); }
ol.linea-tiempo > li:last-child { border-color: transparent; }
ol.linea-tiempo > li::before { content: ""; position: absolute; left: -.55rem; top: 0; width: .95rem; height: .95rem;
                               border-radius: 50%; background: var(--papel); border: 3px solid var(--c-def); }
.fecha { display: block; margin-bottom: .2rem; font: 700 .88rem/1.1 var(--ui); color: var(--c-def); }

/* Tablas. Con más de 4 columnas, dentro de <div class="scroll"> */
table { width: 100%; margin: 1.1rem 0; border-collapse: separate; border-spacing: 0; overflow: hidden; border-radius: var(--r-control);
        background: var(--papel); box-shadow: var(--sombra); font-size: .94rem; }
th, td { padding: .65rem .85rem; border-bottom: 1px solid var(--linea); text-align: left; vertical-align: top; }
thead th { border-bottom: 0; background: var(--banda); color: var(--sobre-banda); font: 600 .88rem/1.4 var(--ui); }
tbody th { font-weight: 650; background: color-mix(in srgb, var(--c-def) 7%, var(--papel)); }
tbody tr:last-child > * { border-bottom: 0; }
.scroll { overflow-x: auto; margin: 0 -1rem; padding: 0 1rem .8rem; }

/* Figuras: tarjeta con el dibujo y su pie */
figure { margin: 1.1rem 0; padding: 1rem; overflow-x: auto; border-radius: var(--r-tarjeta); background: var(--papel); box-shadow: var(--sombra); }
figure svg, figure img { display: block; max-width: 100%; height: auto; margin: 0 auto; }
figcaption { margin-top: .5rem; font-size: .88rem; color: var(--suave); }

/* Dentro de otra tarjeta no se repite la sombra */
.caja table, .caja figure, figure table, details table { box-shadow: none; }
.caja figure { border-radius: var(--r-control); }

/* Soluciones plegables */
details { margin: 1.1rem 0; padding: 0 1rem; border: 1px solid var(--linea); border-radius: var(--r-control); background: var(--papel); }
summary { display: flex; align-items: center; gap: .65rem; min-height: 3rem; margin: 0 -1rem; padding: .55rem 1rem; border-radius: var(--r-control);
          list-style: none; cursor: pointer; font: 650 .95rem/1.35 var(--ui); color: var(--c-def); }
summary::-webkit-details-marker { display: none; }
summary::before { content: ""; flex: none; width: .5rem; height: .5rem; margin: 0 .15rem; border: solid currentColor; border-width: 0 2.5px 2.5px 0;
                  transform: rotate(-45deg); transition: transform .15s; }
summary:hover { background: color-mix(in srgb, var(--c-def) 8%, var(--papel)); }
details[open] > summary::before { transform: rotate(45deg); }

/* Árbol / clasificación */
ul.arbol, ul.arbol ul { list-style: none; margin: 0; padding: 0; }
ul.arbol { margin: 1.1rem 0; }
ul.arbol ul { margin-left: .5rem; padding-left: 1rem; border-left: 2px solid color-mix(in srgb, var(--c-def) 35%, var(--papel)); }
ul.arbol li { margin: .25rem 0; }
ul.arbol ul > li::before { content: "— "; color: var(--c-def); }
ul.arbol > li > strong:first-child { color: var(--c-def); }

/* Cadena causa → efecto */
ol.cadena { list-style: none; display: grid; gap: 1.7rem; margin: 1.1rem 0; padding: 0; }
ol.cadena > li { position: relative; padding: .7rem 1rem; border-radius: var(--r-control); text-align: center;
                 background: var(--papel); box-shadow: var(--sombra); }
ol.cadena > li:not(:last-child)::after { content: "↓"; position: absolute; left: 50%; bottom: -1.65rem;
                                         transform: translateX(-50%); color: var(--c-def); font-weight: 700; }

/* Método Cornell */
.cornell { margin: 1.1rem 0; overflow: hidden; border-radius: var(--r-tarjeta); background: var(--papel); box-shadow: var(--sombra); }
.cornell .fila { display: grid; grid-template-columns: 30% 1fr; border-bottom: 1px solid var(--linea); }
.cornell .pregunta { padding: .8rem 1rem; font-weight: 650; background: color-mix(in srgb, var(--c-clave) var(--tinte), var(--papel)); }
.cornell .notas, .cornell .sintesis { padding: .8rem 1rem; }

@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }

/* Móvil. Tablas: cada fila pasa a tarjeta, solo con CSS; cada <td> lleva data-l con la cabecera de su columna
   (lo escribe scripts/etiquetar_tablas.py al generar el HTML). Las de las figuras se quedan como tabla. */
@media screen and (max-width: 34rem) {
  .cornell .fila { grid-template-columns: 1fr; }
  table:not(figure table):has(td[data-l]) { display: block; overflow: visible; border: 0; border-radius: 0; background: none; box-shadow: none; }
  table:not(figure table):has(td[data-l]) thead { display: none; }
  table:not(figure table):has(td[data-l]) tbody { display: grid; gap: .75rem; }
  table:not(figure table):has(td[data-l]) tr { display: block; overflow: hidden; padding: .35rem 0; border-radius: var(--r-control);
                                               background: var(--papel); box-shadow: var(--sombra); }
  table:not(figure table):has(td[data-l]) :is(td, tbody th) { display: block; padding: .4rem 1rem; border: 0; }
  table:not(figure table):has(td[data-l]) tbody th { margin-top: -.35rem; padding-block: .65rem; }
  table:not(figure table) td[data-l]:not([data-l=""])::before { content: attr(data-l); display: block; font: 700 .78rem/1.5 var(--ui); color: var(--c-def); }
}

/* Impresión: blanco y negro, sin fondos ni sombras; los <details> salen desplegados */
@media print {
  @page { size: A4; margin: 1.8cm 1.6cm; }
  :root { --papel: #fff; --pagina: #fff; --tinta: #000; --suave: #333; --linea: #888; --c-def: #000; --c-ejemplo: #000; --c-ojo: #000;
          --c-clave: #000; --sobre: #000; --banda: #fff; --sobre-banda: #000; --tinte: 0%; --sombra: none; --r-tarjeta: 6px; --r-control: 6px; }
  body { font-size: 11pt; }
  main { max-width: none; padding: 0; }
  main > header { margin-bottom: 1rem; padding: 0 0 .6rem; border-image: none; border-bottom: 2px solid #000; }
  nav.tipos, .leyenda { display: none; }
  nav.indice { position: static; width: auto; padding: 0; overflow: visible; border-radius: 0; }
  nav.indice ol { display: block; columns: 2; }
  nav.indice a { min-height: 0; padding: .1rem 0; white-space: normal; }
  nav.indice a:target-current { background: none; color: #000; }
  h1 { font-size: 20pt; }
  h2 { font-size: 15pt; border-bottom-width: 1px; }
  h1, h2, h3, h4, summary { break-after: avoid; }
  a { color: inherit; text-decoration: none; }
  .caja, .cornell, table, figure, ol.pasos > li, ol.cadena > li { border: 1px solid #888; }
  .etiqueta, ol.pasos > li::before { background: none; border: 1px solid #000; }
  thead th { border-bottom: 1.5px solid #000; font-weight: 700; }
  tbody th { background: none; }
  ol.linea-tiempo { padding-left: .6rem; }
  .caja, table, figure, ol.pasos > li, ol.linea-tiempo > li, ol.cadena > li, .cornell .fila { break-inside: avoid; }
  .scroll, figure { overflow: visible; }
  details::details-content { display: block; block-size: auto; content-visibility: visible; opacity: 1; }
  summary::before { display: none; }
}
</style>
</head>
<body>
<main>
<header>
  <h1>TÍTULO DEL TEMA</h1>
  <p class="subtitulo">Asignatura · extensión elegida</p>
  <div class="leyenda">
    <span class="def">Definición</span>
    <span class="ejemplo">Ejemplo</span>
    <span class="ojo">Ojo</span>
    <span class="clave">Dato clave</span>
  </div>
</header>

<!-- Índice: con dos o más secciones, un enlace por <h2 id="…">. Con una sola, borrarlo.
     En documentos de más de 30 páginas, nav.indice (ver references/estructuras.md). -->
<nav class="tipos" aria-label="Secciones">
  <a href="#seccion-1">SECCIÓN 1</a>
  <a href="#seccion-2">SECCIÓN 2</a>
</nav>

<!-- Contenido. Cajas disponibles:
<div class="caja def"><span class="etiqueta">Definición</span><p>…</p></div>
<div class="caja ejemplo"><span class="etiqueta">Ejemplo</span><p>…</p></div>
<div class="caja ojo"><span class="etiqueta">Ojo</span><p>…</p></div>
<div class="caja clave"><span class="etiqueta">Dato clave</span><p>…</p></div>
Solución plegable (en papel sale desplegada):
<details><summary>Ver solución</summary><p>…</p></details>
Estructuras: ver references/estructuras.md -->

</main>
</body>
</html>
```

---

## Anexo: `plantilla-problemas.html`

```html
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Apuntes: ASIGNATURA, examen de problemas</title>
<style>
/* Formato "examen de problemas". Mismas reglas comunes que plantilla-base.html, más las del formato.
   Solo fuentes del sistema: nada de Google Fonts ni recursos externos. */
:root {
  /* Paleta: copiar aquí los 6 valores de references/paletas.md (y la fuente). Es lo único que cambia por asignatura. */
  --fondo: #ffffff;
  --texto: #1f1f1f;
  --def: #1f5f8b;
  --ejemplo: #2e6b30;
  --ojo: #a3261b;
  --clave: #7a4b00;
  --fuente: system-ui, "Segoe UI", Roboto, Arial, sans-serif;

  /* Derivados de la paleta: no se tocan. Los componentes usan solo estos; el modo oscuro y la impresión los cambian. */
  --papel: var(--fondo);
  --pagina: color-mix(in srgb, var(--def) 7%, var(--fondo));
  --tinta: var(--texto);
  --suave: color-mix(in srgb, var(--texto) 74%, var(--fondo));
  --linea: color-mix(in srgb, var(--texto) 16%, var(--fondo));
  --c-def: var(--def);
  --c-ejemplo: var(--ejemplo);
  --c-ojo: var(--ojo);
  --c-clave: var(--clave);
  --sobre: var(--fondo);
  --banda: color-mix(in srgb, var(--def) 50%, #000);
  --sobre-banda: #fff;
  --tinte: 10%;

  /* Mismas medidas que creador-tests: tarjetas 20px, controles 12px, etiquetas en píldora */
  --ancho: 52rem;
  --r-tarjeta: 20px;
  --r-control: 12px;
  --sombra: 0 1px 2px color-mix(in srgb, var(--def) 8%, transparent), 0 12px 32px -10px color-mix(in srgb, var(--def) 24%, transparent);
  --ui: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color-scheme: light dark;
}
@media screen and (prefers-color-scheme: dark) {
  :root {
    --papel: color-mix(in srgb, var(--texto) 85%, #000);
    --pagina: color-mix(in srgb, var(--texto) 62%, #000);
    --tinta: color-mix(in srgb, #fff 90%, var(--texto));
    --suave: color-mix(in srgb, #fff 66%, var(--texto));
    --linea: color-mix(in srgb, #fff 18%, var(--texto));
    --c-def: color-mix(in srgb, var(--def) 50%, #fff);
    --c-ejemplo: color-mix(in srgb, var(--ejemplo) 50%, #fff);
    --c-ojo: color-mix(in srgb, var(--ojo) 50%, #fff);
    --c-clave: color-mix(in srgb, var(--clave) 50%, #fff);
    --sobre: var(--pagina);
    --sombra: 0 1px 2px rgb(0 0 0 / .3), 0 12px 32px -10px rgb(0 0 0 / .55);
  }
}

* { box-sizing: border-box; }
html, body { overflow-x: clip; }
html { scroll-padding-top: 4.75rem; }
body { margin: 0; background: var(--pagina); color: var(--tinta); font: 17px/1.55 var(--fuente); overflow-wrap: break-word; }
main { max-width: var(--ancho); margin: 0 auto; padding: 0 1rem 3.5rem; }
h1, h2, h3, h4 { line-height: 1.2; text-wrap: balance; }
h1 { margin: 0; font-size: clamp(1.8rem, 1.2rem + 3vw, 2.6rem); letter-spacing: -.015em; }
h2 { width: fit-content; margin: 2.6rem 0 .9rem; padding-bottom: .3rem; font-size: 1.55rem; letter-spacing: -.01em;
     border-bottom: 3px solid var(--c-def); }
h3 { margin: 1.8rem 0 .5rem; font-size: 1.2rem; }
h4 { margin: 1.2rem 0 .3rem; font-size: 1.02rem; }
p { margin: .6rem 0; }
a { color: var(--c-def); text-underline-offset: .15em; }
sub, sup { line-height: 0; }
pre { overflow-x: auto; }
:focus-visible { outline: 3px solid var(--c-def); outline-offset: 3px; border-radius: 4px; }

/* Color de cada tipo: lo usan cajas, leyenda y etiquetas */
.def, .idea { --c: var(--c-def); }
.ejemplo { --c: var(--c-ejemplo); }
.ojo { --c: var(--c-ojo); }
.clave { --c: var(--c-clave); }

/* Cabecera: banda a todo el ancho. La pinta border-image, que sobresale sin ensanchar la página */
main > header { margin-bottom: 1.6rem; padding: 2.6rem 0 1.8rem; color: var(--sobre-banda);
                border-image: conic-gradient(var(--banda) 0 0) fill 0 / 0 / 0 100vmax; }
.subtitulo { margin: .5rem 0 0; font-size: .97rem; color: var(--suave); }
header .subtitulo { color: color-mix(in srgb, var(--sobre-banda) 82%, var(--banda)); }
/* Leyenda: solo con los tipos de caja que aparezcan */
.leyenda { display: flex; flex-wrap: wrap; gap: .45rem; margin-top: 1.2rem; font: 600 .82rem/1.35 var(--ui); }
.leyenda span { display: inline-flex; align-items: center; gap: .45rem; padding: .28rem .8rem; border-radius: 999px;
                background: color-mix(in srgb, var(--sobre-banda) 13%, var(--banda)); }
.leyenda span::before { content: ""; width: .6rem; height: .6rem; border-radius: 50%; background: color-mix(in srgb, var(--c) 50%, #fff); }

/* Índice en píldoras, fijo al hacer scroll. nav.tipos es solo de pantalla; nav.indice (documentos largos) también va a Word */
nav.indice, nav.tipos { position: sticky; top: .5rem; z-index: 2; width: fit-content; max-width: 100%; margin: 0 auto 1.6rem; padding: .3rem;
                        overflow-x: auto; scrollbar-width: none; scroll-target-group: auto; border-radius: 999px;
                        background: var(--banda); box-shadow: var(--sombra); font: 600 .88rem/1.2 var(--ui); }
nav.indice::-webkit-scrollbar, nav.tipos::-webkit-scrollbar { display: none; }
nav.tipos, nav.indice ol { display: flex; gap: .2rem; }
nav.indice ol { list-style: none; margin: 0; padding: 0; }
nav.indice h2 { position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; border: 0; overflow: hidden; clip-path: inset(50%); }
nav.indice a, nav.tipos a { flex: none; display: inline-flex; align-items: center; min-height: 2.5rem; padding: .35rem 1rem; border-radius: 999px;
                            color: var(--sobre-banda); text-decoration: none; white-space: nowrap; transition: background-color .15s; }
nav.indice a:hover, nav.tipos a:hover { background: color-mix(in srgb, var(--sobre-banda) 14%, var(--banda)); }
nav.indice a:focus-visible, nav.tipos a:focus-visible { outline-color: var(--sobre-banda); outline-offset: -4px; }
nav.indice a:target-current, nav.tipos a:target-current { background: var(--sobre-banda); color: var(--banda); }
nav.indice a:target-current:focus-visible, nav.tipos a:target-current:focus-visible { outline-color: var(--banda); }

/* Cajas semánticas: siempre con <span class="etiqueta"> */
.caja { margin: 1.1rem 0; padding: 1.05rem 1.25rem 1.1rem; border-radius: var(--r-tarjeta); box-shadow: var(--sombra);
        border: 1px solid color-mix(in srgb, var(--c) 28%, var(--papel)); background: color-mix(in srgb, var(--c) var(--tinte), var(--papel)); }
.caja > :last-child { margin-bottom: 0; }
.etiqueta { display: table; margin-bottom: .5rem; padding: .16rem .75rem; border-radius: 999px; font: 700 .8rem/1.45 var(--ui);
            background: var(--c); color: var(--sobre); }

.porque { margin: .8rem 0; padding-left: .9rem; border-left: 3px dotted var(--c-clave); font-size: .96rem; }
.analogia { margin: 1.1rem 0; padding: .8rem 1.1rem; border: 2px dashed color-mix(in srgb, var(--c-def) 45%, var(--papel));
            border-radius: var(--r-control); background: var(--papel); font-style: italic; }

/* Pasos numerados */
ol.pasos { list-style: none; counter-reset: paso; display: grid; gap: .65rem; margin: 1.1rem 0; padding: 0; }
ol.pasos > li { counter-increment: paso; position: relative; min-height: 4rem; padding: .95rem 1.15rem .95rem 4.1rem;
                border-radius: var(--r-control); background: var(--papel); box-shadow: var(--sombra); }
ol.pasos > li::before { content: counter(paso); position: absolute; left: 1rem; top: .95rem; width: 2.1rem; height: 2.1rem;
                        display: grid; place-items: center; border-radius: 50%; font: 700 1rem/1 var(--ui);
                        background: var(--c-def); color: var(--sobre); }
.paso-titulo { display: block; font-weight: 700; }

/* Línea de tiempo: una tarjeta con la línea dentro */
ol.linea-tiempo { list-style: none; margin: 1.1rem 0; padding: 1.3rem 1.25rem .3rem 1.6rem; border-radius: var(--r-tarjeta);
                  background: var(--papel); box-shadow: var(--sombra); }
ol.linea-tiempo > li { position: relative; padding: 0 0 1.05rem 1.5rem; border-left: 3px solid color-mix(in srgb, var(--c-def) 35%, var(--papel)); }
ol.linea-tiempo > li:last-child { border-color: transparent; }
ol.linea-tiempo > li::before { content: ""; position: absolute; left: -.55rem; top: 0; width: .95rem; height: .95rem;
                               border-radius: 50%; background: var(--papel); border: 3px solid var(--c-def); }
.fecha { display: block; margin-bottom: .2rem; font: 700 .88rem/1.1 var(--ui); color: var(--c-def); }

/* Tablas. Con más de 4 columnas, dentro de <div class="scroll"> */
table { width: 100%; margin: 1.1rem 0; border-collapse: separate; border-spacing: 0; overflow: hidden; border-radius: var(--r-control);
        background: var(--papel); box-shadow: var(--sombra); font-size: .94rem; }
th, td { padding: .65rem .85rem; border-bottom: 1px solid var(--linea); text-align: left; vertical-align: top; }
thead th { border-bottom: 0; background: var(--banda); color: var(--sobre-banda); font: 600 .88rem/1.4 var(--ui); }
tbody th { font-weight: 650; background: color-mix(in srgb, var(--c-def) 7%, var(--papel)); }
tbody tr:last-child > * { border-bottom: 0; }
.scroll { overflow-x: auto; margin: 0 -1rem; padding: 0 1rem .8rem; }

/* Figuras: tarjeta con el dibujo y su pie */
figure { margin: 1.1rem 0; padding: 1rem; overflow-x: auto; border-radius: var(--r-tarjeta); background: var(--papel); box-shadow: var(--sombra); }
figure svg, figure img { display: block; max-width: 100%; height: auto; margin: 0 auto; }
figcaption { margin-top: .5rem; font-size: .88rem; color: var(--suave); }

/* Dentro de otra tarjeta no se repite la sombra */
.caja table, .caja figure, figure table, details table { box-shadow: none; }
.caja figure { border-radius: var(--r-control); }

/* Soluciones plegables */
details { margin: 1.1rem 0; padding: 0 1rem; border: 1px solid var(--linea); border-radius: var(--r-control); background: var(--papel); }
summary { display: flex; align-items: center; gap: .65rem; min-height: 3rem; margin: 0 -1rem; padding: .55rem 1rem; border-radius: var(--r-control);
          list-style: none; cursor: pointer; font: 650 .95rem/1.35 var(--ui); color: var(--c-def); }
summary::-webkit-details-marker { display: none; }
summary::before { content: ""; flex: none; width: .5rem; height: .5rem; margin: 0 .15rem; border: solid currentColor; border-width: 0 2.5px 2.5px 0;
                  transform: rotate(-45deg); transition: transform .15s; }
summary:hover { background: color-mix(in srgb, var(--c-def) 8%, var(--papel)); }
details[open] > summary::before { transform: rotate(45deg); }

/* Árbol / clasificación */
ul.arbol, ul.arbol ul { list-style: none; margin: 0; padding: 0; }
ul.arbol { margin: 1.1rem 0; }
ul.arbol ul { margin-left: .5rem; padding-left: 1rem; border-left: 2px solid color-mix(in srgb, var(--c-def) 35%, var(--papel)); }
ul.arbol li { margin: .25rem 0; }
ul.arbol ul > li::before { content: "— "; color: var(--c-def); }
ul.arbol > li > strong:first-child { color: var(--c-def); }

/* Cadena causa → efecto */
ol.cadena { list-style: none; display: grid; gap: 1.7rem; margin: 1.1rem 0; padding: 0; }
ol.cadena > li { position: relative; padding: .7rem 1rem; border-radius: var(--r-control); text-align: center;
                 background: var(--papel); box-shadow: var(--sombra); }
ol.cadena > li:not(:last-child)::after { content: "↓"; position: absolute; left: 50%; bottom: -1.65rem;
                                         transform: translateX(-50%); color: var(--c-def); font-weight: 700; }

/* Método Cornell */
.cornell { margin: 1.1rem 0; overflow: hidden; border-radius: var(--r-tarjeta); background: var(--papel); box-shadow: var(--sombra); }
.cornell .fila { display: grid; grid-template-columns: 30% 1fr; border-bottom: 1px solid var(--linea); }
.cornell .pregunta { padding: .8rem 1rem; font-weight: 650; background: color-mix(in srgb, var(--c-clave) var(--tinte), var(--papel)); }
.cornell .notas, .cornell .sintesis { padding: .8rem 1rem; }

/* ---- Solo del formato "examen de problemas" ---- */

/* 1. Tabla de decisión: la columna "Qué usas" es la respuesta */
table.decision td:first-child { font-weight: 650; }
table.decision td:nth-child(3) { font-weight: 700; color: var(--c-def); }

/* 3. Teoría: fórmula destacada */
.formula { margin: .9rem 0; padding: .8rem 1.1rem; overflow-x: auto; border-radius: var(--r-control); font-weight: 700; white-space: pre-wrap;
           border: 1px solid color-mix(in srgb, var(--c-def) 28%, var(--papel)); color: var(--c-def); background: color-mix(in srgb, var(--c-def) var(--tinte), var(--papel)); }
.tema { margin: 1.2rem 0 2.2rem; }

/* 4. Ejercicios por tipo */
article.ejercicio { margin: 2.4rem 0; }
article.ejercicio h3 { margin-top: .6rem; }
.etiqueta-ej { display: inline-block; padding: .2rem .8rem; border-radius: 999px; font: 600 .82rem/1.45 var(--ui);
               color: var(--c-def); background: color-mix(in srgb, var(--c-def) 13%, var(--papel)); }
.enunciado { margin: 1.1rem 0; padding: 1.05rem 1.25rem; border-radius: var(--r-tarjeta); box-shadow: var(--sombra);
             border: 1px solid color-mix(in srgb, var(--c-clave) 28%, var(--papel)); background: color-mix(in srgb, var(--c-clave) var(--tinte), var(--papel)); }
.enunciado::before { content: "Enunciado"; display: table; padding: .16rem .75rem; border-radius: 999px; font: 700 .8rem/1.45 var(--ui);
                     background: var(--c-clave); color: var(--sobre); }
.enunciado > :last-child { margin-bottom: 0; }
/* La "hoja": papel rayado con margen, como la solución que se entrega */
.hoja { position: relative; margin: 1.1rem 0; padding: .75rem 1.25rem .75rem 2.6rem; line-height: 2rem; overflow: hidden;
        border-radius: var(--r-tarjeta); box-shadow: var(--sombra);
        background: var(--papel) repeating-linear-gradient(to bottom, transparent 0 calc(2rem - 1px),
                    color-mix(in srgb, var(--c-def) 16%, var(--papel)) calc(2rem - 1px) 2rem) 0 .75rem; }
.hoja::before { content: ""; position: absolute; left: 1.7rem; top: 0; bottom: 0;
                border-left: 2px solid color-mix(in srgb, var(--c-ojo) 40%, var(--papel)); }
.hoja p { margin: 0; white-space: pre-wrap; }
.hoja .apartado { font-weight: 700; color: var(--c-def); }
.hoja table { width: auto; margin: .5rem 0; line-height: 1.4; box-shadow: none; border: 1px solid var(--linea); }
.hoja .conclusion { margin: .5rem 0; padding: .55rem .9rem; line-height: 1.6; border-radius: var(--r-control);
                    background: color-mix(in srgb, var(--c-def) var(--tinte), var(--papel)); }
.resultado { padding: .05rem .5rem; border-radius: 6px; font-weight: 700; white-space: nowrap; background: var(--c-def); color: var(--sobre); }

/* 5. Gráficas: SVG inline generado por el script del final; la tabla de datos queda siempre debajo */
figure.grafica { max-width: 31rem; line-height: 1.5; }
figure.grafica svg { width: 100%; }
figure.grafica table { width: auto; margin: .6rem 0 0; font-size: .82rem; }
figure.grafica :is(th, td) { padding: .35rem .75rem; }
.hoja figure.grafica { margin: .5rem 0; box-shadow: none; border: 1px solid var(--linea); border-radius: var(--r-control); }
.s0 { color: var(--c-def); } .s1 { color: var(--c-ojo); } .s2 { color: var(--c-ejemplo); }
.r0 { color: var(--c-ojo); } .r1 { color: var(--c-clave); }

/* 6. Checklist final y 7. Plan de hoy */
ul.checklist { list-style: none; display: grid; gap: .55rem; margin: 1.1rem 0; padding: 0; }
ul.checklist li { position: relative; padding: .7rem 1.1rem .7rem 3rem; border-radius: var(--r-control); background: var(--papel); box-shadow: var(--sombra); }
ul.checklist li::before { content: ""; position: absolute; left: 1.1rem; top: 1rem; width: 1.05rem; height: 1.05rem;
                          border: 2px solid var(--c-ejemplo); border-radius: 5px; }
section.plan-hoy { margin: 1.6rem 0; padding: 1.25rem; border-radius: var(--r-tarjeta); background: var(--papel); box-shadow: var(--sombra); }
section.plan-hoy h2 { margin-top: 0; }
section.plan-hoy ol { list-style: none; margin: .8rem 0 0; padding: 0; }
section.plan-hoy label { display: flex; gap: .7rem; align-items: flex-start; padding: .45rem 0; cursor: pointer; }
section.plan-hoy input { flex: none; width: 1.25rem; height: 1.25rem; margin: .2rem 0 0; accent-color: var(--c-def); }
.duracion { flex: none; min-width: 3.8rem; font-weight: 700; color: var(--c-def); }
section.plan-hoy li.hecha .tarea { text-decoration: line-through; color: var(--suave); }

@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }

/* Móvil. Tablas: cada fila pasa a tarjeta, solo con CSS; cada <td> lleva data-l con la cabecera de su columna
   (lo escribe scripts/etiquetar_tablas.py al generar el HTML). Las de las figuras se quedan como tabla. */
@media screen and (max-width: 34rem) {
  .cornell .fila { grid-template-columns: 1fr; }
  table:not(figure table):has(td[data-l]) { display: block; overflow: visible; border: 0; border-radius: 0; background: none; box-shadow: none; }
  table:not(figure table):has(td[data-l]) thead { display: none; }
  table:not(figure table):has(td[data-l]) tbody { display: grid; gap: .75rem; }
  table:not(figure table):has(td[data-l]) tr { display: block; overflow: hidden; padding: .35rem 0; border-radius: var(--r-control);
                                               background: var(--papel); box-shadow: var(--sombra); }
  table:not(figure table):has(td[data-l]) :is(td, tbody th) { display: block; padding: .4rem 1rem; border: 0; }
  table:not(figure table):has(td[data-l]) tbody th { margin-top: -.35rem; padding-block: .65rem; }
  table:not(figure table) td[data-l]:not([data-l=""])::before { content: attr(data-l); display: block; font: 700 .78rem/1.5 var(--ui); color: var(--c-def); }
}

/* Impresión: blanco y negro, sin fondos ni sombras; los <details> salen desplegados */
@media print {
  @page { size: A4; margin: 1.8cm 1.6cm; }
  :root { --papel: #fff; --pagina: #fff; --tinta: #000; --suave: #333; --linea: #888; --c-def: #000; --c-ejemplo: #000; --c-ojo: #000;
          --c-clave: #000; --sobre: #000; --banda: #fff; --sobre-banda: #000; --tinte: 0%; --sombra: none; --r-tarjeta: 6px; --r-control: 6px; }
  body { font-size: 11pt; }
  main { max-width: none; padding: 0; }
  main > header { margin-bottom: 1rem; padding: 0 0 .6rem; border-image: none; border-bottom: 2px solid #000; }
  nav.tipos, .leyenda { display: none; }
  nav.indice { position: static; width: auto; padding: 0; overflow: visible; border-radius: 0; }
  nav.indice ol { display: block; columns: 2; }
  nav.indice a { min-height: 0; padding: .1rem 0; white-space: normal; }
  nav.indice a:target-current { background: none; color: #000; }
  h1 { font-size: 20pt; }
  h2 { font-size: 15pt; border-bottom-width: 1px; }
  h1, h2, h3, h4, summary { break-after: avoid; }
  a { color: inherit; text-decoration: none; }
  .caja, .cornell, table, figure, ol.pasos > li, ol.cadena > li { border: 1px solid #888; }
  .etiqueta, ol.pasos > li::before { background: none; border: 1px solid #000; }
  thead th { border-bottom: 1.5px solid #000; font-weight: 700; }
  tbody th { background: none; }
  ol.linea-tiempo { padding-left: .6rem; }
  .caja, table, figure, ol.pasos > li, ol.linea-tiempo > li, ol.cadena > li, .cornell .fila { break-inside: avoid; }
  .scroll, figure { overflow: visible; }
  details::details-content { display: block; block-size: auto; content-visibility: visible; opacity: 1; }
  summary::before { display: none; }
  section.plan-hoy { display: none; }
  .enunciado, .hoja, .formula, ul.checklist li { border: 1px solid #888; }
  .hoja { background: none; }
  .hoja .conclusion { padding: .2rem 0; }
  .enunciado::before { background: none; border: 1px solid #000; }
  .etiqueta-ej { padding: 0; background: none; }
  .resultado { background: none; border: 1.5px solid #000; }
  .enunciado, .formula, ul.checklist li { break-inside: avoid; }
}
</style>
</head>
<body>
<main>
<header>
  <h1>TÍTULO: ASIGNATURA, TEMAS</h1>
  <p class="subtitulo">Nivel · de dónde salen los ejercicios (exámenes de qué años, o "ejercicios de ejemplo: no hay exámenes anteriores")</p>
  <div class="leyenda">
    <span class="idea">La idea</span>
    <span class="ejemplo">Ejemplo</span>
    <span class="ojo">Ojo</span>
  </div>
</header>

<!-- 7. OPCIONAL: solo si el usuario da fecha y tiempo disponible. Si no, borrar la sección entera y su script.
<section class="plan-hoy" id="hoy" data-clave="plan-TEMA-FECHA">
  <h2>Plan de hoy, DÍA: …</h2>
  <p class="subtitulo">Unas N horas. Si falta tiempo, prioriza … <span class="progreso"></span></p>
  <ol>
    <li><label><input type="checkbox" id="t1"><span class="duracion">20 min</span><span class="tarea"><a href="#e1">Ejercicio 1</a>: rehazlo sin mirar.</span></label></li>
  </ol>
</section>
-->

<section id="decision">
  <h2>Qué método usar según los datos</h2>
  <div class="scroll"><table class="decision">
    <thead><tr><th>Te preguntan por…</th><th>Lo que sabes</th><th>Qué usas</th><th>Resultado o distribución</th></tr></thead>
    <tbody>
      <tr><td data-l="Te preguntan por…">…</td><td data-l="Lo que sabes">…</td><td data-l="Qué usas">…</td><td data-l="Resultado o distribución">…</td></tr>
    </tbody>
  </table></div>
</section>

<nav class="tipos" aria-label="Tipos de ejercicio">
  <a href="#teoria">Teoría</a>
  <a href="#e1">TIPO 1</a>
  <a href="#entregar">Antes de entregar</a>
</nav>

<section id="teoria">
  <h2>Teoría</h2>
  <!-- Cada tema, en este orden: La idea → por qué → fórmula → ejemplo pequeño → tabla resumen -->
  <div class="tema" id="t1">
    <h3>1. TEMA</h3>
    <div class="caja idea"><span class="etiqueta">La idea</span><p>Una frase.</p><p class="analogia">Analogía: …</p></div>
    <p class="porque">Por qué …</p>
    <p class="formula">FÓRMULA</p>
    <div class="caja ejemplo"><span class="etiqueta">Ejemplo</span><p>Números pequeños.</p></div>
    <table class="resumen"><thead><tr><th>…</th><th>…</th></tr></thead><tbody><tr><td data-l="…">…</td><td data-l="…">…</td></tr></tbody></table>
  </div>
</section>

<section id="ejercicios">
  <h2>Ejercicios por tipo, resueltos como en el examen</h2>
  <article class="ejercicio" id="e1">
    <span class="etiqueta-ej">Tema 1 · cae en N de M exámenes · P puntos</span>
    <h3>1. TIPO DE EJERCICIO</h3>
    <div class="enunciado"><p>…</p></div>
    <div class="hoja">
      <p class="apartado">a)</p>
      <p>Datos, planteamiento, cálculos.</p>
      <!-- Gráfica: el script dibuja el SVG; la tabla de datos se queda (accesible e imprimible).
      <figure class="grafica" data-x="t (s)" data-y="x (m)"
              data-series='[{"nombre":"A","puntos":[[0,0],[10,100]]}]'>
        <figcaption>Qué muestra la gráfica.</figcaption>
        <table><thead><tr><th>t (s)</th><th>x A (m)</th></tr></thead><tbody><tr><td data-l="t (s)">0</td><td data-l="x A (m)">0</td></tr></tbody></table>
      </figure> -->
      <p class="conclusion">Conclusión en palabras del enunciado: <span class="resultado">RESULTADO</span>.</p>
    </div>
    <div class="caja ojo"><span class="etiqueta">Ojo</span><p>El error típico de este tipo.</p></div>
  </article>
</section>

<section id="entregar">
  <h2>Antes de entregar</h2>
  <ul class="checklist">
    <li>¿…? (los fallos que más puntos quitan)</li>
  </ul>
</section>

</main>
<script>
/* Gráficas en SVG inline, sin librerías. Cada figure.grafica elige su tipo con data-tipo:
   - "lineas" (por defecto): data-series='[{"nombre": "A", "puntos": [[x, y], …], "relleno": false}]'
   - "dispersion": data-puntos='[[x, y], …]' y, opcional, data-recta='[a, b]' (y = a + b·x)
   - "region": la curva sale de data-f (expresión en x, p. ej. "Math.exp(-x*x/2)", con data-desde y data-hasta)
     o de data-puntos; data-regiones='[[a, b], [c, d]]' (una o dos zonas sombreadas) y
     data-marca='{"x": 1.73, "texto": "t = 1,73"}' (línea vertical con etiqueta).
   Todas usan data-x y data-y para los ejes y el figcaption como texto alternativo. */
var Graficas = (function () {
  var W = 420, H = 260, M = { i: 48, d: 14, a: 16, b: 38 };
  function esc(t) { return String(t == null ? "" : t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
  function num(v) { return String(Math.round(v * 100) / 100).replace(".", ","); }
  function paso(min, max) {
    var r = max - min || 1, p = Math.pow(10, Math.floor(Math.log10(r / 4)));
    return p * [1, 2, 5, 10].find(function (k) { return r / (p * k) <= 6; });
  }
  function f1(v) { return v.toFixed(1); }
  /* Ejes, rejilla y escalas para unos puntos dados; devuelve las funciones de escala y el SVG de fondo. */
  function ejes(pts, cfg) {
    var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; }).concat(0);
    var x0 = Math.min.apply(null, xs.concat(cfg.desdeCero === false ? [] : [0])), x1 = Math.max.apply(null, xs);
    var y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    if (cfg.desdeCero === false) x0 = Math.min.apply(null, xs);
    var px = function (x) { return M.i + (x - x0) / (x1 - x0 || 1) * (W - M.i - M.d); };
    var py = function (y) { return H - M.b - (y - y0) / (y1 - y0 || 1) * (H - M.a - M.b); };
    var base = py(Math.max(y0, Math.min(0, y1))), s = '<g fill="currentColor" font-size="11" style="color:var(--suave)">';
    var sx = paso(x0, x1), sy = paso(y0, y1), x, y;
    for (x = Math.ceil(x0 / sx) * sx; x <= x1 + 1e-9; x += sx)
      s += '<line x1="' + f1(px(x)) + '" x2="' + f1(px(x)) + '" y1="' + f1(base) + '" y2="' + f1(base + 4) + '" stroke="currentColor"/><text x="' + f1(px(x)) + '" y="' + f1(H - M.b + 16) + '" text-anchor="middle">' + num(x) + "</text>";
    for (y = Math.ceil(y0 / sy) * sy; y <= y1 + 1e-9; y += sy)
      s += '<line x1="' + M.i + '" x2="' + (W - M.d) + '" y1="' + f1(py(y)) + '" y2="' + f1(py(y)) + '" stroke="currentColor" stroke-opacity=".15"/><text x="' + (M.i - 6) + '" y="' + f1(py(y) + 4) + '" text-anchor="end">' + num(y) + "</text>";
    s += '<line x1="' + M.i + '" x2="' + (W - M.d) + '" y1="' + f1(base) + '" y2="' + f1(base) + '" stroke="currentColor"/>';
    s += '<line x1="' + M.i + '" x2="' + M.i + '" y1="' + M.a + '" y2="' + (H - M.b) + '" stroke="currentColor"/>';
    s += '<text x="' + (W - M.d) + '" y="' + (H - 4) + '" text-anchor="end">' + esc(cfg.ejeX) + '</text><text x="' + (M.i + 4) + '" y="' + (M.a - 4) + '">' + esc(cfg.ejeY) + "</text></g>";
    return { px: px, py: py, base: base, fondo: s };
  }
  function svg(cuerpo, cfg) {
    return '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + esc(cfg.titulo || "Gráfica") + '">' + cuerpo + "</svg>";
  }
  function trazo(pts, e) { return pts.map(function (p, j) { return (j ? "L" : "M") + f1(e.px(p[0])) + " " + f1(e.py(p[1])); }).join(""); }
  function rotulo(x, y, texto, clase) {
    return '<text class="' + clase + '" x="' + f1(x) + '" y="' + f1(Math.max(M.a + 12, y)) + '" fill="currentColor" font-size="12" font-weight="700" text-anchor="end">' + esc(texto) + "</text>";
  }

  function lineas(cfg) {
    var todos = [];
    cfg.series.forEach(function (s) { todos = todos.concat(s.puntos); });
    var e = ejes(todos, cfg), c = e.fondo;
    cfg.series.forEach(function (s, i) {
      var d = trazo(s.puntos, e), a = s.puntos[0], b = s.puntos[s.puntos.length - 1], u = b;
      c += '<g class="s' + (i % 3) + '" fill="none" stroke="currentColor" stroke-width="2.5">';
      if (s.relleno) c += '<path d="' + d + "L" + f1(e.px(b[0])) + " " + f1(e.base) + "L" + f1(e.px(a[0])) + " " + f1(e.base) + 'Z" fill="currentColor" fill-opacity=".15" stroke="none"/>';
      c += '<path d="' + d + '"' + (i % 2 ? ' stroke-dasharray="7 4"' : "") + "/></g>";
      c += rotulo(e.px(u[0]) - 4, e.py(u[1]) - 8, s.nombre || "", "s" + (i % 3));
    });
    return svg(c, cfg);
  }

  function dispersion(cfg) {
    var pts = cfg.puntos, e = ejes(pts, cfg), c = e.fondo;
    if (cfg.recta) {
      var a = cfg.recta[0], b = cfg.recta[1], xs = pts.map(function (p) { return p[0]; });
      var xa = Math.min.apply(null, xs), xb = Math.max.apply(null, xs);
      c += '<line class="recta s1" x1="' + f1(e.px(xa)) + '" y1="' + f1(e.py(a + b * xa)) + '" x2="' + f1(e.px(xb)) + '" y2="' + f1(e.py(a + b * xb)) + '" stroke="currentColor" stroke-width="2" stroke-dasharray="6 4"/>';
    }
    pts.forEach(function (p) { c += '<circle class="punto s0" cx="' + f1(e.px(p[0])) + '" cy="' + f1(e.py(p[1])) + '" r="4.5" fill="currentColor"/>'; });
    return svg(c, cfg);
  }

  function region(cfg) {
    var pts = cfg.puntos;
    if (!pts) {
      var n = 120, d = cfg.desde, h = cfg.hasta, f = cfg.f;
      pts = [];
      for (var k = 0; k <= n; k++) { var x = d + (h - d) * k / n; pts.push([x, f(x)]); }
    }
    var e = ejes(pts, cfg), c = e.fondo;
    (cfg.regiones || []).slice(0, 2).forEach(function (r, i) {
      var zona = pts.filter(function (p) { return p[0] >= r[0] - 1e-9 && p[0] <= r[1] + 1e-9; });
      if (zona.length < 2) return;
      c += '<path class="region r' + i + '" d="' + trazo(zona, e) + "L" + f1(e.px(zona[zona.length - 1][0])) + " " + f1(e.base) + "L" + f1(e.px(zona[0][0])) + " " + f1(e.base) + 'Z" fill="currentColor" fill-opacity=".35"/>';
    });
    c += '<path class="curva" d="' + trazo(pts, e) + '" fill="none" stroke="currentColor" stroke-width="2.5"/>';
    if (cfg.marca) {
      var mx = e.px(cfg.marca.x), top = Math.max(M.a + 14, e.py(Math.max.apply(null, pts.map(function (p) { return p[1]; }))) - 2);
      c += '<g class="marca s0"><line x1="' + f1(mx) + '" x2="' + f1(mx) + '" y1="' + f1(e.base) + '" y2="' + f1(top) + '" stroke="currentColor" stroke-width="3"/>';
      var izq = mx > W / 2;
      c += '<text x="' + f1(mx + (izq ? -6 : 6)) + '" y="' + f1(top + 10) + '" fill="currentColor" font-size="12" font-weight="700" text-anchor="' + (izq ? "end" : "start") + '">' + esc(cfg.marca.texto) + "</text></g>";
    }
    return svg(c, cfg);
  }

  return { lineas: lineas, dispersion: dispersion, region: region };
})();

if (typeof document !== "undefined") (function () {
  function json(v, defecto) { try { return v ? JSON.parse(v) : defecto; } catch (e) { return defecto; } }
  document.querySelectorAll("figure.grafica").forEach(function (fig) {
    var ds = fig.dataset, cap = fig.querySelector("figcaption"), tipo = ds.tipo || "lineas";
    var cfg = { ejeX: ds.x, ejeY: ds.y, titulo: cap ? cap.textContent : "", series: json(ds.series, []),
                puntos: json(ds.puntos, null), recta: json(ds.recta, null), regiones: json(ds.regiones, []),
                marca: json(ds.marca, null), desde: +ds.desde, hasta: +ds.hasta };
    if (ds.f) { try { cfg.f = new Function("x", "return " + ds.f); } catch (e) { return; } }
    if (!Graficas[tipo]) return;
    try { fig.insertAdjacentHTML("afterbegin", Graficas[tipo](cfg)); } catch (e) { /* sin gráfica: queda la tabla de datos */ }
  });
  /* Plan de hoy: casillas guardadas en localStorage (si el navegador no deja, funcionan igual sin guardar) */
  var plan = document.querySelector("section.plan-hoy");
  if (!plan) return;
  var clave = plan.dataset.clave || "plan-hoy", estado = {};
  try { estado = JSON.parse(localStorage.getItem(clave) || "{}"); } catch (e) { estado = {}; }
  var casillas = Array.prototype.slice.call(plan.querySelectorAll("input[type=checkbox]"));
  function pintar() {
    casillas.forEach(function (c) { c.closest("li").classList.toggle("hecha", c.checked); });
    var p = plan.querySelector(".progreso");
    if (p) p.textContent = "Hecho: " + casillas.filter(function (c) { return c.checked; }).length + " de " + casillas.length + ".";
  }
  casillas.forEach(function (c) { c.checked = !!estado[c.id]; });
  pintar();
  plan.addEventListener("change", function (e) {
    estado[e.target.id] = e.target.checked;
    try { localStorage.setItem(clave, JSON.stringify(estado)); } catch (err) { /* sin almacenamiento: no se guarda */ }
    pintar();
  });
})();
</script>
</body>
</html>
```
