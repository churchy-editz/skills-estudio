---
name: creador-tests
description: >-
  Crea tests para aprender a partir de material de estudio (PDF, DOCX, texto, fotos
  o los apuntes de creador-apuntes en HTML, DOCX o Markdown). Cada pregunta explica
  por qué la correcta lo es y por qué falla el distractor más tentador, y las opciones
  falsas son errores reales de alumno. Mezcla opción múltiple (una o varias correctas),
  verdadero/falso, huecos, casos prácticos y respuesta corta, y valida la variedad para
  que el test no tenga forma de molde.
  Entrega un HTML interactivo (nota, repaso por secciones, repetir fallos, versión
  imprimible), un Word con las soluciones aparte y el JSON, exportable a Moodle,
  Kahoot, Anki o Quizlet. Usar
  cuando el usuario diga "hazme un test de este tema", "genera preguntas tipo test",
  "examen de prueba de estos apuntes", "quiero practicar con preguntas", "make a quiz
  from this" o "practice exam questions", o pida un test, un simulacro o preguntas
  de repaso para estudiar u opositar.
license: MIT
compatibility: Python 3.11 o posterior para validar, generar el HTML y exportar; python-docx solo para exportar a Word.
---

# Creador de tests

Convierte un material de estudio en un test que sirva para aprender: cada fallo explica por qué, y las opciones incorrectas son errores que un alumno cometería de verdad. El riesgo principal es el test en molde, con todas las preguntas iguales o una correcta que se adivina por su aspecto. La variedad se planifica antes de redactar y se mide con `scripts/validar.py`.

## 1. Entrada

Acepta PDF, DOCX, texto pegado, fotos de apuntes y los apuntes de creador-apuntes (HTML, DOCX o Markdown).
- Leer el material entero y contar sus palabras antes de preguntar nada.
- Fotos o PDF escaneados: transcribir primero. Lo ilegible no se pregunta.
- Apuntes de creador-apuntes: sus títulos son las secciones del test. Las cajas Dato clave y Ojo señalan lo que más conviene preguntar.
- Diapositivas: el número de preguntas se calcula con las palabras, no con las diapositivas, que traen poco texto. Las etiquetas de los diagramas salen desordenadas al extraer el texto. Si no se puede reconstruir con seguridad qué relaciona un diagrama, no se pregunta por él. Si la presentación termina con preguntas de repaso, cada una tiene que quedar cubierta por alguna pregunta del test.

## 2. Una sola pregunta inicial

Hacer UNA pregunta con los valores por defecto y omitir lo que el usuario ya haya dicho:

> ¿Cómo quieres el test? (si te vale el defecto, responde "ok")
> - Tipos: opción múltiple (1 correcta) / varias correctas (1-2 o 1-3) / verdadero-falso / huecos / casos prácticos / respuesta corta / solo huecos / mezcla [defecto: opción múltiple]
> - Nº de preguntas [defecto: ~N] (1 por cada 150 palabras del material, entre 10 y 40)
> - Dificultad: fácil / media / difícil / progresiva [defecto: progresiva]
> - Penalización por fallo: ninguna / -1/3 / -1/4 [defecto: ninguna]

- N se calcula antes de preguntar y se da como número.
- Solo si elige solo huecos, añadir a la misma pregunta: "Huecos: sueltos (una frase, un hueco) / texto con varios huecos (un párrafo de 3-6, cada hueco puntúa) / los dos [defecto: los dos]; banco de palabras: sí / no [defecto: sí en ESO y Bachillerato, no en universidad]".
- Solo si elige varias correctas, añadir a la misma pregunta: "Puntuación: todo o nada (punto solo si marcas exactamente las correctas) / parcial (+1/k por correcta marcada, −1/k por incorrecta, mínimo 0) [defecto: todo o nada]".
- Si se detecta una oposición, sugerir -1/3 en esa línea.
- Si no responde o dice "ok", se usan los valores por defecto.

## 3. Nivel

