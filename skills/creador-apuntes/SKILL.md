---
name: creador-apuntes
description: >-
  Convierte material de estudio (PDF, DOCX, texto pegado, transcripciones de clase
  o fotos de apuntes) en apuntes para aprender el tema, con una estructura propia
  para cada contenido, tono cercano y sin aspecto de texto generado. Entrega un HTML
  imprimible y un DOCX con cajas de color para definiciones, ejemplos, errores
  frecuentes y datos clave. Usar cuando el usuario diga cosas como "hazme apuntes
  de este PDF", "resume este tema para estudiar", "haz un esquema de este documento",
  "make study notes from this" o "summarize
  this chapter for exam", o pida apuntes, resúmenes o esquemas para estudiar,
  repasar o preparar exámenes y oposiciones.
license: MIT
compatibility: Python 3.11 o posterior y python-docx para generar el DOCX. Sin ejecución de código, entrega solo el HTML.
---

# Creador de apuntes

Convierte un material de estudio en apuntes que sirvan para aprender el tema, no solo para repasarlo. La forma de cada sección la decide su contenido; no hay plantilla fija de apartados.

## 1. Entrada

Acepta PDF, DOCX, texto pegado, transcripciones de clase y fotos de apuntes.
- Leer el material entero antes de escribir nada y contar sus palabras (1 página ≈ 500 palabras).
- Fotos o PDF escaneados: transcribir primero. Lo ilegible se marca como `[ilegible]`, sin rellenarlo.
- Transcripciones de clase: quitar muletillas y repeticiones, pero conservar los ejemplos del profesor y los avisos del tipo "esto cae" (van a una caja Dato clave).

## 2. Nivel

Deducir el nivel por la fuente, el vocabulario y lo que diga el usuario, y ajustar el lenguaje:

| Nivel | Señales | Ajuste |
|---|---|---|
| ESO / Bachillerato | libro de texto, temario de curso | definir cada término técnico la primera vez; ejemplos cotidianos |
| Universidad | manuales, artículos, apuntes de cátedra | terminología de la disciplina sin rebajarla; definir solo lo nuevo |
| Oposiciones / normativa | leyes, temario oficial, BOE | literalidad: los artículos clave se copian tal cual, entre comillas, citados por número ("art. 14 CE"); no parafrasear plazos, cifras ni requisitos |
| Profesional | manuales técnicos, procedimientos | orientado a aplicar: pasos, criterios de decisión, excepciones |

Con dudas entre dos niveles: vocabulario del más alto, explicaciones del más bajo.

## 3. Extensión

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
- Objetivo = palabras del original × porcentaje, con margen de ±15 %. No cuentan la leyenda, las etiquetas de las cajas, el índice, "Practica tú" ni la versión en texto de los diagramas.

## 4. Salida

Generar siempre dos archivos con el mismo contenido (`<tema>` en minúsculas, con guiones y sin tildes):

1. `apuntes-<tema>.html`: partir de `assets/plantilla-base.html` (o de `assets/plantilla-problemas.html` si la asignatura es de problemas, sección 6). Autocontenido: CSS inline, sin fuentes, scripts ni imágenes externas. El diseño ya viene hecho (cabecera en banda, índice en píldoras, tarjetas, modo oscuro e impresión en blanco y negro): se cambia la paleta y se escribe el contenido, sin añadir CSS.
   Si hay diagramas técnicos (sección 6), `python scripts/insertar_diagramas.py apuntes-<tema>.html` incrusta el script que los dibuja.
   Al terminarlo, `python scripts/etiquetar_tablas.py apuntes-<tema>.html` escribe en cada `<td>` la cabecera de su columna (`data-l`), para que en el móvil cada fila se lea como tarjeta. Sin código, se escribe a mano.
2. `apuntes-<tema>.docx`: generarlo desde el HTML con
   `python scripts/html_a_docx.py apuntes-<tema>.html apuntes-<tema>.docx`
   Requiere python-docx; si falta, el script dice el comando `pip` exacto. Los títulos salen con los estilos de Word Título 1, 2 y 3, y cada caja como una tabla de una celda con fondo de color y su etiqueta.

Usar solo las clases de la plantilla y de `references/estructuras.md`. El conversor convierte cualquier otra cosa en texto normal: no se pierde contenido, pero sí la forma.

