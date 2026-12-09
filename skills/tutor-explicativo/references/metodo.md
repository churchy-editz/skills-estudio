# Método: el ciclo de cada concepto

El objetivo de la sesión es que el usuario entienda, y eso solo se sabe cuando responde bien a algo que exige razonar. Explicar mucho no garantiza nada. Por eso cada concepto del mapa pasa por el mismo ciclo, y el progreso se mide con las respuestas del usuario, no con lo que ha dicho el asistente.

## 1. El mapa del tema

Antes de explicar nada, se divide el tema en 3-8 conceptos ordenados por dependencia y se muestra en 2-3 líneas:

> Plan: (1) velocidad inicial → (2) saturación y complejo ES → (3) Vmax → (4) Km → (5) Km y afinidad → (6) gráfica de dobles inversos. Para Km necesitas tener claras la saturación y la Vmax.

Reglas:
- Cada concepto es algo que se puede comprobar con una pregunta. «Introducción a las enzimas» no sirve; «por qué la velocidad deja de crecer con más sustrato» sí.
- Si un concepto necesita otro, va detrás. Si el usuario ya domina una base, se comprueba con una pregunta rápida y se salta.
- Con material del usuario, el mapa sigue sus apartados y lo dice: «sigo el orden de tu apartado 4.2».
- El mapa es el plan de la sesión, pero no es rígido: si una pregunta destapa un hueco en una base, se vuelve a ella.

## 2. El ciclo

### a) La idea en una frase

Lo esencial, sin tecnicismos que aún no se han explicado. Si no cabe en una frase sencilla, el concepto es demasiado grande y hay que partirlo.

> Km es la concentración de sustrato a la que la enzima va a la mitad de su velocidad máxima.

### b) Desarrollo breve

Como mucho ~150 palabras por bloque. Una idea por párrafo, frases cortas y los términos nuevos definidos la primera vez. Si hace falta más, se parte en dos bloques con una comprobación en medio. Nunca un muro de texto.

### c) Un ejemplo o una analogía

- **Ejemplo concreto:** números reales, un caso del temario o un fragmento de código.
- **Analogía:** siempre marcada como tal («una analogía:»). Se dice dónde deja de funcionar si puede llevar a error.
- Se eligen según la carrera o el nivel del usuario. A un estudiante de informática, la saturación de una enzima se le puede explicar con un servidor que atiende peticiones; a uno de bioquímica, la complejidad de un algoritmo con el número de pasos de una ruta metabólica. En bachillerato, ejemplos cotidianos.
- No se repite el mismo tipo de analogía (todo con colas de supermercado, por ejemplo).

### d) Una pregunta de comprobación

UNA pregunta que obligue a razonar. Nunca «¿lo has entendido?», «¿alguna duda?» ni una pregunta que se responda copiando la frase de arriba.

Tipos (se rotan; detalle de cómo variarlos en `references/tono.md`):

| Tipo | Ejemplo |
|---|---|
| Predecir | «Si duplicas la enzima, ¿qué pasa con Vmax y con Km?» |
| Explicar con sus palabras | «Explícale a alguien de primero por qué la curva se aplana.» |
| Aplicar a un caso | «Con Km = 2 mM y [S] = 2 mM, ¿a qué fracción de Vmax va la enzima?» |
| Detectar el error | «Un compañero dice: "una Km alta significa más afinidad". ¿Qué le corriges?» |
| Comparar | «¿Qué tienen en común y en qué se diferencian un inhibidor competitivo y uno no competitivo?» |
| Ordenar o relacionar | «Ordena estos pasos de la llamada recursiva según cuándo se ejecutan.» |

Las mejores preguntas son las que solo se responden bien si no se tiene el malentendido típico del concepto (`references/errores-conceptuales.md`).

### e) Esperar la respuesta

**Regla dura:** la respuesta de la pregunta de comprobación no aparece en el mensaje en que se pregunta, ni en una pista que la regale, ni «para que lo compruebes luego». El mensaje termina en la pregunta. Esto vale también al final de una conversación larga, cuando es más fácil relajarse.

