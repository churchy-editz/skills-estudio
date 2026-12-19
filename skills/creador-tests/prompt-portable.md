# creador-tests (versión portable)

<!-- Generado por tools/generar_portables.py a partir de SKILL.md, references/ y assets/. No lo edites a mano: regenéralo. -->

Estas son las instrucciones completas de la skill, en un solo texto para usarlas en un chat sin soporte de skills (un GPT, un Gem o un proyecto). Donde se habla de scripts (`scripts/…`): si puedes ejecutar código pero no tienes los scripts, o no puedes ejecutar código, aplica a mano las comprobaciones de la sección «Si no puedes ejecutar código», al final de las instrucciones. Los archivos de referencia van como anexos al final.

**Cuándo usarla:** Crea tests para aprender a partir de material de estudio (PDF, DOCX, texto, fotos o los apuntes de creador-apuntes en HTML, DOCX o Markdown). Cada pregunta explica por qué la correcta lo es y por qué falla el distractor más tentador, y las opciones falsas son errores reales de alumno. Mezcla opción múltiple (una o varias correctas), verdadero/falso, huecos, casos prácticos y respuesta corta, y valida la variedad para que el test no tenga forma de molde. Entrega un HTML interactivo (nota, repaso por secciones, repetir fallos, versión imprimible), un Word con las soluciones aparte y el JSON, exportable a Moodle, Kahoot, Anki o Quizlet. Usar cuando el usuario diga "hazme un test de este tema", "genera preguntas tipo test", "examen de prueba de estos apuntes", "quiero practicar con preguntas", "make a quiz from this" o "practice exam questions", o pida un test, un simulacro o preguntas de repaso para estudiar u opositar.

**Requisitos:** Python 3.11 o posterior para validar, generar el HTML y exportar; python-docx solo para exportar a Word.

## Creador de tests

Convierte un material de estudio en un test que sirva para aprender: cada fallo explica por qué, y las opciones incorrectas son errores que un alumno cometería de verdad. El riesgo principal es el test en molde, con todas las preguntas iguales o una correcta que se adivina por su aspecto. La variedad se planifica antes de redactar y se mide con `scripts/validar.py`.

### 1. Entrada

Acepta PDF, DOCX, texto pegado, fotos de apuntes y los apuntes de creador-apuntes (HTML, DOCX o Markdown).
- Leer el material entero y contar sus palabras antes de preguntar nada.
- Fotos o PDF escaneados: transcribir primero. Lo ilegible no se pregunta.
- Apuntes de creador-apuntes: sus títulos son las secciones del test. Las cajas Dato clave y Ojo señalan lo que más conviene preguntar.
- Diapositivas: el número de preguntas se calcula con las palabras, no con las diapositivas, que traen poco texto. Las etiquetas de los diagramas salen desordenadas al extraer el texto. Si no se puede reconstruir con seguridad qué relaciona un diagrama, no se pregunta por él. Si la presentación termina con preguntas de repaso, cada una tiene que quedar cubierta por alguna pregunta del test.

### 2. Una sola pregunta inicial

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

### 3. Nivel

Deducirlo por la fuente, el vocabulario y lo que diga el usuario: ESO/Bachillerato, universidad, oposiciones o profesional. Con dudas entre dos niveles: vocabulario del más alto, explicaciones del más bajo.
- ESO/Bachillerato: casos cotidianos y vocabulario del libro.
- Universidad: terminología de la disciplina, más preguntas de distinguir y aplicar.
- Oposiciones/normativa: preguntas sobre la literalidad (plazos, cifras, órganos, número de artículo). Cada distractor cambia una sola pieza de la norma.
- Profesional: casos de decisión y detección de errores de procedimiento.

### 4. Planificar antes de redactar

1. Listar los conceptos evaluables del material, sección por sección.
2. Repartir las preguntas en proporción al peso de cada sección. Ninguna sección se queda sin pregunta.
3. Asignar a cada pregunta un nivel cognitivo en rotación: recordar, comprender, distinguir, aplicar, detectar un error, ordenar o relacionar. Ningún nivel pasa del 40 % del test.
4. Asignar a cada pregunta una forma de enunciado y, a cada distractor, una técnica (catálogos en el anexo `variedad.md`).
5. Con dificultad progresiva: recordar y comprender al principio, aplicar y detectar errores al final.
6. **Claves, OBLIGATORIO y antes de redactar, con o sin ejecución de código.** Las letras correctas no las decide quien redacta: sin un reparto fijado de antemano, las correctas acaban por inercia en A, B, C y la D queda de distractor absurdo. Elegir en el anexo `claves.md` una tabla del rango pedido ("1" para una correcta; "1-2" o "1-3") y del número de preguntas. Si no está ese número, la siguiente más larga, recortada desde el final. Cada pregunta se redacta para encajar con su clave: las opciones correctas van exactamente en esas letras. Prohibido cambiar una clave "para que quede mejor": si no encaja, se cambia la pregunta.

El plan no se entrega. Sirve para que la variedad salga del diseño y no de retocar el test al final.

### 5. Generar el JSON

Escribir `test-<tema>.json` según el anexo `esquema.md` (`<tema>` en minúsculas, con guiones y sin tildes). Con dificultad progresiva, poner `"dificultad": "progresiva"` en `meta`. Incluir siempre `meta.secciones`. Con varias correctas, el tipo es `multirrespuesta` y `meta` lleva `correctas_por_pregunta` (lo pedido, p. ej. `"1-2"`) y `puntuacion_multirrespuesta`. Un texto con varios huecos es `huecos_texto`; con banco de palabras, `meta.banco_palabras: true` y cada pregunta de huecos lleva 1-2 `distractores_banco`. La respuesta corta es `respuesta_corta`, con `respuesta_modelo` y 2-4 `puntos_clave`.

### 6. Validar

```
python scripts/validar.py test-<tema>.json
```

El objetivo es "ERRORES: ninguno", "AVISOS DE PATRÓN: ninguno" y "Variedad: 10/10". Los avisos de repetición NO se ignoran: indican que el test tiene forma de molde. El informe dice la categoría y los ids afectados.

Tope de correcciones:
1. **Hasta 3 rondas** de corregir y volver a validar. Los errores se corrigen siempre, sin tope.
2. Si tras la tercera ronda siguen los avisos, retocar no basta. Se **replanifican desde la sección 4 solo las preguntas afectadas**: nuevo concepto, nivel cognitivo, forma de enunciado y técnicas de distractor. Después se redactan de cero y se valida una vez más. El resto del test no se toca.
3. Si aun así queda algún aviso, se entrega el test diciendo qué aviso queda, en qué preguntas y por qué no se ha podido resolver. Por ejemplo: "el material solo tiene dos secciones con datos ordenables y la pregunta de orden necesita tres distractores `orden_alterado`".

### 7. Generar el HTML y el Word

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

### 8. Entrega: siempre el HTML interactivo

El test se entrega siempre como HTML interactivo, en cualquier entorno (Claude Code, Claude.ai, Gemini, ChatGPT…), sin preguntar si se quiere así. Solo se da en texto en el chat si el usuario lo pide expresamente ("dámelo en texto", "sin HTML").

1. Con ejecución de código: `generar_html.py` y `exportar.py --formato docx`, como en la sección 7.
2. Sin ejecución de código: antes de entregar, autorrevisión obligatoria de las claves. Escribir (internamente, sin entregarla) la lista de claves del test redactado, pregunta a pregunta, y compararla con la tabla elegida de `claves.md`. Si no coinciden, rehacer las preguntas afectadas hasta que coincidan. Después, generar el HTML igualmente. Leer el anexo `plantilla-test.html` y cambiar la cadena exacta `/*DATOS*/` (aparece una sola vez, en `<script type="application/json" id="datos-test">/*DATOS*/</script>`) por el JSON del test, escribiendo cada `<` del JSON como `\u003c`. No se toca nada más de la plantilla: sale con la paleta neutra y el título lo pone la propia plantilla. Antes, aplicar a mano las comprobaciones de `variedad.md`. Entregarlo como archivo `.html`; si la interfaz no permite archivos, como bloque de código HTML o en Canvas. Añadir una línea: el Word del test se descarga con el botón "Descargar test en Word" del propio HTML.
3. Solo si nada de eso es posible: avisar en una línea de que este chat no permite generar el test interactivo y entregarlo en Markdown, con las soluciones y su explicación al final.

### 9. Calidad de cada pregunta

Detalle y ejemplos en el anexo `reglas-preguntas.md`.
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

### 10. Antirrepetición