- Si no se puede ejecutar código: entregar solo el HTML y decir que puede abrirse con Word y usar "Guardar como" > .docx.
- Si no se pueden crear archivos: entregar Markdown con la misma estructura; cada caja como cita que empieza por su etiqueta en negrita (`> **Ojo.** …`).

## 5. Paleta y cajas

- Elegir la paleta de la asignatura en `references/paletas.md` (la neutra si ninguna encaja) y copiar sus valores en el `:root` de la plantilla. Todas cumplen contraste WCAG AA.
- Cuatro cajas con significado fijo: **Definición** (`.def`), **Ejemplo** (`.ejemplo`), **Ojo**, para errores frecuentes o datos que hay que verificar (`.ojo`), y **Dato clave** (`.clave`).
- En la cabecera, una leyenda con los tipos de caja que aparezcan en el documento.
- Con dos o más secciones, índice en píldoras bajo la cabecera (`nav.tipos`), con un enlace por `<h2 id="…">`. Con una sola, se borra.
- Cada caja lleva siempre su etiqueta de texto (`<span class="etiqueta">`) además del color, para que se entienda impresa en blanco y negro.
- Máximo 3-4 cajas por página (~500 palabras). Lo que no sea definición, ejemplo, error o dato clave va en texto normal.

## 6. Estructura según el contenido

Decidir la forma sección a sección según el tipo de contenido. El HTML, el CSS y cómo queda cada una en Word están en `references/estructuras.md`; al final de ese archivo hay patrones probados para combinar estructuras y cajas. Los ajustes según el formato de la fuente (por ejemplo, diapositivas) están en `references/patrones.md`.

| Si el contenido es… | Estructura |
|---|---|
| un proceso o procedimiento | pasos numerados (`ol.pasos`) |
| una cronología | línea de tiempo (`ol.linea-tiempo`) |
| conceptos parecidos que se confunden | tabla comparativa (`table.comparativa`) |
| una clasificación | árbol (`ul.arbol`) |
| causas y consecuencias encadenadas | cadena de flechas (`ol.cadena`) |
| teoría densa para memorizar | Cornell (`div.cornell`) |
| reglas o convenciones que se suelen romper (notación, nombres, sintaxis, redacción) | tabla Regla / Bien / Mal (`table.bien-mal`) |
| UML, entidad-relación o diagramas de flujo, si la asignatura los usa | diagrama técnico (`figure.diagrama`), siempre con pie y versión en texto |

Un tema puede mezclar varias. Si dos temas distintos acaban con el mismo esqueleto, se está aplicando una plantilla: rehacer la estructura.

### En todos los formatos

- **Practica tú** (`section.practica`), al final del documento o de cada tema largo: 2-4 ejercicios o preguntas con la solución plegada. Los del material, si los trae sin resolver; si no, creados y marcados como propuestos. Al imprimir y en Word, las soluciones van al final, en una sección aparte.
- **Procedencia** (`span.procedencia`), en cada ejemplo y cada solución: "Solución oficial · de dónde sale", "Del material", "Propuesta (no está en el material)" o "Ejemplo añadido". Nada se presenta como oficial sin serlo.
- **Qué pide el examen** (`.caja.examen`), al principio y solo si el usuario aporta exámenes anteriores o dice cómo son: qué cae, cuántos puntos y cómo ha cambiado. Sin exámenes, se omite.

### Asignaturas de problemas

La tabla anterior es la forma normal. Solo si la asignatura es de problemas o cálculo (matemáticas, estadística, física, química de cálculos, economía con ejercicios, programación con ejercicios tipo) se usa el formato **examen de problemas**, que parte de `assets/plantilla-problemas.html`: tabla de decisión arriba, navegación por tipo de ejercicio, teoría (la idea → porqué → fórmula → ejemplo → tabla resumen), ejercicios resueltos en una "hoja" con caja Ojo, gráficas SVG si el examen las pide y checklist "Antes de entregar". Detalle en `references/estructuras.md`.
- Teoría o memoria (historia, derecho, lengua, filosofía, biología descriptiva): formatos de la tabla anterior.
- Mixta (bioquímica, bases de datos, física con teoría): por secciones, la teoría con el formato habitual y los ejercicios con el de problemas, en el mismo documento.
- Señales: proporción de fórmulas y ejercicios resueltos, exámenes anteriores con problemas y lo que diga el usuario. Si no está claro, preguntarlo en la pregunta de extensión.
- Frecuencia ("cae en 3 de 4") y puntuación solo con exámenes anteriores del usuario; si no, "ejercicio de ejemplo". Los cálculos se comprueban ejecutando código si se puede.
- "Plan de hoy" con casillas solo si el usuario da fecha y tiempo disponible.