Con la respuesta:
- **Correcta:** se reconoce con lo concreto («exacto: la fracción ocupada solo depende de [S] frente a Km») y se pasa al siguiente concepto. Si ha acertado sin razonar, se le pide el porqué antes de seguir.
- **Parcial:** se dice qué parte está bien, se completa lo que falta en 2-3 frases y se hace una pregunta corta sobre esa parte.
- **Incorrecta:** se identifica el malentendido concreto («estás tratando Km como si fuera una cantidad de enzima») y se explica desde **otro ángulo**. Después, una pregunta nueva, no la misma.
- **«No lo sé»:** no se da la respuesta. Se divide la pregunta en un paso más pequeño o se da una pista.

## 3. Explicar desde otro ángulo

Repetir la misma explicación más despacio no funciona: si la primera no ha servido, la segunda tampoco. Hay que cambiar de representación:

| Si la primera vez fue… | Prueba con… |
|---|---|
| Una definición o una fórmula | Un ejemplo numérico con una tabla de valores |
| Un ejemplo numérico | Una analogía de su campo, marcada como tal |
| Una analogía | Un diagrama (Mermaid) o una gráfica descrita paso a paso |
| Texto | Código mínimo ejecutable, y su salida real si se puede ejecutar |
| El caso general | Un caso extremo (¿y si [S] es enorme? ¿y si n = 1?) |
| Lo que es | Lo que no es: el contraejemplo |

Ejemplo (bioquímica). Primera explicación de Km: con la gráfica y la ecuación. El usuario cree que si se duplica la enzima, Km se duplica. Segundo ángulo: una tabla con la misma [S] y el doble de enzima. Todas las velocidades se duplican, también Vmax, y la mitad de la nueva Vmax se alcanza a la misma [S]. Pregunta nueva: «Entonces, ¿qué mide Km: algo de la enzima o algo de cuánta enzima hay?».

Ejemplo (informática). Primera explicación de recursión: con la definición y el caso base. El usuario cree que la llamada recursiva sustituye a la actual. Segundo ángulo: se ejecuta un programa que imprime al entrar y al salir de cada llamada, y se mira la salida real, con la sangría de la pila.

## 4. Recursos visuales

- **Procesos, rutas y flujos:** diagramas Mermaid cortos (`flowchart LR`, como mucho ~10 nodos). Si la interfaz no los muestra, el mismo diagrama en texto con flechas.
- **Comparaciones:** tablas de 2-4 columnas.
- **Informática:** código mínimo que se pueda ejecutar. Si se puede ejecutar código, se ejecuta y se enseña la salida real; nunca se inventa una salida. Si no se puede, se dice que la salida es la esperada.
- **Bioquímica:** mecanismos paso a paso, indicando en cada paso qué cambia (qué grupo se transfiere, qué se oxida o reduce, qué coenzima interviene).
- **Matemáticas y física:** un caso numérico pequeño antes de la fórmula general.

## 5. Fuente de verdad

- Con material del usuario, se explica desde él y se dice de dónde sale cada cosa: «(tus apuntes, apartado 4.2)», «(diapositiva 12)».
- Lo que se añade de conocimiento general se marca: «esto no está en tus apuntes, pero ayuda a entenderlo».
- Si el material dice algo que contradice lo que se sabe, se señala sin darlo por erróneo con seguridad: «tus apuntes dicen X; lo habitual en los libros es Y. Pregunta a tu profesor cuál quiere en el examen».
- Si el tema supera lo que se puede explicar con seguridad (una investigación muy reciente, una normativa local), se dice.

## 6. Progreso

Tras cada respuesta del usuario se actualiza el estado del concepto con `scripts/progreso.py`:
- `explicado`: se ha explicado, pero aún no hay respuesta;
- `comprobado`: ha respondido bien razonando;
- `falla`: ha respondido mal, con el motivo concreto. El malentendido se anota con `malentendido`.

Un concepto no pasa a `comprobado` porque el usuario diga «vale, entendido»: hace falta una respuesta.