Detalle, límites y ejemplos en el anexo `variedad.md`.
- **Enunciados:** no más de 2 preguntas pueden empezar con las mismas 3 palabras. Alternar entre pregunta directa, afirmación incompleta, situación ("Un técnico observa que…"), comparación ("¿Qué diferencia a X de Y?"), causa-efecto y orden. Las negativas son como máximo el 10 %, con "NO" en mayúsculas.
- **Opciones:** variar cómo se construyen de una pregunta a otra (cifras, términos, frases, consecuencias). Usar técnicas de distractor distintas: concepto vecino, inversión causa-efecto, dato parcialmente cierto, generalización excesiva, error de cálculo típico, etc.
- **Longitud:** la correcta no es la más larga en más del 30 % de las preguntas, y las opciones de una misma pregunta tienen longitud parecida.
- **Posición:** repartir las correctas entre A y D, sin que ninguna letra pase del 35 % ni haya rachas de 3. Reparto irregular, no uniforme: ninguna letra >35%, pero tampoco todas iguales. En V/F, entre el 40 y el 60 % verdaderas.
- **Pistas:** sin concordancias que delaten (género, número, "un/una" al final del enunciado). Sin "siempre", "nunca", "todos" o "ninguno" solo en los distractores. Sin una palabra del enunciado que solo se repita en la correcta.
- **Varias correctas** (`multirrespuesta`): el reparto se planifica antes de redactar, como la posición. Con "1-2", entre el 35 y el 65 % de las preguntas con 1 correcta; cada letra correcta en el 20-45 % de las preguntas (con 12 o más; con menos, 15-60 %); ninguna combinación (p. ej. A+B) en más del 30 %; ni siempre letras seguidas ni siempre empezando por la A. Marcar siempre la combinación más frecuente o "solo A" no puede pasar de 5/10. Los tres primeros son ERROR en `validar.py`, no aviso.
- **Enunciado neutro en varias correctas:** no dice cuántas correctas tiene esa pregunta ni lo delata con la gramática. Formas neutras: "Sobre X:", "Respecto a…", "Señala lo que corresponde a…". Nunca "dos", "ambas" ni una enumeración "X y Y" que encaje justo con dos correctas. Si alguno queda en plural o en dos partes, mezclar: enunciados de dos partes que a veces tienen 1 correcta y en singular que a veces tienen 2. `validar.py` avisa si el número de correctas se adivina por el enunciado en más del 70 % de las preguntas. El rango lo pone el HTML.
- **Explicaciones:** cada una empieza distinto. Nada de "Esto es así porque…" en todas.
- **Entre tests:** si el usuario pide otro test del mismo material, no repetir enunciados ni el plan cognitivo. Cambiar el ángulo: más casos donde antes hubo datos, otras secciones como protagonistas, otros distractores.

### 11. Autorrevisión

Además del validador:
1. ¿Cada pregunta tiene una sola respuesta defendible con la fuente en la mano?
2. ¿Alguna se responde con el enunciado o las opciones de otra?
3. Leídas seguidas, ¿suenan a molde?
4. ¿Los enunciados o las explicaciones suenan a IA? Revisarlos con la lista de el anexo `tono.md`.

### 12. Entrega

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

## Si no puedes ejecutar código

`scripts/validar.py` comprueba el test; `generar_html.py` y `exportar.py` producen los archivos. Sin código:

- **Entrega, siempre el HTML interactivo (sección 8):** la plantilla `plantilla-test.html` no va dentro de este portable por tamaño; se sube aparte, como segundo archivo de conocimiento. Léela y cambia la cadena exacta `/*DATOS*/` (aparece una sola vez) por el JSON del test, con cada `<` escrito como `\u003c`, sin tocar nada más. Entrégalo como archivo `.html`; si la interfaz no permite archivos, como bloque de código HTML o en Canvas. Di en una línea que el Word del test (preguntas y, aparte, soluciones) se descarga con el botón "Descargar test en Word" del propio HTML. Solo si la plantilla no está entre tus archivos o no hay forma de entregar el HTML, avisa en una línea de que este chat no permite generar el test interactivo y entrega el test en Markdown con las soluciones al final. En texto también, si el usuario lo pide expresamente.
- **Exportaciones:** los formatos GIFT, CSV de Kahoot, etc. solo se escriben a mano si el usuario los pide.
- **Errores, que hay que corregir siempre:** cada pregunta tiene `id` único, `tipo`, `nivel_cognitivo`, `enunciado`, `explicacion`, `dificultad` (1-3) y `seccion`; las de opción múltiple y casos, 4 opciones distintas y `correcta` entre 0 y 3; las de huecos, exactamente un `___`; ninguna opción es "todas/ninguna de las anteriores".
- **Variedad (límites de la tabla del anexo `variedad.md`):**
  - como mucho 2 enunciados con las mismas 3 primeras palabras;
  - la correcta es la opción más larga en el 30 % de las preguntas o menos, y en cada pregunta la opción más larga mide como mucho el doble que la más corta;
  - ninguna letra es la correcta en más del 35 % de las preguntas y no hay rachas de 3 iguales; con 8 o más preguntas de opciones, las cuatro letras tampoco pueden salir exactamente las mismas veces;
  - en verdadero/falso, entre el 40 y el 60 % son verdaderas;
  - ningún nivel cognitivo ni ninguna técnica de distractor pasa del 40 %;
  - negativas, como mucho el 10 %, con "NO" en mayúsculas;
  - "siempre/nunca/todos/ninguno" no aparecen solo en los distractores;
  - ninguna palabra del enunciado se repite solo en la correcta, y ningún enunciado termina en artículo;
  - como mucho 2 explicaciones empiezan con las mismas 3 palabras;
  - todas las secciones tienen al menos una pregunta.
- Cuenta cada límite sobre el test completo antes de entregarlo e indica en la entrega si queda alguno sin cumplir y por qué.

---

## Anexo: `claves.md`

### Tablas de claves

<!-- Generado por tools/generar_claves.py (semilla fija). No lo edites a mano. -->

Las claves (qué letras son correctas en cada pregunta) no las decide quien redacta: se copian de aquí. Cada tabla ya cumple las reglas de reparto de `validar.py`, también recortada desde el final hasta el tamaño anterior de la lista.

Cómo se usa:
1. Elegir la sección del rango pedido y la tabla del número de preguntas. Si no está ese número, la siguiente más larga, recortada desde el final (con 18 preguntas: la de 20, preguntas 1-18). Con más de 40, una de 40 y, a continuación, otra de 40 recortada.
2. Elegir una de las tres tablas (para un segundo test del mismo material, otra distinta).
3. Redactar cada pregunta para su clave: las opciones correctas van en esas letras y las demás son distractores. Prohibido cambiar una clave "para que quede mejor": se cambia la pregunta.
4. En un test de tipo mezcla, la tabla "1" vale para las preguntas de opción múltiple y casos, en su orden, saltando las de otros tipos.

#### Una correcta (opción múltiple y casos)

##### 1 · 10 preguntas

- Tabla 1: 1: C · 2: B · 3: D · 4: C · 5: A · 6: A · 7: D · 8: B · 9: A · 10: B
- Tabla 2: 1: B · 2: D · 3: C · 4: D · 5: A · 6: A · 7: B · 8: C · 9: C · 10: B
- Tabla 3: 1: A · 2: B · 3: D · 4: C · 5: C · 6: D · 7: A · 8: B · 9: C · 10: A

##### 1 · 12 preguntas

- Tabla 1: 1: B · 2: D · 3: C · 4: C · 5: A · 6: D · 7: B · 8: A · 9: C · 10: B · 11: D · 12: D
- Tabla 2: 1: C · 2: D · 3: C · 4: B · 5: B · 6: A · 7: D · 8: A · 9: C · 10: D · 11: B · 12: B
- Tabla 3: 1: B · 2: D · 3: D · 4: C · 5: C · 6: B · 7: A · 8: C · 9: D · 10: B · 11: A · 12: C

##### 1 · 15 preguntas

- Tabla 1: 1: C · 2: A · 3: D · 4: B · 5: B · 6: C · 7: D · 8: B · 9: D · 10: A · 11: C · 12: D · 13: A · 14: C · 15: A
- Tabla 2: 1: B · 2: A · 3: C · 4: A · 5: C · 6: B · 7: A · 8: B · 9: D · 10: D · 11: C · 12: C · 13: D · 14: A · 15: A
- Tabla 3: 1: D · 2: B · 3: A · 4: D · 5: B · 6: C · 7: A · 8: D · 9: A · 10: C · 11: B · 12: C · 13: D · 14: C · 15: A

##### 1 · 20 preguntas

- Tabla 1: 1: C · 2: D · 3: C · 4: A · 5: B · 6: A · 7: C · 8: B · 9: D · 10: A · 11: C · 12: A · 13: B · 14: B · 15: D · 16: A · 17: C · 18: A · 19: B · 20: A
- Tabla 2: 1: D · 2: A · 3: B · 4: A · 5: D · 6: C · 7: B · 8: D · 9: D · 10: A · 11: C · 12: B · 13: C · 14: B · 15: A · 16: D · 17: C · 18: B · 19: D · 20: D
- Tabla 3: 1: A · 2: A · 3: B · 4: A · 5: D · 6: D · 7: C · 8: A · 9: C · 10: D · 11: C · 12: D · 13: B · 14: B · 15: C · 16: B · 17: D · 18: C · 19: A · 20: C

##### 1 · 24 preguntas