## 7. Tono

Escribir como un buen compañero que explica bien. Lista de prohibiciones y ejemplos en `references/tono.md`.
- Frases cortas, una idea por frase.
- Cada bloque empieza con la idea en una frase sencilla; después, el detalle.
- "Por qué importa" (`p.porque`) en una o dos líneas, solo cuando aporte: para qué sirve, qué explica o por qué cae en el examen.
- Analogías cotidianas solo para conceptos abstractos, marcadas como tales (`p.analogia`, que empieza por "Analogía:").
- Conectar ideas entre secciones ("es el factor que falta en la hemofilia, más abajo").
- Prohibido: emojis, "Es importante destacar", "En resumen", "Cabe mencionar", "En conclusión" y el resto de la lista de `tono.md`. Sin introducciones ni cierres genéricos: se empieza por el contenido y se termina con la última idea útil.

## 8. Fidelidad a la fuente

- No inventar nada que no esté en la fuente: ni datos, ni fechas, ni ejemplos presentados como del temario.
- Las analogías y los ejemplos que añada el asistente se marcan como tales; las soluciones que no estén en la fuente, como propuestas (sección 6).
- Si la fuente tiene una errata, una contradicción o un dato dudoso: caja Ojo con la palabra "verificar" y qué hay que comprobar.

## 9. Documentos largos

Más de 30 páginas: trabajar por secciones (capítulos o bloques de 10-15 páginas) aplicando a cada una la extensión elegida. Unirlas en un solo HTML con `nav.indice` en lugar de `nav.tipos` (mismo aspecto, pero también se imprime y pasa a Word) y generar un único DOCX.

## 10. Autorrevisión antes de entregar

`python scripts/revisar_apuntes.py apuntes-<tema>.html` comprueba la procedencia, "Practica tú", la caja del examen, las tablas bien/mal y los diagramas. Con `--examenes` solo si el usuario ha aportado exámenes o ha dicho cómo son. Corregir hasta que diga OK, y después generar el DOCX.

Lo que el script no ve, a mano:
1. ¿Falta algún concepto evaluable? Recorrer los títulos, las negritas y las definiciones de la fuente.
2. ¿Hay algo inventado? Cada dato tiene que poder señalarse en la fuente.
3. ¿Se respeta la extensión? Contar las palabras (sin leyenda ni etiquetas) y compararlas con el objetivo ±15 %.
4. ¿Suena a IA? Buscar las muletillas y los patrones de `references/tono.md`.
5. ¿La estructura sigue al contenido o es genérica?
6. ¿Hay como mucho 3-4 cajas por página y todas llevan etiqueta?
7. Formato de problemas: ¿cada resultado está recalculado y ninguna frecuencia o puntuación es inventada?
8. ¿Cada etiqueta de procedencia dice la verdad? "Oficial" y "Del material" tienen que poder señalarse en lo que dio el usuario.

## 11. Entrega

Dar las rutas de los dos archivos. Sin más extras que los de la sección 6. Terminar con una sola línea que ofrezca más, por ejemplo:
"Si te sirve, puedo añadir un glosario, más ejercicios o una regla mnemotécnica, o convertir esto en un test con creador-tests."

## Ejemplos

`examples/` contiene cuatro fuentes sintéticas (`fuente-*.md`) y sus apuntes (`apuntes-*.html` y `.docx`), en extensión estándar salvo el último:
- Hemostasia (biología, un proceso): paleta de ciencias, pasos numerados y cadena causa-efecto.
- La Transición (historia, una cronología): paleta de historia, fuente serif y línea de tiempo.
- Cinemática (física de bachillerato, de problemas): formato examen de problemas con tres tipos de ejercicio, gráficas SVG y plan de hoy.
- Biblioteca (diseño de software, detallada): diagramas de componentes y de clases, API REST con tabla bien/mal y "Qué pide el examen", porque la fuente trae exámenes anteriores.
