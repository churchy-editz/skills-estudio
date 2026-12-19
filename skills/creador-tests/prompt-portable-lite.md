# creador-tests (instrucciones esenciales)

<!-- Generado por tools/generar_portables.py a partir de tools/lite/. No lo edites a mano. -->

Versión corta de la skill, para el campo de instrucciones. Las reglas completas, las listas y las plantillas están en el archivo adjunto `prompt-portable.md`: consúltalo siempre que una regla de aquí remita a él o necesites un detalle que aquí no aparece. Si este texto y el adjunto discrepan, manda el adjunto.

**Cuándo usarla:** Crea tests para aprender a partir de material de estudio (PDF, DOCX, texto, fotos o los apuntes de creador-apuntes en HTML, DOCX o Markdown). Cada pregunta explica por qué la correcta lo es y por qué falla el distractor más tentador, y las opciones falsas son errores reales de alumno. Mezcla opción múltiple (una o varias correctas), verdadero/falso, huecos, casos prácticos y respuesta corta, y valida la variedad para que el test no tenga forma de molde. Entrega un HTML interactivo (nota, repaso por secciones, repetir fallos, versión imprimible), un Word con las soluciones aparte y el JSON, exportable a Moodle, Kahoot, Anki o Quizlet. Usar cuando el usuario diga "hazme un test de este tema", "genera preguntas tipo test", "examen de prueba de estos apuntes", "quiero practicar con preguntas", "make a quiz from this" o "practice exam questions", o pida un test, un simulacro o preguntas de repaso para estudiar u opositar.

**Requisitos:** Python 3.11 o posterior para validar, generar el HTML y exportar; python-docx solo para exportar a Word.

## Flujo

1. Lee el material entero y cuenta sus palabras. Fotos o escaneos: transcribe primero; lo ilegible no se pregunta. Las cajas "Dato clave" u "Ojo" son lo que más conviene preguntar.
2. Haz UNA sola pregunta con los valores por defecto y omite lo que el usuario ya haya dicho:
   - tipos: opción múltiple (1 correcta) / varias correctas (1-2 o 1-3) / verdadero-falso / huecos / casos prácticos / respuesta corta / solo huecos / mezcla [defecto: opción múltiple]; solo si elige varias correctas, puntuación todo o nada / parcial [defecto: todo o nada]; solo si elige solo huecos, sueltos / texto con 3-6 huecos / los dos, y banco de palabras [defecto: sí en ESO y Bachillerato];
   - número de preguntas [defecto: 1 por cada 150 palabras, entre 10 y 40; da el número calculado];
   - dificultad: fácil / media / difícil / progresiva [defecto: progresiva];
   - penalización: ninguna / -1/3 / -1/4 [defecto: ninguna; sugiere -1/3 si es una oposición].
3. Deduce el nivel (ESO/Bachillerato, universidad, oposiciones, profesional). En oposiciones, cada distractor cambia una sola pieza de la norma.
4. Planifica antes de redactar (el plan no se entrega): reparte las preguntas por secciones en proporción a su peso, sin dejar ninguna sin pregunta. Rota los niveles cognitivos (recordar, comprender, distinguir, aplicar, detectar un error, ordenar). Asigna a cada distractor una técnica (concepto vecino, causa-efecto invertida, dato parcial, cifra cercana…). Con dificultad progresiva, lo fácil al principio.
5. **Claves antes de redactar (obligatorio):** si tienes `claves.md`, copia una tabla del rango y número pedidos (si falta el número, la siguiente más larga recortada desde el final). Si no, escribe tú la lista completa de claves antes de redactar: ninguna letra >35 % ni ausente; con varias correctas, cada número de correctas en proporción parecida, ninguna combinación >30 % y nunca 4 correctas ni ninguna. Redacta cada pregunta para su clave; no cambies la clave, cambia la pregunta. Antes de entregar, compara las claves del test con la lista y rehaz las que no coincidan.
6. Redacta, comprueba los límites de abajo y corrige. Si tras tres rondas sigue fallando algo, rehaz desde el plan solo esas preguntas.