Deducirlo por la fuente, el vocabulario y lo que diga el usuario: ESO/Bachillerato, universidad, oposiciones o profesional. Con dudas entre dos niveles: vocabulario del más alto, explicaciones del más bajo.
- ESO/Bachillerato: casos cotidianos y vocabulario del libro.
- Universidad: terminología de la disciplina, más preguntas de distinguir y aplicar.
- Oposiciones/normativa: preguntas sobre la literalidad (plazos, cifras, órganos, número de artículo). Cada distractor cambia una sola pieza de la norma.
- Profesional: casos de decisión y detección de errores de procedimiento.

## 4. Planificar antes de redactar

1. Listar los conceptos evaluables del material, sección por sección.
2. Repartir las preguntas en proporción al peso de cada sección. Ninguna sección se queda sin pregunta.
3. Asignar a cada pregunta un nivel cognitivo en rotación: recordar, comprender, distinguir, aplicar, detectar un error, ordenar o relacionar. Ningún nivel pasa del 40 % del test.
4. Asignar a cada pregunta una forma de enunciado y, a cada distractor, una técnica (catálogos en `references/variedad.md`).
5. Con dificultad progresiva: recordar y comprender al principio, aplicar y detectar errores al final.
6. **Claves, OBLIGATORIO y antes de redactar, con o sin ejecución de código.** Las letras correctas no las decide quien redacta: sin un reparto fijado de antemano, las correctas acaban por inercia en A, B, C y la D queda de distractor absurdo. Elegir en `references/claves.md` una tabla del rango pedido ("1" para una correcta; "1-2" o "1-3") y del número de preguntas. Si no está ese número, la siguiente más larga, recortada desde el final. Cada pregunta se redacta para encajar con su clave: las opciones correctas van exactamente en esas letras. Prohibido cambiar una clave "para que quede mejor": si no encaja, se cambia la pregunta.

El plan no se entrega. Sirve para que la variedad salga del diseño y no de retocar el test al final.

## 5. Generar el JSON

Escribir `test-<tema>.json` según `references/esquema.md` (`<tema>` en minúsculas, con guiones y sin tildes). Con dificultad progresiva, poner `"dificultad": "progresiva"` en `meta`. Incluir siempre `meta.secciones`. Con varias correctas, el tipo es `multirrespuesta` y `meta` lleva `correctas_por_pregunta` (lo pedido, p. ej. `"1-2"`) y `puntuacion_multirrespuesta`. Un texto con varios huecos es `huecos_texto`; con banco de palabras, `meta.banco_palabras: true` y cada pregunta de huecos lleva 1-2 `distractores_banco`. La respuesta corta es `respuesta_corta`, con `respuesta_modelo` y 2-4 `puntos_clave`.

## 6. Validar

```
python scripts/validar.py test-<tema>.json
```

El objetivo es "ERRORES: ninguno", "AVISOS DE PATRÓN: ninguno" y "Variedad: 10/10". Los avisos de repetición NO se ignoran: indican que el test tiene forma de molde. El informe dice la categoría y los ids afectados.

Tope de correcciones:
1. **Hasta 3 rondas** de corregir y volver a validar. Los errores se corrigen siempre, sin tope.
2. Si tras la tercera ronda siguen los avisos, retocar no basta. Se **replanifican desde la sección 4 solo las preguntas afectadas**: nuevo concepto, nivel cognitivo, forma de enunciado y técnicas de distractor. Después se redactan de cero y se valida una vez más. El resto del test no se toca.
3. Si aun así queda algún aviso, se entrega el test diciendo qué aviso queda, en qué preguntas y por qué no se ha podido resolver. Por ejemplo: "el material solo tiene dos secciones con datos ordenables y la pregunta de orden necesita tres distractores `orden_alterado`".

## 7. Generar el HTML y el Word

Por defecto el test se entrega en dos formatos: el HTML interactivo y un Word imprimible (las preguntas y, tras un salto de página, las soluciones con su explicación). Los dos se generan siempre, sin que el usuario lo pida:

```
python scripts/generar_html.py test-<tema>.json test-<tema>.html --paleta <asignatura>
python scripts/exportar.py test-<tema>.json --formato docx -o test-<tema>.docx
```

Si falta python-docx, el segundo comando da el `pip` exacto; si no se puede instalar, decir en una línea que el Word se descarga desde el botón del propio HTML.

Las paletas van dentro de `generar_html.py` y cumplen contraste WCAG AA: `neutra`, `ciencias`, `matematicas`, `historia`, `lengua`, `idiomas`, `derecho`, `economia` y `arte`. Son los mismos colores que usa creador-apuntes, para que apuntes y test combinen. También acepta el nombre de la asignatura (`biologia`, `filosofia`…). El HTML es autocontenido y funciona así:
- Botón "Descargar test en Word" en la cabecera, desde el principio: genera en el navegador el mismo Word que `exportar.py --formato docx`, para todos los tipos de pregunta.
- Una pregunta cada vez, con barra de progreso. Se maneja con teclado (`1`-`4`, `V`/`F`, `Enter`, `B` para dejar en blanco) y es accesible (ARIA, foco visible, contraste AA).
- Huecos: no distingue tildes ni mayúsculas y acepta los sinónimos de la lista. Si falla por una letra, dice "¿Quisiste decir…?" y cuenta como fallo. En un texto con varios huecos, cada hueco es un punto. El banco de palabras rellena el hueco con un clic.
- Respuesta corta: el alumno escribe, pulsa "Ver respuesta" y marca qué puntos clave ha incluido; la nota de la pregunta es la proporción marcada. Las exportaciones copian lo que escribió tal cual, aparte, para que alguien (por ejemplo, tutor-explicativo) lo corrija de verdad.
- Varias correctas: casillas, el rango ("Marca 1 o 2 respuestas") bajo el enunciado y botón "Comprobar". El feedback marca con icono y texto las correctas marcadas, las que faltaron y las incorrectas marcadas. Con puntuación parcial aparece el estado "Parcial".
- Baraja las preguntas y las opciones en cada intento. Con dificultad progresiva, solo baraja dentro de cada nivel.
- Feedback inmediato con la explicación y la sección de origen.
- Al final: nota sobre 10 con la penalización, "X correctas · Y incorrectas · Z en blanco de N", desglose por sección ("Repasa: …"), "Repetir solo los fallos" y "Repetir todo", y una revisión pregunta a pregunta: estado con icono y texto, tu respuesta y la correcta con el texto completo, explicación y sección, con filtros por estado y las falladas desplegadas.
- Dos exportaciones, sin conexión: "Descargar resultados (Word)", un DOCX con lo que hay que repasar, las falladas y un mensaje listo para un chat (por ejemplo, con tutor-explicativo), y "Copiar para el chat", lo mismo en Markdown.
- Al imprimir: durante el test, versión en papel con la hoja de soluciones aparte; con el test terminado, la nota y la revisión completa.

## 8. Entrega: siempre el HTML interactivo

El test se entrega siempre como HTML interactivo, en cualquier entorno (Claude Code, Claude.ai, Gemini, ChatGPT…), sin preguntar si se quiere así. Solo se da en texto en el chat si el usuario lo pide expresamente ("dámelo en texto", "sin HTML").

1. Con ejecución de código: `generar_html.py` y `exportar.py --formato docx`, como en la sección 7.
2. Sin ejecución de código: antes de entregar, autorrevisión obligatoria de las claves. Escribir (internamente, sin entregarla) la lista de claves del test redactado, pregunta a pregunta, y compararla con la tabla elegida de `claves.md`. Si no coinciden, rehacer las preguntas afectadas hasta que coincidan. Después, generar el HTML igualmente. Leer `assets/plantilla-test.html` y cambiar la cadena exacta `/*DATOS*/` (aparece una sola vez, en `<script type="application/json" id="datos-test">/*DATOS*/</script>`) por el JSON del test, escribiendo cada `<` del JSON como `\u003c`. No se toca nada más de la plantilla: sale con la paleta neutra y el título lo pone la propia plantilla. Antes, aplicar a mano las comprobaciones de `variedad.md`. Entregarlo como archivo `.html`; si la interfaz no permite archivos, como bloque de código HTML o en Canvas. Añadir una línea: el Word del test se descarga con el botón "Descargar test en Word" del propio HTML.
3. Solo si nada de eso es posible: avisar en una línea de que este chat no permite generar el test interactivo y entregarlo en Markdown, con las soluciones y su explicación al final.

