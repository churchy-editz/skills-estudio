# creador-tests

Genera tests para aprender a partir de material de estudio o de los apuntes de creador-apuntes. Mezcla opción múltiple (con una o varias correctas), verdadero/falso, huecos (sueltos o en un texto, con banco de palabras opcional), casos prácticos y respuesta corta. Las opciones falsas son errores reales de alumno, y cada explicación dice por qué la correcta lo es y por qué falla el distractor más tentador. Un validador comprueba que el test no tenga forma de molde antes de entregarlo.

![Pregunta del test con la explicación visible](../../docs/img/test-pregunta.png)

## Ejemplo de uso

> «Hazme un test de este tema, 20 preguntas, dificultad progresiva.»

El agente planifica el reparto de preguntas por secciones y niveles, escribe el JSON, lo valida con `scripts/validar.py` hasta llegar a 10/10 y entrega el test en dos formatos. El primero es un HTML interactivo: una pregunta cada vez, nota final con desglose por secciones y revisión pregunta a pregunta, repetir solo los fallos y versión imprimible con las soluciones aparte. El segundo, un Word imprimible con las preguntas y, en otra página, las soluciones explicadas; el HTML también lo descarga con su botón "Descargar test en Word". Los resultados de cada intento se descargan en Word o se copian en Markdown para repasar los fallos con un chat de IA. A petición, lo exporta a Moodle (GIFT), Kahoot (CSV), Anki o Quizlet.

![Pantalla final del test con nota y aciertos por sección](../../docs/img/test-resultado.png)

| Varias correctas | Texto con huecos | Respuesta corta |
|---|---|---|
| ![Pregunta de varias correctas con la correcta marcada, la olvidada y la incorrecta](../../docs/img/test-varias.png) | ![Texto con tres huecos, banco de palabras y un fallo por una letra](../../docs/img/test-huecos.png) | ![Respuesta escrita, respuesta modelo y autoevaluación con los puntos clave](../../docs/img/test-corta.png) |

Con varias correctas, `validar.py` da error si el reparto se aprueba sin leer (por ejemplo, si marcar siempre "A, B" saca más de un 5). En los huecos, una letra de diferencia cuenta como fallo con un "¿quisiste decir…?". La respuesta corta se autoevalúa con sus puntos clave, y lo que escribiste sale tal cual en los resultados para que un tutor lo corrija.

## Archivos

| Archivo | Para qué |
|---|---|
| `SKILL.md` | Instrucciones de la skill |
| `assets/plantilla-test.html` | Plantilla del test interactivo |
| `references/esquema.md` | Formato del JSON del test |
| `references/variedad.md` | Límites antimolde, formas de enunciado y técnicas de distractor |
| `references/reglas-preguntas.md` | Reglas de calidad de cada pregunta, con ejemplos |
| `references/tono.md` | Tono de enunciados y explicaciones |
| `scripts/validar.py` | Valida el JSON: errores de esquema y avisos de patrón, con nota de variedad |
| `scripts/generar_html.py` | Genera el HTML interactivo con la paleta de la asignatura |
| `scripts/exportar.py` | Exporta a GIFT, CSV de Kahoot, Anki, Quizlet o DOCX |
| `prompt-portable.md` | Todo lo anterior en un solo texto, para subir como archivo de conocimiento en chats sin skills |
| `prompt-portable-lite.md` | Lo esencial en menos de 7.500 caracteres, para el campo de instrucciones de un GPT o un Gem |
| `examples/` | Tests de ejemplo sobre hemostasia (JSON y HTML): mezcla, varias correctas, solo huecos y respuesta corta; y los resultados exportados de un intento con fallos (DOCX y Markdown) |
| `tests/` | Tests de los scripts |

Instalación y requisitos: [README del repositorio](../../README.md#instalación).