- Tabla 1: 1: B · 2: C · 3: B · 4: A · 5: B · 6: B · 7: D · 8: A · 9: C · 10: D · 11: C · 12: C · 13: A · 14: B · 15: D · 16: C · 17: A · 18: C · 19: D · 20: B · 21: A · 22: D · 23: B · 24: A
- Tabla 2: 1: D · 2: C · 3: D · 4: D · 5: B · 6: D · 7: C · 8: A · 9: B · 10: C · 11: A · 12: C · 13: C · 14: D · 15: B · 16: A · 17: B · 18: C · 19: B · 20: A · 21: B · 22: A · 23: B · 24: B
- Tabla 3: 1: B · 2: C · 3: A · 4: A · 5: C · 6: D · 7: A · 8: D · 9: C · 10: B · 11: D · 12: C · 13: B · 14: A · 15: D · 16: A · 17: A · 18: B · 19: D · 20: C · 21: A · 22: D · 23: D · 24: A

##### 1 · 30 preguntas

- Tabla 1: 1: C · 2: D · 3: C · 4: B · 5: B · 6: A · 7: D · 8: D · 9: A · 10: B · 11: D · 12: B · 13: C · 14: A · 15: A · 16: D · 17: B · 18: B · 19: A · 20: C · 21: D · 22: A · 23: C · 24: A · 25: A · 26: B · 27: D · 28: B · 29: D · 30: D
- Tabla 2: 1: A · 2: A · 3: D · 4: B · 5: C · 6: C · 7: B · 8: D · 9: A · 10: B · 11: D · 12: B · 13: C · 14: A · 15: C · 16: B · 17: B · 18: C · 19: C · 20: A · 21: A · 22: B · 23: B · 24: C · 25: A · 26: D · 27: C · 28: D · 29: D · 30: C
- Tabla 3: 1: C · 2: D · 3: A · 4: B · 5: B · 6: A · 7: A · 8: D · 9: C · 10: D · 11: B · 12: A · 13: B · 14: B · 15: D · 16: C · 17: B · 18: D · 19: C · 20: A · 21: B · 22: C · 23: A · 24: A · 25: D · 26: A · 27: B · 28: B · 29: D · 30: D

##### 1 · 40 preguntas

- Tabla 1: 1: C · 2: A · 3: D · 4: B · 5: D · 6: A · 7: D · 8: C · 9: D · 10: B · 11: D · 12: B · 13: D · 14: A · 15: D · 16: B · 17: C · 18: D · 19: B · 20: C · 21: D · 22: D · 23: A · 24: A · 25: C · 26: B · 27: B · 28: A · 29: B · 30: A · 31: C · 32: B · 33: C · 34: D · 35: C · 36: B · 37: D · 38: C · 39: D · 40: D
- Tabla 2: 1: C · 2: C · 3: B · 4: A · 5: D · 6: A · 7: B · 8: C · 9: D · 10: A · 11: C · 12: C · 13: D · 14: C · 15: D · 16: D · 17: A · 18: A · 19: D · 20: C · 21: D · 22: C · 23: A · 24: B · 25: B · 26: D · 27: A · 28: A · 29: C · 30: A · 31: C · 32: D · 33: B · 34: C · 35: D · 36: B · 37: D · 38: A · 39: D · 40: C
- Tabla 3: 1: D · 2: A · 3: B · 4: A · 5: C · 6: A · 7: C · 8: D · 9: C · 10: C · 11: A · 12: A · 13: D · 14: D · 15: C · 16: A · 17: D · 18: D · 19: A · 20: B · 21: C · 22: B · 23: A · 24: A · 25: D · 26: D · 27: B · 28: B · 29: A · 30: D · 31: B · 32: C · 33: C · 34: D · 35: C · 36: D · 37: A · 38: B · 39: C · 40: D

#### Varias correctas, "1-2"

##### 1-2 · 10 preguntas

- Tabla 1: 1: D · 2: A · 3: A,D · 4: B · 5: C,D · 6: A,D · 7: C · 8: A,C · 9: D · 10: A,C
- Tabla 2: 1: B,C · 2: A · 3: D · 4: B,C · 5: D · 6: B · 7: B · 8: A,C · 9: A,C · 10: B,C
- Tabla 3: 1: A,D · 2: C · 3: A · 4: A,C · 5: C,D · 6: B,C · 7: A,D · 8: B · 9: B · 10: B

##### 1-2 · 12 preguntas

- Tabla 1: 1: B · 2: A,D · 3: A,B · 4: C · 5: B · 6: A,B · 7: A,C · 8: C · 9: B,D · 10: A · 11: C,D · 12: C
- Tabla 2: 1: C · 2: D · 3: A,B · 4: C,D · 5: B,C · 6: A,D · 7: B · 8: B,C · 9: C · 10: B · 11: A · 12: A,D
- Tabla 3: 1: A,D · 2: B,C · 3: C,D · 4: A,D · 5: A · 6: C · 7: B · 8: B · 9: B · 10: A,B · 11: A,D · 12: D

##### 1-2 · 15 preguntas

- Tabla 1: 1: C,D · 2: D · 3: C · 4: A,C · 5: B · 6: B · 7: A,B · 8: C · 9: A · 10: A,B · 11: C,D · 12: A,D · 13: D · 14: B,C · 15: A
- Tabla 2: 1: A · 2: C · 3: B · 4: B,D · 5: A · 6: B,D · 7: C · 8: A,D · 9: B · 10: A,C · 11: C,D · 12: D · 13: B · 14: A,B · 15: C,D
- Tabla 3: 1: A · 2: C · 3: C · 4: A,C · 5: D · 6: B,D · 7: B · 8: B · 9: C · 10: B,C · 11: A,D · 12: B,D · 13: A · 14: B,D · 15: C,D

##### 1-2 · 20 preguntas

- Tabla 1: 1: B,D · 2: A,B · 3: D · 4: A,C · 5: D · 6: C,D · 7: A,B · 8: C · 9: C · 10: B · 11: B,C · 12: D · 13: A · 14: A · 15: D · 16: A · 17: C,D · 18: B,C · 19: A,D · 20: C,D
- Tabla 2: 1: D · 2: C · 3: B,C · 4: C · 5: C · 6: A,D · 7: A,C · 8: B,D · 9: A,B · 10: D · 11: A,C · 12: A,D · 13: B · 14: D · 15: B,D · 16: B · 17: A,C · 18: A · 19: B,C · 20: B
- Tabla 3: 1: A,C · 2: A · 3: C,D · 4: A · 5: C · 6: B,D · 7: B · 8: A,B · 9: D · 10: B · 11: A,D · 12: B,C · 13: B · 14: C,D · 15: C · 16: B · 17: A,D · 18: A,C · 19: A,C · 20: A

##### 1-2 · 24 preguntas

- Tabla 1: 1: A · 2: C,D · 3: C · 4: A,C · 5: B,D · 6: B,C · 7: D · 8: B,C · 9: A · 10: D · 11: B,D · 12: A,C · 13: A · 14: B · 15: A · 16: B,D · 17: B · 18: A,C · 19: A,D · 20: B,C · 21: A,B · 22: D · 23: A · 24: C
- Tabla 2: 1: D · 2: A · 3: A · 4: B · 5: C,D · 6: A,C · 7: D · 8: D · 9: A,C · 10: D · 11: B,C · 12: A,B · 13: A,B · 14: B,D · 15: C · 16: B · 17: C,D · 18: B · 19: B,C · 20: A,D · 21: B,C · 22: D · 23: A · 24: A,C
- Tabla 3: 1: A · 2: C,D · 3: B,C · 4: C · 5: C,D · 6: B,C · 7: A · 8: A,B · 9: C · 10: A,D · 11: D · 12: B,C · 13: C · 14: B,C · 15: A · 16: D · 17: A,B · 18: B,D · 19: D · 20: A,D · 21: A · 22: B · 23: D · 24: B,D

##### 1-2 · 30 preguntas

- Tabla 1: 1: A · 2: A,C · 3: B · 4: A · 5: A · 6: D · 7: A,D · 8: B · 9: B,C · 10: B · 11: B,D · 12: D · 13: C,D · 14: B · 15: B · 16: A,D · 17: C,D · 18: B · 19: A,D · 20: B,D · 21: C,D · 22: B,C · 23: A,C · 24: B,C · 25: C · 26: D · 27: B,C · 28: C · 29: A · 30: C,D
- Tabla 2: 1: D · 2: B,C · 3: A,C · 4: A · 5: C · 6: A,C · 7: B · 8: A,D · 9: A,B · 10: B · 11: D · 12: D · 13: A · 14: C,D · 15: A,D · 16: B,D · 17: A,D · 18: B · 19: B · 20: A,D · 21: A · 22: A · 23: B,D · 24: C · 25: C,D · 26: C · 27: A,D · 28: B,C · 29: B,D · 30: C
- Tabla 3: 1: A · 2: B,C · 3: B,D · 4: A · 5: B · 6: C · 7: B,D · 8: A,B · 9: A,B · 10: A,D · 11: D · 12: C,D · 13: A · 14: B,D · 15: C · 16: A,D · 17: A,C · 18: D · 19: C · 20: D · 21: C,D · 22: C · 23: A,C · 24: B · 25: B,D · 26: A,B · 27: A · 28: C · 29: C · 30: A,C