## 9. Calidad de cada pregunta

Detalle y ejemplos en `references/reglas-preguntas.md`.
- Cubrir todo el material en proporción a su peso.
- Los distractores son errores reales del tema que un alumno podría cometer, nunca afirmaciones absurdas. El distractor no es siempre la misma letra (lo garantiza la tabla de claves).
- Prohibidas en los distractores las palabras absolutas ("siempre", "nunca", "exclusivamente", "todas", "únicamente") salvo que también aparezcan en opciones correctas.
- Nunca las 4 opciones correctas ni ninguna: si al redactar salen 4 verdaderas, cambiar una por un error plausible.
- Prohibido "todas las anteriores" y "ninguna de las anteriores" (el validador lo trata como error).
- Nada que no esté en la fuente: ni datos, ni conceptos, ni casos que contradigan el material.
- Explicación de 1-2 frases: por qué la correcta lo es y por qué falla el distractor más tentador.
- Cada pregunta lleva la sección de origen en `seccion`.
- Huecos: el hueco es un concepto clave del tema, nunca un artículo o una palabra de relleno, y la frase no lo delata (ni escrito en otro sitio del texto ni con un artículo delante si hay banco). Los distractores del banco son términos del mismo tema.
- Respuesta corta: preguntas que piden explicar, comparar o aplicar en 1-2 frases. Los puntos clave son concretos ("la trombina convierte el fibrinógeno en fibrina", no "explica bien el proceso") y todos están en la respuesta modelo.

## 10. Antirrepetición

Detalle, límites y ejemplos en `references/variedad.md`.
- **Enunciados:** no más de 2 preguntas pueden empezar con las mismas 3 palabras. Alternar entre pregunta directa, afirmación incompleta, situación ("Un técnico observa que…"), comparación ("¿Qué diferencia a X de Y?"), causa-efecto y orden. Las negativas son como máximo el 10 %, con "NO" en mayúsculas.
- **Opciones:** variar cómo se construyen de una pregunta a otra (cifras, términos, frases, consecuencias). Usar técnicas de distractor distintas: concepto vecino, inversión causa-efecto, dato parcialmente cierto, generalización excesiva, error de cálculo típico, etc.
- **Longitud:** la correcta no es la más larga en más del 30 % de las preguntas, y las opciones de una misma pregunta tienen longitud parecida.
- **Posición:** repartir las correctas entre A y D, sin que ninguna letra pase del 35 % ni haya rachas de 3. Reparto irregular, no uniforme: ninguna letra >35%, pero tampoco todas iguales. En V/F, entre el 40 y el 60 % verdaderas.
- **Pistas:** sin concordancias que delaten (género, número, "un/una" al final del enunciado). Sin "siempre", "nunca", "todos" o "ninguno" solo en los distractores. Sin una palabra del enunciado que solo se repita en la correcta.
- **Varias correctas** (`multirrespuesta`): el reparto se planifica antes de redactar, como la posición. Con "1-2", entre el 35 y el 65 % de las preguntas con 1 correcta; cada letra correcta en el 20-45 % de las preguntas (con 12 o más; con menos, 15-60 %); ninguna combinación (p. ej. A+B) en más del 30 %; ni siempre letras seguidas ni siempre empezando por la A. Marcar siempre la combinación más frecuente o "solo A" no puede pasar de 5/10. Los tres primeros son ERROR en `validar.py`, no aviso.
- **Enunciado neutro en varias correctas:** no dice cuántas correctas tiene esa pregunta ni lo delata con la gramática. Formas neutras: "Sobre X:", "Respecto a…", "Señala lo que corresponde a…". Nunca "dos", "ambas" ni una enumeración "X y Y" que encaje justo con dos correctas. Si alguno queda en plural o en dos partes, mezclar: enunciados de dos partes que a veces tienen 1 correcta y en singular que a veces tienen 2. `validar.py` avisa si el número de correctas se adivina por el enunciado en más del 70 % de las preguntas. El rango lo pone el HTML.
- **Explicaciones:** cada una empieza distinto. Nada de "Esto es así porque…" en todas.
- **Entre tests:** si el usuario pide otro test del mismo material, no repetir enunciados ni el plan cognitivo. Cambiar el ángulo: más casos donde antes hubo datos, otras secciones como protagonistas, otros distractores.

