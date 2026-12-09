# tutor-explicativo

Un profesor particular en la conversación. En lugar de resumir el tema, lo divide en conceptos ordenados y explica cada uno en bloques cortos con un ejemplo. Antes de seguir, comprueba con una pregunta que obliga a razonar si se ha entendido. Cuando una respuesta falla, busca qué idea concreta está mal y la explica desde otro ángulo: con números, con una analogía de tu carrera, con un diagrama o ejecutando código. Al terminar sabes qué dominas y qué no.

Sirve para cualquier asignatura y nivel, de bachillerato a máster, en castellano, euskera o inglés. A diferencia de creador-apuntes, no produce un documento: es una conversación.

![Resumen de una sesión sobre cinética enzimática: cuatro conceptos comprobados, uno pendiente y un malentendido resuelto](../../docs/img/tutor-resumen.png)

## Ejemplo de uso

> «Tengo examen de Bioquímica el jueves y no me entero de Michaelis-Menten.»

El agente pregunta una sola vez qué sabes ya y para qué lo necesitas, y con eso elige el modo:
- **Explicación guiada:** bloques cortos, cada uno con su pregunta de comprobación.
- **Socrático:** te pregunta y te guía hacia la respuesta sin dártela.
- **Repaso exprés:** para la víspera del examen; solo explica lo que falla.
- **Desatascar ejercicio:** pistas cada vez más concretas.

Lleva el progreso en un JSON. Con «seguimos con lo de ayer» retoma por lo que falló, y al cerrar genera un resumen HTML.

## Archivos

| Archivo | Para qué |
|---|---|
| `SKILL.md` | Instrucciones de la skill |
| `references/metodo.md` | El ciclo de cada concepto, los tipos de pregunta de comprobación y cómo explicar desde otro ángulo |
| `references/modos.md` | Los cuatro modos, cada uno con un diálogo corto de ejemplo |
| `references/errores-conceptuales.md` | Errores típicos de bioquímica, informática, matemáticas y estadística, y física y química de bachillerato, con la pregunta que destapa cada uno |
| `references/tono.md` | Cómo reconocer aciertos y corregir errores, prohibiciones y variedad |
| `scripts/progreso.py` | Mapa del tema, estado de cada concepto, malentendidos, retomar otro día y resumen HTML |
| `prompt-portable.md` | Todo lo anterior en un solo texto, para subir como archivo de conocimiento en chats sin skills |
| `prompt-portable-lite.md` | Lo esencial en menos de 7.500 caracteres, para el campo de instrucciones de un GPT o un Gem |
| `examples/` | Tres sesiones escritas para la skill, más el progreso y el resumen de la primera |
| `tests/` | Tests del script, del formato de los errores conceptuales y del tono de los ejemplos |

## Ejemplos

- `sesion-1-cinetica-guiada.md`: Michaelis-Menten en modo guiado con unos apuntes sintéticos (`material-tema4.md`). El usuario cree que al duplicar la enzima se duplica Km. El asistente lo detecta y se lo explica otra vez con una tabla de velocidades en lugar de la ecuación. Incluye las órdenes de `progreso.py`, el JSON resultante y el resumen HTML.
- `sesion-2-recursion-socratico.md`: recursión en modo socrático. El usuario predice mal el orden de salida de una función recursiva y lo corrige al ver la salida real del programa, ejecutado de verdad.
- `sesion-3-complejidad-pistas.md`: un ejercicio de complejidad de un boletín para entregar. No se le resuelve: llega a O(n) con tres pistas y lo comprueba contando operaciones.

## Límites

- No resuelve prácticas, exámenes ni deberes que se entregan para nota: ofrece pistas.
- Con material del usuario, explica desde él y marca lo que añade de conocimiento general.
- No inventa la salida de un programa: la ejecuta o dice que es la esperada.

Instalación y requisitos: [README del repositorio](../../README.md#instalación).