##### 1-2 · 40 preguntas

- Tabla 1: 1: A · 2: A · 3: C · 4: A,D · 5: B · 6: A,C · 7: B,C · 8: C,D · 9: B · 10: B,C · 11: A · 12: A,B · 13: A,D · 14: B,D · 15: B,D · 16: A · 17: C,D · 18: C · 19: B,C · 20: D · 21: B · 22: A · 23: A,C · 24: D · 25: A,C · 26: B · 27: D · 28: B,C · 29: B,C · 30: D · 31: B · 32: D · 33: A,B · 34: A · 35: A,D · 36: B,D · 37: C,D · 38: C · 39: A,B · 40: D
- Tabla 2: 1: A · 2: C · 3: A · 4: C · 5: B,D · 6: C,D · 7: D · 8: C · 9: B,C · 10: B,C · 11: B,D · 12: D · 13: B · 14: C,D · 15: B,C · 16: C,D · 17: B,C · 18: A · 19: A · 20: A,B · 21: B · 22: B,D · 23: A · 24: A,B · 25: A · 26: B · 27: C,D · 28: D · 29: C · 30: C,D · 31: D · 32: A · 33: A,D · 34: A,C · 35: A · 36: A,B · 37: A,C · 38: C · 39: B,C · 40: C,D
- Tabla 3: 1: B · 2: A,B · 3: B,C · 4: B · 5: C · 6: A · 7: B · 8: A · 9: C,D · 10: C · 11: C,D · 12: D · 13: C,D · 14: B,D · 15: C · 16: B,C · 17: B · 18: B · 19: A,D · 20: B,D · 21: A · 22: A,D · 23: A,C · 24: A · 25: A,D · 26: B,C · 27: C · 28: A,D · 29: A,C · 30: C · 31: D · 32: A,D · 33: D · 34: A,C · 35: A · 36: B · 37: A,C · 38: B · 39: A,C · 40: B,C

#### Varias correctas, "1-3"

##### 1-3 · 10 preguntas

- Tabla 1: 1: B,C,D · 2: A,C · 3: A · 4: D · 5: B · 6: A,B,C · 7: C · 8: A,B · 9: A,B,C · 10: B,C
- Tabla 2: 1: A,C,D · 2: B,C · 3: A,C,D · 4: B · 5: A,D · 6: D · 7: B · 8: A,B,D · 9: C · 10: A,C
- Tabla 3: 1: A,C,D · 2: A,B · 3: A,C,D · 4: A,C · 5: B · 6: B · 7: C · 8: B,C,D · 9: C,D · 10: B

##### 1-3 · 12 preguntas

- Tabla 1: 1: A,B · 2: D · 3: C,D · 4: A,C,D · 5: A · 6: A,B,C · 7: B,C · 8: A,B,C · 9: A · 10: C,D · 11: D · 12: B,C,D
- Tabla 2: 1: B,C · 2: B · 3: A,C,D · 4: B,C,D · 5: A,C,D · 6: D · 7: B,C · 8: A,B,D · 9: A,D · 10: B,D · 11: A · 12: C
- Tabla 3: 1: A,B,D · 2: B,C,D · 3: D · 4: C · 5: A · 6: B,C · 7: A,C,D · 8: C,D · 9: A · 10: B,D · 11: A,C · 12: A,B,D

##### 1-3 · 15 preguntas

- Tabla 1: 1: C · 2: A · 3: A · 4: B,D · 5: C · 6: A,D · 7: B,D · 8: B,C,D · 9: B · 10: A,B · 11: A,B,C · 12: A,C,D · 13: A,B,D · 14: B,C · 15: A,C,D
- Tabla 2: 1: A · 2: C · 3: B,D · 4: B · 5: A,B,C · 6: B,D · 7: B,C,D · 8: A,B · 9: A,D · 10: D · 11: C,D · 12: A,C,D · 13: B · 14: A,B,C · 15: B,C,D
- Tabla 3: 1: D · 2: C · 3: A,B,D · 4: B · 5: A,C,D · 6: A,B,C · 7: A,C · 8: C,D · 9: D · 10: A,B,D · 11: A,B,D · 12: B,C · 13: A · 14: B,C · 15: B,D

##### 1-3 · 20 preguntas

- Tabla 1: 1: D · 2: C · 3: A,C,D · 4: A,C,D · 5: A · 6: B,D · 7: B,C,D · 8: A,B,C · 9: B · 10: B,C · 11: B · 12: D · 13: A,C · 14: A,C,D · 15: B,C · 16: D · 17: A,B,D · 18: A,D · 19: A,B · 20: A,C
- Tabla 2: 1: D · 2: B · 3: B,D · 4: A,C,D · 5: A,C,D · 6: B,C · 7: A,B,C · 8: D · 9: A,C · 10: A,C,D · 11: B,D · 12: A,B,D · 13: C · 14: A,B,D · 15: B · 16: A · 17: C,D · 18: B · 19: A,B · 20: A,C
- Tabla 3: 1: A,C,D · 2: C,D · 3: C · 4: A,B · 5: A,C · 6: A,B,C · 7: A,D · 8: B,C · 9: A,B,D · 10: B,C · 11: B · 12: B · 13: A · 14: D · 15: A,B,D · 16: A,B,D · 17: A · 18: B,C,D · 19: A,C · 20: D

##### 1-3 · 24 preguntas

- Tabla 1: 1: A,D · 2: A,B,C · 3: D · 4: C · 5: A,B,C · 6: A · 7: A,B,D · 8: B,C · 9: B,D · 10: A,D · 11: A,C,D · 12: B,C · 13: C · 14: B,C · 15: C · 16: A,C,D · 17: B · 18: A,C,D · 19: B · 20: A,B,D · 21: C · 22: A,B,D · 23: B,C · 24: B,C
- Tabla 2: 1: B,C · 2: A,C,D · 3: B,D · 4: B · 5: B · 6: A,B,C · 7: A,B,D · 8: A,B,D · 9: A,C,D · 10: C · 11: A,B,C · 12: D · 13: A,B · 14: D · 15: B,C,D · 16: A,B,D · 17: C · 18: A · 19: C · 20: B,D · 21: C,D · 22: B,C · 23: A,C · 24: C,D
- Tabla 3: 1: B,C · 2: B,C,D · 3: A,C,D · 4: D · 5: B,D · 6: A,B,C · 7: C,D · 8: B,C · 9: C · 10: B,C · 11: A · 12: C · 13: A,B,D · 14: A,C · 15: A,C,D · 16: A · 17: A,B,D · 18: D · 19: A,C,D · 20: A,B · 21: A,B,D · 22: B,D · 23: C · 24: C

##### 1-3 · 30 preguntas

- Tabla 1: 1: A · 2: A,C · 3: B · 4: B · 5: A,D · 6: B · 7: A,B · 8: B,C,D · 9: C · 10: B,C · 11: C,D · 12: A,C,D · 13: A,B,D · 14: D · 15: A,C,D · 16: A,C · 17: A,C · 18: A · 19: B,C,D · 20: A,C · 21: A,D · 22: B · 23: A,C · 24: B,C,D · 25: D · 26: A,B,D · 27: A,B,C · 28: A,B,D · 29: B,C,D · 30: D
- Tabla 2: 1: A,B · 2: B,C · 3: A,C · 4: A · 5: C,D · 6: B · 7: A · 8: A · 9: A,B · 10: A,B,D · 11: B,C,D · 12: A,D · 13: B,C,D · 14: A,C,D · 15: B,C,D · 16: B,C · 17: A,B,D · 18: D · 19: A · 20: B,C,D · 21: D · 22: B,C · 23: A,B · 24: A,B,C · 25: A · 26: A,C,D · 27: C · 28: B,C · 29: A,B,D · 30: C
- Tabla 3: 1: A,B · 2: C,D · 3: A,C,D · 4: B · 5: D · 6: C,D · 7: A · 8: A · 9: A,B,C · 10: A,B · 11: A,B,D · 12: A,B,C · 13: A,C,D · 14: A,C,D · 15: B,D · 16: C · 17: B · 18: A,C · 19: A,B,D · 20: A,C,D · 21: B,C,D · 22: B,D · 23: B,C · 24: A,B,C · 25: D · 26: A · 27: B · 28: B,C · 29: C,D · 30: B

##### 1-3 · 40 preguntas