## 11. Autorrevisión

Además del validador:
1. ¿Cada pregunta tiene una sola respuesta defendible con la fuente en la mano?
2. ¿Alguna se responde con el enunciado o las opciones de otra?
3. Leídas seguidas, ¿suenan a molde?
4. ¿Los enunciados o las explicaciones suenan a IA? Revisarlos con la lista de `references/tono.md`.

## 12. Entrega

Dar el HTML (ruta, archivo o bloque, según la sección 8), el Word, el JSON y el informe de variedad en una línea. Terminar con una sola línea que ofrezca exportar:
"Si te sirve, lo exporto a Moodle (GIFT), Kahoot (CSV), Anki o Quizlet."

Exportar a esos formatos solo si se pide:

```
python scripts/exportar.py test-<tema>.json --formato gift|kahoot|anki|quizlet -o salida
```

Word necesita python-docx; si falta, el script da el comando `pip` exacto.

**Kahoot** limita la pregunta (contexto incluido) a 120 caracteres y cada respuesta a 75, y no admite huecos. Antes de omitir nada:
1. Exportar una primera vez. El script lista las preguntas que no caben y su longitud.
2. Copiar el test a `test-<tema>-kahoot.json` y reescribir solo esas preguntas para que quepan sin cambiar el sentido. Se quitan rodeos y datos que no deciden la respuesta, se resume el contexto de los casos y las opciones pasan a formato "X: …". La correcta y las técnicas de distractor no cambian.
3. Validar `test-<tema>-kahoot.json` con `validar.py`, con el tope de la sección 6. Acortar no puede delatar la correcta.
4. Exportar desde `test-<tema>-kahoot.json`. Solo se omiten las de huecos y las de respuesta corta, que Kahoot no admite, y las de varias correctas: en Kahoot basta con elegir una de las correctas.

En GIFT, un texto con varios huecos sale como una pregunta por hueco y la respuesta corta, como pregunta de ensayo con la respuesta modelo y los puntos clave de retroalimentación. Al usuario se le dice el número exacto: "Exportadas 10 de 12; omitidas 2 de huecos (p03, p08)".

## Ejemplo

`examples/test-hemostasia.json` y `.html`: 12 preguntas de tipo mezcla y dificultad progresiva, sobre el texto sintético de hemostasia que también usa de ejemplo creador-apuntes. Tiene 6 secciones y los 6 niveles cognitivos, y pasa `validar.py` con 10/10. `examples/test-huecos.json` y `.html`: solo huecos (5 sueltos y 3 textos con varios huecos) con banco de palabras. `examples/test-respuesta-corta.json` y `.html`: 6 preguntas de respuesta corta. `examples/test-multiple.json` y `.html`: 12 preguntas de varias correctas ("1-2", todo o nada) sobre la misma fuente; pasa `validar.py` con 10/10 y nadie aprueba marcando siempre lo mismo. `resultados-intento-ejemplo.docx` y `.md` son lo que exporta la pantalla final tras un intento con 2 fallos y 2 en blanco.
