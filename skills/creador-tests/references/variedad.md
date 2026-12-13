# Variedad: cómo evitar el test en molde

Un test en el que todas las preguntas tienen la misma forma se responde por reconocimiento de patrones, no por conocimiento. Este archivo da el repertorio para variar y los límites que mide `scripts/validar.py`.

## Límites que mide el validador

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

## Formas de enunciado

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

## Técnicas de distractor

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

## Solo huecos y respuesta corta

Un test solo de huecos tiende al molde: todas las frases con la misma forma y todas de "recordar". Variar el nivel cognitivo también aquí: huecos que piden la consecuencia ("por eso la sangre ___"), el paso siguiente de una secuencia o el término que distingue dos conceptos. Alternar huecos sueltos y textos con varios huecos, y no poner siempre el hueco al final de la frase.

En respuesta corta, rotar lo que se pide: explicar un porqué, comparar dos conceptos, aplicar a un caso, ordenar un proceso, corregir una afirmación errónea.

## Varias correctas: planificar el reparto

Igual que la posición de la correcta, el reparto se decide en el plan, no al redactar. Con 12 preguntas y "1-2", por ejemplo: 5 con una correcta y 7 con dos; las de dos, en combinaciones distintas (A+C, B+D, C+D, A+D…), no siempre seguidas ni empezando por la A. El informe de `validar.py` muestra el reparto y la nota que sacaría quien marcase siempre lo mismo.

El enunciado tampoco puede delatar cuántas hay. Si las de dos correctas se piden con dos partes ("¿Qué dos estrategias…?", "Biosíntesis y función de…", "¿Cómo se obtiene y se interconvierte…?") y las de una en singular ("¿Qué enzima…?"), el alumno acierta cuántas marcar sin saber el tema.

| En molde | Neutro |
|---|---|
| ¿Qué dos estrategias regulan la glucólisis? | Sobre la regulación de la glucólisis: |
| Biosíntesis y función del colesterol: | Respecto al colesterol, señala lo que es cierto. |
| ¿Qué enzima limita la velocidad del ciclo de Krebs? | ¿Qué controla la velocidad del ciclo de Krebs? |

Nunca "dos", "ambas" ni una enumeración "X y Y" que encaje justo con dos correctas. Si un enunciado en plural o en dos partes es lo natural, que a veces tenga 1 correcta; y uno en singular, a veces 2.

## Niveles cognitivos

Repartir las preguntas entre los seis niveles. Ninguno pasa del 40 %. Si hay que elegir, quitar preguntas de "recordar".

| Nivel (`nivel_cognitivo`) | Verbos asociados | Qué comprueba |
|---|---|---|
| `recordar` | nombrar, identificar, citar | Que el dato está en la memoria |
| `comprender` | explicar, justificar, interpretar | Que se sabe por qué |
| `distinguir` | diferenciar, comparar, clasificar | Que no se mezclan conceptos parecidos |
| `aplicar` | resolver, predecir, diagnosticar | Que se usa el concepto en un caso nuevo |
| `detectar_error` | corregir, revisar, encontrar el fallo | Que se reconoce una versión incorrecta |
| `ordenar` | secuenciar, relacionar, encadenar | Que se conoce el orden o la relación entre piezas |

## Antes y después: cinco preguntas en molde

Contenido genérico (fotosíntesis), solo para mostrar el cambio.

### En molde

1. ¿Cuál es el orgánulo donde ocurre la fotosíntesis? A) **El cloroplasto, orgánulo de la fotosíntesis** · B) Núcleo · C) Ribosoma · D) Vacuola
2. ¿Cuál es el gas que se libera en la fotosíntesis? A) **El oxígeno, que se libera a la atmósfera** · B) CO₂ · C) Nitrógeno · D) Metano
3. ¿Cuál es el pigmento que capta la luz? A) **La clorofila, pigmento verde que capta la luz** · B) Caroteno siempre · C) Melanina · D) Hemoglobina
4. ¿Cuál es la fuente de energía de la fotosíntesis? A) **La luz solar, fuente de energía** · B) El calor · C) El suelo · D) El agua
5. ¿Cuál es el producto principal de la fotosíntesis? A) **La glucosa, producto principal** · B) Proteínas · C) Grasas · D) Vitaminas

Fallos: las cinco empiezan por "¿Cuál es el/la…", la correcta siempre es la A y la más larga, y repite palabras del enunciado ("orgánulo", "libera", "capta la luz"). "Siempre" solo aparece en un distractor. Todas son de "recordar" y los distractores no corresponden a errores reales: nadie piensa que la fotosíntesis produzca metano.

### Con variedad

1. **(situación, aplicar)** Una planta se deja una semana a oscuras con agua y CO₂ de sobra. ¿Qué deja de producir? A) Agua por transpiración · B) CO₂ por respiración · **C) Oxígeno por fotosíntesis** · D) Raíces nuevas
2. **(comparación, distinguir)** ¿Qué diferencia a la fase luminosa de la fase oscura? **A) La luminosa capta energía; la oscura fija el CO₂** · B) La luminosa fija el CO₂; la oscura capta energía · C) La luminosa ocurre de día; la oscura, solo de noche · D) La luminosa produce glucosa; la oscura, oxígeno
3. **(huecos, recordar)** El pigmento que capta la luz en los cloroplastos es la ___. → clorofila
4. **(causa-efecto, comprender)** ¿Por qué las hojas de muchas plantas se ven verdes? A) Porque absorben sobre todo la luz verde · **B) Porque la clorofila refleja la luz verde** · C) Porque la clorofila emite luz verde al trabajar · D) Porque las hojas contienen glucosa verde
5. **(V/F, detectar error)** "En la fotosíntesis la planta consume oxígeno y libera CO₂." → Falso (`inversion_causa_efecto`: es lo que ocurre en la respiración).

Qué cambia: cinco formas de enunciado y cinco niveles, con la correcta en posiciones distintas. Las opciones tienen longitudes parecidas y cada distractor corresponde a un error real. En la 2, B es un intercambio de atributos y C generaliza de más ("solo de noche"). En la 4, A es el error clásico de confundir absorber con reflejar.