- Tabla 1: 1: B · 2: A · 3: D · 4: A,B,C · 5: A,B · 6: B,C,D · 7: B,C · 8: A,C,D · 9: B,C,D · 10: B,C,D · 11: C,D · 12: A,C · 13: B · 14: D · 15: A,B · 16: C · 17: A,D · 18: A,B,D · 19: A · 20: A · 21: C · 22: A,B,C · 23: B · 24: B,C · 25: D · 26: B · 27: A · 28: A,D · 29: C · 30: B,C,D · 31: B,C,D · 32: A,C,D · 33: C,D · 34: B,D · 35: A,B,D · 36: A,C · 37: A,C · 38: A,D · 39: A,B,C · 40: A,B,D
- Tabla 2: 1: B · 2: D · 3: A,B · 4: A,D · 5: B,D · 6: A,B,C · 7: A,C,D · 8: B · 9: A,B,D · 10: C,D · 11: A,B,C · 12: A · 13: B,C,D · 14: A,B,C · 15: A,C · 16: A,C,D · 17: A,B,C · 18: A,C · 19: B · 20: A,B,D · 21: D · 22: B,D · 23: B · 24: C,D · 25: C · 26: B · 27: A,C,D · 28: A · 29: B,C · 30: A,B · 31: C · 32: D · 33: A,C,D · 34: A,B,C · 35: D · 36: C,D · 37: C,D · 38: B,C,D · 39: D · 40: B,C
- Tabla 3: 1: A,B,C · 2: A · 3: A,C · 4: B · 5: B,C,D · 6: A,C · 7: C,D · 8: A,B,D · 9: A,C · 10: A,B,D · 11: A,D · 12: D · 13: D · 14: B,D · 15: B · 16: B,C · 17: A · 18: A,C,D · 19: C · 20: A,B · 21: B,C,D · 22: C · 23: D · 24: A,B · 25: A,B,D · 26: B · 27: A,B,C · 28: A,C,D · 29: D · 30: B,C · 31: A,D · 32: A,C,D · 33: C · 34: A,D · 35: A,B,D · 36: A,C,D · 37: A,B,C · 38: C,D · 39: C · 40: C

---

## Anexo: `esquema.md`

### Esquema del JSON

Un test es un archivo `test-<tema>.json` con dos claves: `meta` y `preguntas`. `scripts/validar.py` comprueba todo lo que aparece aquí. Lo marcado como error impide generar el HTML.

#### meta

| Clave | Tipo | Obligatoria | Valores |
|---|---|---|---|
| `titulo` | texto | sí | Título del test |
| `asignatura` | texto | sí | Nombre de la asignatura ("Biología") |
| `nivel` | texto | sí | `eso`, `bachillerato`, `universidad`, `oposiciones`, `profesional` |
| `penalizacion` | texto | sí | `ninguna`, `1/3` o `1/4` |
| `fuente` | texto | sí | Archivo o material del que salen las preguntas |
| `dificultad` | texto | no | `facil`, `media`, `dificil` o `progresiva`. Con `progresiva`, el HTML baraja solo dentro de cada nivel de dificultad para que el orden siga subiendo |
| `secciones` | lista de textos | no | Secciones del material. Si está, el validador avisa de las secciones sin preguntas |
| `correctas_por_pregunta` | texto | con `multirrespuesta` | Lo pedido: `"1-2"`, `"1-3"` o `"2-3"`. Nunca todas ni ninguna |
| `puntuacion_multirrespuesta` | texto | no | `todo_o_nada` (defecto) o `parcial`. Ver "Varias correctas" |
| `banco_palabras` | booleano | no | `true`: las preguntas de huecos muestran un banco con las respuestas y sus `distractores_banco`. Sin la clave, no hay banco |

#### preguntas[]

| Clave | Tipo | Tipos que la usan | Notas |
|---|---|---|---|
| `id` | texto | todos | Único: `p01`, `p02`… |
| `tipo` | texto | todos | `multiple` (una correcta), `multirrespuesta` (varias correctas), `vf`, `huecos` (un hueco), `huecos_texto` (párrafo de 3-6 huecos), `caso`, `respuesta_corta` |
| `nivel_cognitivo` | texto | todos | `recordar`, `comprender`, `distinguir`, `aplicar`, `detectar_error`, `ordenar` |
| `tecnica_distractor` | lista, texto o null | todos | Ver abajo |
| `enunciado` | texto | todos | En huecos, con exactamente un `___` |
| `contexto` | texto | `caso` (obligatorio), `multirrespuesta` y `respuesta_corta` (opcional) | La situación. Prohibido en los demás tipos |
| `opciones` | lista de 4 textos | `multiple`, `multirrespuesta`, `caso` | Sin repetidas y sin "todas/ninguna de las anteriores" |
| `correcta` | según tipo | todos | `multiple`/`caso`: índice 0-3. `multirrespuesta`: lista de índices distintos (entre 1 y 3, dentro de `correctas_por_pregunta`). `vf`: `true`/`false`. `huecos`: lista de respuestas aceptadas. `huecos_texto`: una lista de respuestas aceptadas por hueco, en orden. `respuesta_corta`: no lleva |
| `distractores_banco` | lista de 1-2 textos | `huecos`, `huecos_texto` | Obligatoria si `meta.banco_palabras` es `true`. Palabras del tema que no van en ningún hueco |
| `respuesta_modelo` | texto | `respuesta_corta` | 1-2 frases que contienen todos los puntos clave |
| `puntos_clave` | lista de 2-4 textos | `respuesta_corta` | Lo que tiene que aparecer en una buena respuesta, concreto. El alumno marca cuáles ha incluido |
| `explicacion` | texto | todos (opcional en `respuesta_corta`) | 1-2 frases: por qué la correcta lo es y por qué falla el distractor más tentador |
| `dificultad` | entero | todos | 1, 2 o 3 |
| `seccion` | texto | todos | Sección del material de la que sale. Si `meta.secciones` existe, tiene que coincidir con una de ellas |

##### tecnica_distractor

Dice con qué técnica se construyó cada opción falsa (catálogo en `variedad.md`).

- `multiple`, `multirrespuesta` y `caso`: lista de 4 elementos alineada con `opciones`, con `null` en la posición de cada correcta.
- `vf`: si el enunciado es falso, la técnica de la trampa que contiene (texto). Si es verdadero, `null`.
- `huecos`, `huecos_texto` y `respuesta_corta`: `null`.

Técnicas válidas: `concepto_vecino`, `inversion_causa_efecto`, `dato_parcial`, `generalizacion`, `error_calculo`, `cifra_cercana`, `orden_alterado`, `intercambio`, `funcion_opuesta`.

##### Huecos

La comparación del HTML no distingue tildes ni mayúsculas, e ignora la puntuación de los extremos. Hay que incluir todas las formas válidas: sinónimos aceptados por la fuente, cifra y número escrito, número romano y arábigo. Si la respuesta está a una letra de una forma aceptada (de 3 letras o más), el HTML dice "¿Quisiste decir…?" y lo cuenta como fallo: en un término técnico, una letra cambia el significado.

- `huecos_texto`: el enunciado es el párrafo, con 3-6 `___`. Cada hueco es un punto de la nota (la pregunta pesa tanto como huecos tiene); un hueco mal rellenado resta la penalización y uno vacío no.
- Banco de palabras: el HTML muestra la primera forma de cada respuesta y los `distractores_banco`, barajados. Si la respuesta lleva artículo para no delatar el género ("la fibrina"), el artículo va dentro del hueco y en el banco.
- `validar.py` avisa si un hueco es una palabra trivial, si la respuesta ya está escrita en el texto o si, con banco, va justo detrás de un artículo.

##### Respuesta corta

El HTML no puede corregir texto libre, así que el alumno se autoevalúa: escribe, pulsa "Ver respuesta", ve la respuesta modelo y marca los puntos clave que ha incluido. La nota de la pregunta es la proporción marcada, sin penalización. Las exportaciones del resultado copian su respuesta tal cual en una sección aparte para que un tutor la corrija. `validar.py` exige respuesta modelo y 2-4 puntos clave contenidos en ella (error) y avisa de los genéricos ("lo explica con claridad").

##### Varias correctas

- El enunciado nunca dice cuántas correctas tiene esa pregunta ("señala las dos…" es error) ni lo delata con el número gramatical. El HTML y las exportaciones añaden el rango de `meta`: "Marca 1 o 2 respuestas: puede haber una o dos correctas".
- Puntuación por pregunta (k = nº de correctas de esa pregunta):
  - `todo_o_nada`: 1 punto solo si se marcan exactamente las correctas. Si no, es un fallo y resta la penalización de `meta`.
  - `parcial`: +1/k por cada correcta marcada y −1/k por cada incorrecta marcada, con mínimo 0. Ya penaliza por sí misma, así que no se le aplica la penalización de `meta`. Entre 0 y 1 cuenta como "Parcial".
  - Sin nada marcado, en blanco.
- `validar.py` trata como ERROR el reparto que se aprueba sin leer (umbrales en `variedad.md`), y `generar_html.py` no genera el HTML.
- Exportación: GIFT con casillas y pesos ±100/k % (Moodle no tiene "todo o nada" en GIFT: se avisa). Kahoot las omite: allí basta con elegir una de las correctas. Anki, Quizlet y Word dan todas las correctas.

