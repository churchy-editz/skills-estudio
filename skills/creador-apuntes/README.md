# creador-apuntes

Convierte material de estudio (PDF, DOCX, texto pegado, transcripciones de clase o fotos de apuntes) en apuntes para aprender el tema. La estructura sale del contenido: pasos numerados para un proceso, línea de tiempo para una cronología, tabla comparativa para conceptos que se confunden, árbol para una clasificación. Antes de escribir pregunta una sola cosa, la extensión, y entrega un HTML imprimible y un DOCX con cajas de color (definición, ejemplo, ojo, dato clave) que también se entienden impresas en blanco y negro. Al final siempre hay un «Practica tú» con las soluciones plegadas, y cada ejemplo y cada solución dice si es oficial, del material o una propuesta.

![Apuntes de hemostasia generados por la skill](../../docs/img/apuntes-hemostasia.png)

## Ejemplo de uso

> «Hazme apuntes de este PDF, versión estándar.»

El agente calcula la extensión sobre el original, elige la paleta de la asignatura y la estructura de cada sección, y entrega `apuntes-<tema>.html` y `apuntes-<tema>.docx`.

## Archivos

| Archivo | Para qué |
|---|---|
| `SKILL.md` | Instrucciones de la skill |
| `assets/plantilla-base.html` | Plantilla del HTML: cabecera, índice en píldoras, tarjetas, «Practica tú», modo oscuro e impresión |
| `assets/plantilla-problemas.html` | Plantilla del formato examen de problemas (asignaturas de cálculo): tabla de decisión, ejercicios en hoja, gráficas SVG |
| `assets/diagramas.js` | Motor de los diagramas técnicos en SVG (componentes, despliegue, clases, entidad-relación y flujo) |
| `references/estructuras.md` | HTML de cada estructura (pasos, línea de tiempo, tabla, árbol, cadena, Cornell, bien/mal, diagramas, «Practica tú»…) y patrones de uso |
| `references/paletas.md` | Paletas por asignatura, con contraste WCAG AA verificado |
| `references/patrones.md` | Ajustes según el tipo de fuente, por ejemplo diapositivas |
| `references/tono.md` | Prohibiciones de tono y ejemplos |
| `scripts/html_a_docx.py` | Convierte el HTML en DOCX (necesita python-docx) |
| `scripts/etiquetar_tablas.py` | Escribe en cada celda la cabecera de su columna, para que las tablas se lean como tarjetas en el móvil |
| `scripts/insertar_diagramas.py` | Incrusta el motor de diagramas en el HTML, solo si tiene diagramas |
| `scripts/revisar_apuntes.py` | Revisa los apuntes antes de entregar: procedencia de ejemplos y soluciones, «Practica tú», caja del examen, tablas bien/mal y diagramas |
| `prompt-portable.md` | Todo lo anterior en un solo texto, para subir como archivo de conocimiento en chats sin skills |
| `prompt-portable-lite.md` | Lo esencial en menos de 7.500 caracteres, para el campo de instrucciones de un GPT o un Gem |
| `examples/` | Cuatro fuentes inventadas y sus apuntes: hemostasia (biología), la Transición (historia), cinemática (física, formato examen de problemas) y una biblioteca (diseño de software, con diagramas UML y API REST) |
| `tests/` | Tests del conversor y del diseño (contraste, CSS sin duplicar), de los elementos de contenido y de que las etiquetas de gráficas y diagramas no pisan líneas |

Instalación y requisitos: [README del repositorio](../../README.md#instalación).