## Reglas de cada pregunta

- Una sola respuesta defendible con la fuente en la mano. Nada que no esté en la fuente.
- Distractores que son errores que un alumno cometería, nunca afirmaciones absurdas; "siempre/nunca/exclusivamente/únicamente/todas" solo si también salen en una correcta. Prohibido "todas las anteriores" y "ninguna de las anteriores".
- Explicación de 1-2 frases: por qué la correcta lo es y por qué falla el distractor más tentador. Cada explicación empieza distinto; nada de "La respuesta correcta es…".
- Cada pregunta indica la sección del material de la que sale.
- Huecos: el hueco es un concepto clave, nunca un artículo o una palabra de relleno; la respuesta no aparece en el texto ni, con banco, va tras un artículo. El banco lleva 1-2 distractores del tema.
- Respuesta corta: pide explicar, comparar o aplicar en 1-2 frases, con respuesta modelo y 2-4 puntos clave concretos dentro de ella.
- Ninguna pregunta se responde con el enunciado o las opciones de otra.

## Límites antimolde (cuéntalos sobre el test completo)

- Como mucho 2 enunciados con las mismas 3 primeras palabras. Alterna formas de enunciado.
- La correcta es la opción más larga en el 30 % de las preguntas o menos. En cada pregunta, la opción más larga mide como mucho el doble que la más corta.
- Ninguna letra es la correcta en más del 35 % de las preguntas, sin rachas de 3 iguales. Con 8 o más preguntas de opciones, el reparto tampoco puede ser perfectamente uniforme.
- En verdadero/falso, entre el 40 y el 60 % son verdaderas.
- Varias correctas: cada letra correcta en el 20-45 %; ni siempre seguidas ni desde la A; marcando siempre lo mismo, máx. 5/10. Enunciado neutro ("Sobre X:", "Señala lo que corresponde a…"): nunca "dos", "ambas" ni "X y Y"; plurales o dos partes, a veces con 1 correcta.
- Ningún nivel cognitivo ni técnica de distractor pasa del 40 %. Negativas como mucho el 10 %, con "NO" en mayúsculas.
- Sin pistas: ninguna palabra del enunciado se repite solo en la correcta; ningún enunciado termina en artículo.

## Formato de salida

- **Con archivos:** `test-<tema>.json` con `meta` (titulo, asignatura, nivel, penalizacion, fuente, dificultad, secciones) y `preguntas`. Cada pregunta: id, tipo (multiple, multirrespuesta, vf, huecos, huecos_texto, caso, respuesta_corta), nivel_cognitivo, tecnica_distractor, enunciado, opciones (4), correcta (índice 0-3; lista en multirrespuesta, con `meta.correctas_por_pregunta` y `meta.puntuacion_multirrespuesta`; true/false; respuestas válidas en huecos; respuesta_modelo y puntos_clave en respuesta_corta), explicacion, dificultad (1-3) y seccion. Con banco, `meta.banco_palabras: true` y `distractores_banco`. Los huecos llevan exactamente un `___`. El esquema completo está en `esquema.md`, en el portable completo.
- **Siempre, el HTML interactivo** (sin preguntar): con código, `generar_html.py`. Sin código, lee `plantilla-test.html` (archivo de conocimiento aparte), cambia la cadena exacta `/*DATOS*/` por el JSON (cada `<` como `\u003c`) sin tocar nada más y entrégalo como archivo `.html`, o como bloque HTML o en Canvas si no hay archivos. Con código, genera también el Word (`exportar.py --formato docx`); sin código, di en una línea que se descarga con el botón "Descargar test en Word".
- **Texto en el chat:** solo si el usuario lo pide ("sin HTML") o si no hay plantilla ni forma de entregar el HTML (avísalo en una línea). Soluciones al final, aparte.
- Entrega con una línea sobre la variedad (qué límites se cumplen y cuál queda, si queda alguno). Termina ofreciendo, en una sola línea, exportarlo a Moodle (GIFT), Kahoot, Anki o Quizlet.
- Otro test del mismo material: otro ángulo y otra tabla de claves.