#### Un ejemplo de cada tipo

Contenido genérico, solo para mostrar la forma.

```json
{
  "meta": {
    "titulo": "El ciclo del agua",
    "asignatura": "Ciencias naturales",
    "nivel": "eso",
    "penalizacion": "ninguna",
    "dificultad": "progresiva",
    "fuente": "tema-5-ciclo-agua.pdf",
    "secciones": ["Evaporación y condensación", "Precipitación", "Agua en el suelo"]
  },
  "preguntas": [
    {
      "id": "p01",
      "tipo": "multiple",
      "nivel_cognitivo": "recordar",
      "tecnica_distractor": ["inversion_causa_efecto", null, "concepto_vecino", "dato_parcial"],
      "enunciado": "¿Cómo se llama el paso del agua de líquido a vapor?",
      "opciones": ["Condensación", "Evaporación", "Precipitación", "Sublimación"],
      "correcta": 1,
      "explicacion": "Pasar de líquido a vapor es evaporarse. La condensación es justo el camino contrario.",
      "dificultad": 1,
      "seccion": "Evaporación y condensación"
    },
    {
      "id": "p02",
      "tipo": "vf",
      "nivel_cognitivo": "detectar_error",
      "tecnica_distractor": "concepto_vecino",
      "enunciado": "La precipitación devuelve el agua del suelo a la atmósfera en forma de vapor.",
      "correcta": false,
      "explicacion": "Falso: eso describe la evaporación. La precipitación hace el viaje inverso, de las nubes al suelo.",
      "dificultad": 2,
      "seccion": "Precipitación"
    },
    {
      "id": "p03",
      "tipo": "huecos",
      "nivel_cognitivo": "ordenar",
      "tecnica_distractor": null,
      "enunciado": "Tras evaporarse y condensarse, el agua vuelve a la superficie mediante la ___.",
      "correcta": ["precipitación", "lluvia"],
      "explicacion": "Cierra el ciclo: evaporación, condensación y, por último, precipitación.",
      "dificultad": 2,
      "seccion": "Precipitación"
    },
    {
      "id": "p04",
      "tipo": "caso",
      "nivel_cognitivo": "aplicar",
      "tecnica_distractor": [null, "generalizacion", "orden_alterado", "concepto_vecino"],
      "contexto": "En un día caluroso, un vaso con hielo se moja por fuera aunque no gotea.",
      "enunciado": "¿De dónde sale esa agua?",
      "opciones": [
        "Del aire, cuyo vapor se condensa al enfriarse",
        "Del hielo, que atraviesa el cristal al fundirse",
        "Del interior, que se evapora y vuelve a caer",
        "Del cristal, que suda cuando cambia de temperatura"
      ],
      "correcta": 0,
      "explicacion": "El aire húmedo toca el cristal frío y su vapor se condensa. El hielo no puede atravesar el vidrio.",
      "dificultad": 3,
      "seccion": "Evaporación y condensación"
    },
    {
      "id": "p05",
      "tipo": "multirrespuesta",
      "nivel_cognitivo": "distinguir",
      "tecnica_distractor": [null, "concepto_vecino", null, "inversion_causa_efecto"],
      "enunciado": "¿Qué procesos devuelven agua a la atmósfera?",
      "opciones": ["Evaporación", "Precipitación", "Transpiración de las plantas", "Condensación en las nubes"],
      "correcta": [0, 2],
      "explicacion": "Evaporarse y transpirar pasan agua líquida a vapor. La condensación hace lo contrario: el vapor ya está arriba y vuelve a líquido.",
      "dificultad": 2,
      "seccion": "Evaporación y condensación"
    }
  ]
}
```

Esa última pregunta necesita en `meta` `"correctas_por_pregunta": "1-2"` (y, si se quiere, `"puntuacion_multirrespuesta": "parcial"`).

Un texto con varios huecos (con `"banco_palabras": true` en `meta`) y una respuesta corta:

```json
{
  "id": "p06",
  "tipo": "huecos_texto",
  "nivel_cognitivo": "ordenar",
  "tecnica_distractor": null,
  "enunciado": "El sol calienta el agua del mar, que pasa a vapor por ___. Al subir se enfría y forma nubes por ___, y vuelve al suelo en forma de ___.",
  "correcta": [["evaporación"], ["condensación"], ["precipitación", "lluvia"]],
  "distractores_banco": ["sublimación"],
  "explicacion": "Primero el agua pasa a vapor, luego el vapor vuelve a gotas en las nubes y, por último, cae.",
  "dificultad": 2,
  "seccion": "Precipitación"
},
{
  "id": "p07",
  "tipo": "respuesta_corta",
  "nivel_cognitivo": "comprender",
  "tecnica_distractor": null,
  "enunciado": "¿Por qué se moja por fuera un vaso con hielo en un día caluroso?",
  "respuesta_modelo": "Porque el vapor de agua del aire se enfría al tocar el cristal frío y se condensa en gotas; el agua no sale del vaso.",
  "puntos_clave": ["El vapor de agua del aire se enfría al tocar el cristal", "Se condensa en gotas", "El agua no sale del vaso"],
  "dificultad": 2,
  "seccion": "Evaporación y condensación"
}
```

---

## Anexo: `reglas-preguntas.md`

### Reglas para escribir preguntas

Un test sirve para aprender si cada fallo enseña algo. Para eso, la pregunta tiene que medir el concepto y no la habilidad de adivinar. Las opciones falsas tienen que ser errores que un alumno cometería de verdad.

#### Enunciados

- **Una sola idea por pregunta.** Si para responder hay que saber dos cosas, el fallo no dice cuál de las dos falta.
- **La pregunta se entiende sin leer las opciones.** Tapando las opciones, alguien que se sabe el tema debería poder decir la respuesta.
- **Lo importante, no lo anecdótico.** Se pregunta lo que el material trata como central: definiciones, causas, diferencias, pasos, cifras evaluables. Nada de detalles de relleno ("¿en qué párrafo…?").
- **Sin pistas de forma.** El enunciado no termina en "un"/"una"/"el"/"la" si solo una opción concuerda con el artículo. Sin palabras del enunciado que solo se repitan en la correcta.
- **Negativas solo cuando aporten.** Máximo el 10 % del test, con "NO" en mayúsculas. Una negativa sirve para comprobar que el alumno descarta bien, no para despistar.
- **Casos prácticos cortos.** Dos o tres frases con los datos justos para decidir. Si el caso trae datos que no se usan, es para entrenar a descartar, y la explicación lo dice.
- **Oposiciones y normativa:** se pregunta por la literalidad (plazos, cifras, órganos, número de artículo). Los distractores cambian una sola pieza de la norma: el plazo, el órgano o el requisito.

#### Distractores

Cada opción falsa tiene que responder a la pregunta "¿qué error concreto me haría elegir esto?". Si no hay respuesta, la opción es relleno y se cambia.

- **Del mismo tipo que la correcta.** Si la correcta es una cifra, las cuatro son cifras. Si es una consecuencia, las cuatro son consecuencias.
- **Longitud parecida.** Ninguna opción mide más del doble que otra, y la correcta no es la más larga en más del 30 % de las preguntas. Si la correcta necesita un matiz, los distractores también llevan el suyo.
- **Técnicas variadas.** Confundir con un concepto vecino, invertir causa y efecto, dato parcialmente cierto, generalizar de más, error de cálculo típico, cifra cercana, orden alterado, intercambio de atributos, función opuesta. Catálogo con ejemplos en `variedad.md`.
- **Prohibido** "todas las anteriores", "ninguna de las anteriores", "ambas son correctas" y equivalentes. Una opción así no mide nada concreto, y el validador la trata como error.
- **Nada inventado.** Los distractores pueden ser falsos para la pregunta, pero los conceptos que nombran salen del material: un concepto vecino real del tema, no un término que no aparece en él.
- **Absolutos repartidos.** "Siempre", "nunca", "todos" y "ninguno" no pueden aparecer solo en los distractores. Si la correcta es una afirmación matizada y las falsas son absolutas, el alumno acierta sin saber.

#### Explicaciones

- Una o dos frases. La primera dice por qué la correcta lo es. La segunda, por qué falla el distractor más tentador, nombrándolo.
- Cada explicación empieza distinto. Prohibidos los arranques fijos ("Esto es así porque…", "La respuesta correcta es…"). El validador avisa si más de dos explicaciones empiezan con las mismas tres palabras.
- Tono de compañero que explica bien: frases cortas, sin muletillas, sin emojis y sin cierres del tipo "¡Sigue así!". Lista completa en `tono.md`.
- La sección de origen va en `seccion`, no dentro de la explicación.

#### Errores típicos de los tests generados por IA

| Error | Cómo se nota | Arreglo |
|---|---|---|
| Correcta más larga | La opción con más matices es casi siempre la buena | Igualar longitudes; dar matices también a los distractores |
| Opciones absurdas | Un distractor que nadie elegiría ("La fotosíntesis" en una pregunta de derecho) | Sustituirlo por un error real del tema |
| Pistas gramaticales | "Es una…" y solo una opción es femenina | Enunciado que no condicione el género ni el número |
| Preguntas triviales | Se responde con sentido común o copiando una palabra del enunciado | Preguntar por la relación o la diferencia, no por la palabra |
| Molde | Todas empiezan por "¿Cuál es…?" y tienen la misma forma | Rotar formas de enunciado (`variedad.md`) |
| Correcta siempre en B o C | La posición se repite | Repartir A-D; el validador lo mide |
| Explicaciones idénticas | "Esto es así porque…" en todas | Empezar cada una por lo que la hace única |
| Una pregunta responde otra | El enunciado de la 8 contiene la respuesta de la 3 | Leer el test seguido antes de entregarlo |

#### Pares de ejemplo (mala → buena)

Contenido genérico, solo para mostrar la técnica.

##### 1. La correcta se delata por la longitud y el artículo

**Mala:**
> El orgánulo donde se produce la mayor parte del ATP de la célula es una…
> A) ribosoma · B) mitocondria, que realiza la respiración celular aerobia · C) núcleo · D) aparato de Golgi

**Buena:**
> ¿En qué orgánulo se produce la mayor parte del ATP de la célula?
> A) En el ribosoma · B) En la mitocondria · C) En el cloroplasto · D) En el núcleo

Qué cambia: el enunciado ya no condiciona el género y las cuatro opciones miden lo mismo. El cloroplasto sustituye al aparato de Golgi porque es el error real: también produce ATP, pero en las células vegetales y para la fotosíntesis.

##### 2. Distractores de relleno

**Mala:**
> ¿Qué provoca la subida de los tipos de interés?
> A) Abarata los créditos · B) Encarece los créditos · C) Aumenta la población · D) Cambia el clima

**Buena:**
> Si el banco central sube los tipos de interés, ¿qué es lo más probable a corto plazo?
> A) Que los créditos se abaraten y suba el consumo · B) Que los créditos se encarezcan y baje el consumo · C) Que suba la inflación porque hay más dinero en circulación · D) Que bajen los precios de inmediato en todos los sectores

Qué cambia: C invierte causa y efecto, A es la confusión de sentido y D generaliza de más. Cada distractor es un error de alumno; en la versión mala, C y D no los elegiría nadie.

##### 3. Se responde copiando una palabra

**Mala:**
> ¿Cómo se llama el proceso por el que las plantas fabrican materia orgánica a partir de la luz?
> A) Respiración · B) Fotosíntesis, proceso que usa la luz · C) Transpiración · D) Fermentación

**Buena:**
> Una planta pasa una semana en total oscuridad con agua y CO₂ de sobra. ¿Qué proceso deja de hacer?
> A) La respiración celular · B) La fotosíntesis · C) La transpiración · D) La absorción de agua

Qué cambia: en la mala, "luz" aparece en el enunciado y solo en la correcta. La buena obliga a aplicar el concepto a un caso, y la respiración es un distractor tentador porque también intercambia gases.

---

## Anexo: `tono.md`

### Tono de enunciados y explicaciones

La referencia es el compañero que te pregunta el tema la víspera del examen y te corrige al momento. Va al grano, usa frases cortas y dice en qué te has equivocado. No adorna ni anima.

#### Muletillas prohibidas

Si aparece alguna, se reescribe la frase entera; no basta con cambiar el conector por un sinónimo.

##### En las explicaciones

- "Esto es así porque…", "La respuesta correcta es… porque…", "La opción correcta es…" como arranque fijo
- "Es importante destacar / señalar / recordar que…"
- "Cabe mencionar / destacar que…"
- "Es fundamental / crucial / esencial comprender…"
- "Juega / desempeña un papel fundamental / crucial / clave"
- "No solo… sino también…" como fórmula repetida
- "En resumen…", "En definitiva…", "En conclusión…"
- "Sin lugar a dudas…", "Dicho esto…"
- Cierres de ánimo: "¡Sigue así!", "¡Muy bien!", "¡No te preocupes!", "¡Ánimo!"
- Inglés: "It's important to note…", "Plays a crucial role", "In summary", "Great job!"

##### En los enunciados

- "¿Cuál de las siguientes afirmaciones es correcta?" como forma por defecto. Se pregunta por el concepto, no por "las afirmaciones".
- "Según el texto…" / "De acuerdo con lo estudiado…" en todas las preguntas. Solo cuando la respuesta dependa de la fuente concreta.
- "Señale la opción correcta", "Indique cuál…": fórmula de examen antiguo que no aporta nada.
- Preguntas que empiezan por un rodeo ("En el contexto de la hemostasia, en relación con…"). La pregunta empieza por lo que se pregunta.

#### Patrones

- Emojis, en cualquier sitio.
- Tríadas de adjetivos por inercia: "claro, conciso y eficaz".
- Guiones largos (—) para meter incisos en cada frase.
- Negrita dentro de los enunciados para señalar la clave. Solo se permite "NO" en mayúsculas en las negativas.
- Explicaciones con la misma longitud y el mismo ritmo, una detrás de otra.

#### Pares de ejemplo (mismo contenido)

**Explicación robótica:**
> La respuesta correcta es la B. Es importante destacar que la mitocondria desempeña un papel fundamental en la producción de energía celular. ¡Sigue así!

**Explicación humana:**
> La mitocondria fabrica casi todo el ATP. El cloroplasto también produce ATP, pero solo en células vegetales y para la fotosíntesis: por eso tienta.

Qué cambia: empieza por el dato y nombra el distractor tentador diciendo por qué engaña. Sin "papel fundamental" y sin ánimo final.

**Enunciado robótico:**
> En relación con los orgánulos celulares estudiados, señale cuál de las siguientes afirmaciones es correcta respecto a la producción de ATP.

**Enunciado humano:**
> ¿En qué orgánulo se produce la mayor parte del ATP de la célula?

Qué cambia: va directo a lo que se pregunta.

---

## Anexo: `variedad.md`

### Variedad: cómo evitar el test en molde

Un test en el que todas las preguntas tienen la misma forma se responde por reconocimiento de patrones, no por conocimiento. Este archivo da el repertorio para variar y los límites que mide `scripts/validar.py`.

#### Límites que mide el validador

| Qué | Límite | Categoría en el informe |
|---|---|---|
| Enunciados con las mismas 3 primeras palabras | máx. 2 | `inicio_enunciado` |
| Similitud de palabras entre dos enunciados (Jaccard) | ≤ 0,6 | `similitud` |
| Correcta más larga que todas las demás | ≤ 30 % de las preguntas | `longitud_correcta` |
| Opción más larga / más corta en una pregunta | ≤ 2 | `longitud_opciones` |
| Correcta en una misma letra | ≤ 35 % (o ⌈n/4⌉ si hay pocas) | `posicion` |
| Racha de correctas en la misma letra | máx. 2 seguidas | `posicion` |
| Todas las letras con la misma frecuencia (≥ 8 preguntas de opciones) | prohibido | `posicion` |
| Verdaderas en V/F | 40-60 % | `vf_equilibrio` |
| Un mismo nivel cognitivo | ≤ 40 % | `nivel_cognitivo` |
| Una misma técnica de distractor | ≤ 40 % de los distractores | `tecnica_distractor` |
| Preguntas negativas | ≤ 10 %, con "NO" en mayúsculas | `negativas` |
| "siempre/nunca/todos/ninguno" solo en distractores | 0 | `absolutas` |
| Palabra del enunciado que solo aparece en la correcta | 0 | `literal` |
| Enunciado que termina en artículo | 0 | `pista_gramatical` |
| Explicaciones con las mismas 3 primeras palabras | máx. 2 | `explicaciones` |
| Secciones de `meta.secciones` sin preguntas | 0 | `secciones` |
| Varias correctas: siempre letras seguidas, o siempre empezando por la A | prohibido | `multirrespuesta` |
| Varias correctas: nota marcando siempre la combinación más frecuente, o "solo A" | ≤ 5/10 | `estrategia_ciega` |
| Varias correctas: nº de correctas adivinado por la gramática del enunciado (dos partes o plural → 2; singular → 1) | ≤ 70 %, y solo si supera a marcar siempre el número más frecuente | `multirrespuesta` |
| Hueco con una palabra trivial (artículo, preposición, "es", "muy"…) | 0 | `huecos` |
| Respuesta del hueco ya escrita en el enunciado | 0 | `huecos` |
| Con banco de palabras, artículo justo delante del hueco | 0 | `huecos` |
| Punto clave genérico en respuesta corta ("lo explica con claridad", "pone un ejemplo") | 0 | `respuesta_corta` |

Con varias correctas, además, estos tres son **ERROR** (no aviso) y bloquean el HTML:

| Qué | Límite |
|---|---|
| Nº de correctas | Cada valor permitido entre 0,7/m y 1,3/m de las preguntas (m = valores posibles). Con "1-2": 35-65 % con 1 correcta. Con pocas preguntas se redondea a favor |
| Cada letra correcta (≥ 12 preguntas) | En el 20-45 % de las preguntas con "1-2" (con "1-3", 26,7-60 %: los límites crecen con la media de correctas) |
| Cada letra correcta (8-11 preguntas) | En el 15-60 % de las preguntas |
| Una misma combinación (A+B, C…) | ≤ 30 % (mín. 2 preguntas) |

Las demás reglas también valen para este tipo. En longitud, cuenta como "la correcta es la más larga" que todas las correctas sean más largas que todas las incorrectas. Las palabras absolutas y las del enunciado se miran en las incorrectas frente a las correctas.

La puntuación "Variedad: X/10" es la proporción de categorías sin avisos. Se entrega con 10/10: los avisos no se ignoran.

#### Formas de enunciado

Rotar entre estas formas. Ninguna debería ocupar más de un tercio del test.

| Forma | Ejemplo genérico |
|---|---|
| Pregunta directa | ¿Qué órgano produce la bilis? |
| Afirmación incompleta | Cuando la demanda supera a la oferta, el precio tiende a… |
| Situación | Una técnica de laboratorio observa que la muestra se vuelve turbia al enfriarse. ¿Qué ha pasado? |
| Negativa (máx. 10 %) | ¿Cuál de estos factores NO influye en la velocidad de reacción? |
| Comparación | ¿Qué diferencia a un virus de una bacteria? |
| Causa-efecto | ¿Por qué el hielo flota en el agua líquida? |
| Consecuencia | Si se elimina el depredador de un ecosistema, ¿qué es lo más probable a corto plazo? |
| Orden | ¿En qué orden se suceden las fases de la mitosis? |
| Detectar el error | Un compañero resume así el proceso. ¿En qué paso se equivoca? |
| Dato literal (oposiciones) | ¿Qué plazo fija el art. 21 para resolver el procedimiento? |

Variar también la forma de las opciones entre preguntas: términos sueltos, cifras, frases cortas, consecuencias, secuencias con flechas, pares "X; Y".

#### Técnicas de distractor

| Técnica (`tecnica_distractor`) | Qué error imita | Ejemplo genérico (correcta → distractor) |
|---|---|---|
| `concepto_vecino` | Confundir con un concepto cercano del mismo tema | mitocondria → cloroplasto |
| `inversion_causa_efecto` | Poner el efecto como causa, o el proceso al revés | "la condensación forma nubes" → "las nubes provocan la condensación" |
| `dato_parcial` | Algo cierto que no responde a la pregunta | "porque no tienen núcleo" (cierto, pero no es la razón) |
| `generalizacion` | Extender a todos los casos lo que vale para algunos | "algunos metales" → "todos los metales" |
| `error_calculo` | El resultado de un fallo típico en la operación | olvidar dividir entre 2, sumar en vez de restar |
| `cifra_cercana` | Un número parecido al correcto | 21 días → 30 días; factor XIII → factor XII |
| `orden_alterado` | Los pasos correctos en otro orden | A → B → C → D frente a A → C → B → D |
| `intercambio` | Los atributos de dos conceptos cambiados entre sí | "X hace P e Y hace Q" → "X hace Q e Y hace P" |
| `funcion_opuesta` | Lo que hace justo lo contrario | un activador en lugar de un inhibidor |

En las preguntas de orden es normal que los tres distractores sean `orden_alterado`. El resto del test compensa.

#### Solo huecos y respuesta corta

Un test solo de huecos tiende al molde: todas las frases con la misma forma y todas de "recordar". Variar el nivel cognitivo también aquí: huecos que piden la consecuencia ("por eso la sangre ___"), el paso siguiente de una secuencia o el término que distingue dos conceptos. Alternar huecos sueltos y textos con varios huecos, y no poner siempre el hueco al final de la frase.

En respuesta corta, rotar lo que se pide: explicar un porqué, comparar dos conceptos, aplicar a un caso, ordenar un proceso, corregir una afirmación errónea.

#### Varias correctas: planificar el reparto

Igual que la posición de la correcta, el reparto se decide en el plan, no al redactar. Con 12 preguntas y "1-2", por ejemplo: 5 con una correcta y 7 con dos; las de dos, en combinaciones distintas (A+C, B+D, C+D, A+D…), no siempre seguidas ni empezando por la A. El informe de `validar.py` muestra el reparto y la nota que sacaría quien marcase siempre lo mismo.

El enunciado tampoco puede delatar cuántas hay. Si las de dos correctas se piden con dos partes ("¿Qué dos estrategias…?", "Biosíntesis y función de…", "¿Cómo se obtiene y se interconvierte…?") y las de una en singular ("¿Qué enzima…?"), el alumno acierta cuántas marcar sin saber el tema.

| En molde | Neutro |
|---|---|
| ¿Qué dos estrategias regulan la glucólisis? | Sobre la regulación de la glucólisis: |
| Biosíntesis y función del colesterol: | Respecto al colesterol, señala lo que es cierto. |
| ¿Qué enzima limita la velocidad del ciclo de Krebs? | ¿Qué controla la velocidad del ciclo de Krebs? |

Nunca "dos", "ambas" ni una enumeración "X y Y" que encaje justo con dos correctas. Si un enunciado en plural o en dos partes es lo natural, que a veces tenga 1 correcta; y uno en singular, a veces 2.

#### Niveles cognitivos

Repartir las preguntas entre los seis niveles. Ninguno pasa del 40 %. Si hay que elegir, quitar preguntas de "recordar".

| Nivel (`nivel_cognitivo`) | Verbos asociados | Qué comprueba |
|---|---|---|
| `recordar` | nombrar, identificar, citar | Que el dato está en la memoria |
| `comprender` | explicar, justificar, interpretar | Que se sabe por qué |
| `distinguir` | diferenciar, comparar, clasificar | Que no se mezclan conceptos parecidos |
| `aplicar` | resolver, predecir, diagnosticar | Que se usa el concepto en un caso nuevo |
| `detectar_error` | corregir, revisar, encontrar el fallo | Que se reconoce una versión incorrecta |
| `ordenar` | secuenciar, relacionar, encadenar | Que se conoce el orden o la relación entre piezas |

#### Antes y después: cinco preguntas en molde

Contenido genérico (fotosíntesis), solo para mostrar el cambio.

##### En molde

1. ¿Cuál es el orgánulo donde ocurre la fotosíntesis? A) **El cloroplasto, orgánulo de la fotosíntesis** · B) Núcleo · C) Ribosoma · D) Vacuola
2. ¿Cuál es el gas que se libera en la fotosíntesis? A) **El oxígeno, que se libera a la atmósfera** · B) CO₂ · C) Nitrógeno · D) Metano
3. ¿Cuál es el pigmento que capta la luz? A) **La clorofila, pigmento verde que capta la luz** · B) Caroteno siempre · C) Melanina · D) Hemoglobina
4. ¿Cuál es la fuente de energía de la fotosíntesis? A) **La luz solar, fuente de energía** · B) El calor · C) El suelo · D) El agua
5. ¿Cuál es el producto principal de la fotosíntesis? A) **La glucosa, producto principal** · B) Proteínas · C) Grasas · D) Vitaminas

Fallos: las cinco empiezan por "¿Cuál es el/la…", la correcta siempre es la A y la más larga, y repite palabras del enunciado ("orgánulo", "libera", "capta la luz"). "Siempre" solo aparece en un distractor. Todas son de "recordar" y los distractores no corresponden a errores reales: nadie piensa que la fotosíntesis produzca metano.

##### Con variedad

1. **(situación, aplicar)** Una planta se deja una semana a oscuras con agua y CO₂ de sobra. ¿Qué deja de producir? A) Agua por transpiración · B) CO₂ por respiración · **C) Oxígeno por fotosíntesis** · D) Raíces nuevas
2. **(comparación, distinguir)** ¿Qué diferencia a la fase luminosa de la fase oscura? **A) La luminosa capta energía; la oscura fija el CO₂** · B) La luminosa fija el CO₂; la oscura capta energía · C) La luminosa ocurre de día; la oscura, solo de noche · D) La luminosa produce glucosa; la oscura, oxígeno
3. **(huecos, recordar)** El pigmento que capta la luz en los cloroplastos es la ___. → clorofila
4. **(causa-efecto, comprender)** ¿Por qué las hojas de muchas plantas se ven verdes? A) Porque absorben sobre todo la luz verde · **B) Porque la clorofila refleja la luz verde** · C) Porque la clorofila emite luz verde al trabajar · D) Porque las hojas contienen glucosa verde
5. **(V/F, detectar error)** "En la fotosíntesis la planta consume oxígeno y libera CO₂." → Falso (`inversion_causa_efecto`: es lo que ocurre en la respiración).

Qué cambia: cinco formas de enunciado y cinco niveles, con la correcta en posiciones distintas. Las opciones tienen longitudes parecidas y cada distractor corresponde a un error real. En la 2, B es un intercambio de atributos y C generaliza de más ("solo de noche"). En la 4, A es el error clásico de confundir absorber con reflejar.
