# Errores conceptuales frecuentes

Ideas equivocadas que aparecen una y otra vez, por área. Sirven para dos cosas:
- **Diseñar las preguntas de comprobación.** Una buena pregunta es la que solo se responde bien si no se tiene el error. Cada entrada trae una.
- **Reconocer el error en una respuesta.** Cuando la respuesta del usuario encaja con un «Error» de esta lista, se ataca esa idea concreta desde otro ángulo (`references/metodo.md`).

Formato (lo comprueba un test): cada área es un título `##` y cada error un `###` con tres líneas, **Error**, **Realidad** y **Pregunta que lo destapa**. Mínimo 10 por área.

## Bioquímica

### ΔG y velocidad de reacción
- **Error:** una reacción con ΔG muy negativo es rápida.
- **Realidad:** ΔG dice si la reacción es favorable y cuánta energía libre libera, no lo rápido que va. La velocidad depende de la energía de activación, y eso es lo que bajan las enzimas.
- **Pregunta que lo destapa:** la oxidación de la glucosa tiene un ΔG°' de unos −2870 kJ/mol. ¿Por qué el azúcar del azucarero no arde solo?

### La enzima y el equilibrio
- **Error:** una enzima desplaza el equilibrio hacia los productos.
- **Realidad:** baja la energía de activación de la reacción directa y de la inversa por igual. Se llega antes al equilibrio, pero la constante de equilibrio no cambia.
- **Pregunta que lo destapa:** una reacción tiene Keq = 0,1. Si añades su enzima, ¿cuánto producto habrá respecto al reactivo cuando se alcance el equilibrio?

### Km como medida directa de afinidad
- **Error:** Km es la afinidad de la enzima por el sustrato, sin más.
- **Realidad:** Km es la concentración de sustrato a la que v = Vmax/2. En el modelo de Michaelis-Menten, Km = (k₋₁ + kcat)/k₁, y solo se parece a la constante de disociación del complejo ES cuando kcat es mucho menor que k₋₁.
- **Pregunta que lo destapa:** dos enzimas se unen al sustrato con la misma constante de disociación, pero una cataliza cien veces más rápido. ¿Tendrán la misma Km?

### Km alta, afinidad alta
- **Error:** cuanto mayor es la Km, más afín es la enzima por su sustrato.
- **Realidad:** una Km alta significa que hace falta más sustrato para llegar a la mitad de la velocidad máxima. Cuando Km se aproxima a la constante de disociación, indica menor afinidad, no mayor.
- **Pregunta que lo destapa:** la hexoquinasa tiene una Km para la glucosa mucho menor que la glucoquinasa. ¿Cuál de las dos sigue trabajando cuando la glucosa en sangre está baja?

### Km depende de la cantidad de enzima
- **Error:** si se duplica la cantidad de enzima, se duplican Vmax y Km.
- **Realidad:** Vmax es proporcional a la enzima total, pero Km no depende de ella. La fracción de enzima ocupada solo depende de [S] frente a Km: v/Vmax = [S]/(Km + [S]).
- **Pregunta que lo destapa:** si duplicas la enzima, ¿a qué concentración de sustrato llegas a la mitad de la nueva Vmax?

### pH frente a pKa
- **Error:** el pKa de un grupo cambia cuando cambia el pH, o pH y pKa son lo mismo.
- **Realidad:** el pKa es una propiedad del grupo ácido en unas condiciones dadas; el pH es una propiedad de la disolución. Cuando el pH es igual al pKa, el grupo está protonado a la mitad.
- **Pregunta que lo destapa:** un grupo con pKa 4 está en una disolución a pH 7. ¿Predomina la forma protonada o la desprotonada, y en qué proporción aproximada?

### Un tampón amortigua a cualquier pH
- **Error:** un tampón resiste los cambios de pH igual de bien a cualquier pH.
- **Realidad:** amortigua mejor cerca de su pKa (más o menos una unidad), donde hay cantidades parecidas de ácido y de base conjugada.
- **Pregunta que lo destapa:** para un tampón a pH 7,4, ¿eliges fosfato (pKa₂ 7,2) o acetato (pKa 4,76)? ¿Por qué?

### La energía del ATP «está en el enlace»
- **Error:** el ATP guarda energía en el enlace fosfoanhídrido y la suelta al romperlo.
- **Realidad:** romper un enlace siempre cuesta energía. La hidrólisis del ATP tiene un ΔG negativo porque los productos (ADP y fosfato) son más estables que los reactivos: menos repulsión entre cargas, más estabilización por resonancia y mejor solvatación.
- **Pregunta que lo destapa:** romper un enlace ¿libera o consume energía? Entonces, ¿de dónde sale el ΔG negativo de la hidrólisis del ATP?

### ΔG°' positivo, reacción imposible
- **Error:** si ΔG°' es positivo, la reacción no puede ocurrir en la célula.
- **Realidad:** lo que decide es ΔG = ΔG°' + RT ln Q. Con las concentraciones reales de la célula, una reacción con ΔG°' positivo puede tener ΔG negativo, como la de la aldolasa en la glucólisis.
- **Pregunta que lo destapa:** la reacción de la aldolasa tiene un ΔG°' positivo y, aun así, la glucólisis avanza. ¿Cómo es posible?

### El inhibidor competitivo baja la Vmax
- **Error:** un inhibidor competitivo reduce la velocidad máxima.
- **Realidad:** compite por el centro activo, así que con suficiente sustrato se desplaza: Vmax no cambia y la Km aparente aumenta. La Vmax baja con un inhibidor no competitivo.
- **Pregunta que lo destapa:** con un inhibidor competitivo en el tubo, ¿qué pasa con la velocidad si añades muchísimo sustrato?

### Desnaturalizar rompe los enlaces peptídicos
- **Error:** al desnaturalizar una proteína se rompe su cadena de aminoácidos.
- **Realidad:** se pierden las estructuras secundaria, terciaria y cuaternaria, que dependen de enlaces débiles (y a veces de puentes disulfuro). La secuencia, la estructura primaria, sigue igual.
- **Pregunta que lo destapa:** después de cocer un huevo, ¿la ovoalbúmina tiene la misma secuencia de aminoácidos que antes?

### La glucólisis necesita oxígeno
- **Error:** la glucólisis es una ruta aerobia.
- **Realidad:** no usa oxígeno. Lo que depende del oxígeno es el destino del piruvato y la forma de regenerar el NAD⁺ que la glucólisis consume.
- **Pregunta que lo destapa:** en un músculo sin oxígeno y sin fermentación láctica, ¿qué se acabaría primero y pararía la glucólisis?

## Informática

### Un puntero es el dato
- **Error:** copiar un puntero copia el dato al que apunta.
- **Realidad:** un puntero guarda una dirección. Copiarlo da dos punteros a la misma zona de memoria; cambiar el dato a través de uno se ve desde el otro.
- **Pregunta que lo destapa:** en C, `int a = 5; int *p = &a; int *q = p; *q = 7;`. ¿Cuánto vale `a` al final?

### Paso por referencia en Python y Java
- **Error:** como Python pasa «por referencia», reasignar el parámetro dentro de la función cambia la variable de quien llama.
- **Realidad:** se pasa una copia de la referencia (paso por compartición). Si la función modifica el objeto, el cambio se ve fuera; si reasigna el nombre a otro objeto, no.
- **Pregunta que lo destapa:** ¿qué imprime `print(x)` después de llamar a `f(x)` con `x = [1]`, si `f` hace `lista = lista + [2]`? ¿Y si hace `lista.append(2)`?

### Asignar copia
- **Error:** `b = a` hace una copia de la lista `a`.
- **Realidad:** `b` pasa a ser otro nombre para el mismo objeto. Para copiar hay que pedirlo (`a.copy()`, `list(a)`, `copy.deepcopy`).
- **Pregunta que lo destapa:** `a = [1]; b = a; b.append(2); print(a)`. ¿Qué sale?

### La recursión es un bucle
- **Error:** una función recursiva es un bucle que se repite solo y no gasta memoria extra.
- **Realidad:** cada llamada abre un marco nuevo en la pila de llamadas, con sus propias variables, y lo mantiene hasta que vuelve. Sin un caso base alcanzable, la pila se desborda (en Python, `RecursionError`).
- **Pregunta que lo destapa:** cuando `factorial(4)` llega al caso base, ¿cuántas llamadas a `factorial` siguen abiertas a la vez?

### La llamada recursiva sustituye a la actual
- **Error:** al hacer la llamada recursiva, la llamada actual termina.
- **Realidad:** la llamada actual queda en espera y continúa justo después, cuando la recursiva devuelve su resultado. Por eso el código que va detrás de la llamada se ejecuta «a la vuelta», en orden inverso.
- **Pregunta que lo destapa:** si una función imprime `n` antes de llamarse con `n - 1` y otra vez después, ¿en qué orden salen los números para `n = 3`?

### O(n) siempre gana a O(n²)
- **Error:** un algoritmo O(n) es más rápido que uno O(n²) para cualquier tamaño de entrada.
- **Realidad:** la notación O describe cómo crece el coste cuando n es grande y omite las constantes. Para n pequeños, un algoritmo cuadrático con constante baja puede ganar; por eso las ordenaciones híbridas usan inserción en los tramos cortos.
- **Pregunta que lo destapa:** un algoritmo hace 1000·n operaciones y otro n². ¿Cuál termina antes con n = 100? ¿Y con n = 10 000?

### Dos bucles anidados son O(n²)
- **Error:** cualquier bucle dentro de otro es O(n²).
- **Realidad:** hay que contar cuántas veces se ejecuta el cuerpo interior en total. Si el exterior duplica `i` y el interior recorre `i` elementos, la suma es 1 + 2 + 4 + … < 2n, es decir, O(n).
- **Pregunta que lo destapa:** con `i = 1; while i < n: for j in range(i): …; i *= 2`, ¿cuántas veces se ejecuta el cuerpo interior para n = 16?

### La base del logaritmo cambia la complejidad
- **Error:** O(log₂ n) y O(log₁₀ n) son clases de complejidad distintas.
- **Realidad:** dos logaritmos de distinta base solo se diferencian en un factor constante (log₂ n = log₁₀ n / log₁₀ 2), así que son la misma clase.
- **Pregunta que lo destapa:** si un algoritmo divide el problema entre 3 en cada paso y otro entre 2, ¿tienen distinta complejidad asintótica?

### Igual contenido, mismo objeto
- **Error:** dos listas con los mismos elementos son el mismo objeto.
- **Realidad:** `==` compara el contenido y `is` compara si son el mismo objeto en memoria. Dos listas creadas por separado son iguales, pero no idénticas.
- **Pregunta que lo destapa:** `a = [1, 2]; b = [1, 2]`. ¿Qué dan `a == b` y `a is b`?

### range(n) llega a n
- **Error:** `range(n)` recorre de 1 a n, o de 0 a n incluido.
- **Realidad:** recorre de 0 a n − 1: n valores en total. Es la causa de muchos errores de «uno de más o de menos».
- **Pregunta que lo destapa:** ¿cuántas veces se ejecuta `for i in range(2, 10, 3)` y con qué valores?

### Una tabla hash es O(1) siempre
- **Error:** buscar en un diccionario o una tabla hash cuesta O(1) en cualquier caso.
- **Realidad:** O(1) es el coste medio con una buena función hash. Con muchas colisiones, el peor caso es O(n).
- **Pregunta que lo destapa:** si todas las claves de una tabla hash dieran el mismo valor hash, ¿cuánto costaría buscar una?

### Los decimales son exactos
- **Error:** `0.1 + 0.2 == 0.3` es verdadero.
- **Realidad:** los números en coma flotante (IEEE 754) se guardan en binario, y 0,1 no tiene representación exacta. Para comparar se usa una tolerancia, o `decimal` cuando se necesita exactitud.
- **Pregunta que lo destapa:** ¿por qué no conviene comparar dos `float` con `==` en un test?

## Matemáticas y estadística

### Correlación y causalidad
- **Error:** si dos variables están correlacionadas, una causa la otra.
- **Realidad:** la correlación puede deberse a una tercera variable, a la casualidad o a una causalidad en sentido contrario. Para hablar de causa hace falta un diseño que la ponga a prueba, como un experimento con asignación aleatoria.
- **Pregunta que lo destapa:** las ventas de helados y los ahogamientos suben a la vez. ¿Prohibir los helados reduciría los ahogamientos?

### Qué es el p-valor
- **Error:** p = 0,03 significa que hay un 3 % de probabilidad de que la hipótesis nula sea cierta.
- **Realidad:** es la probabilidad de obtener unos datos al menos tan extremos como los observados si la hipótesis nula fuera cierta. No es la probabilidad de la hipótesis.
- **Pregunta que lo destapa:** ¿cómo completarías la frase «p = 0,03 significa que, si ___ fuera cierta, la probabilidad de ___ sería del 3 %»?

### No significativo, no hay efecto
- **Error:** un resultado no significativo demuestra que no hay efecto.
- **Realidad:** indica que los datos no bastan para descartar la hipótesis nula. Con una muestra pequeña (poca potencia), un efecto real puede no salir significativo.
- **Pregunta que lo destapa:** un ensayo con 12 pacientes da p = 0,20. ¿Se puede concluir que el fármaco no funciona?

### El intervalo de confianza del 95 %
- **Error:** hay un 95 % de probabilidad de que el parámetro esté dentro de este intervalo concreto.
- **Realidad:** en la interpretación frecuentista, el 95 % se refiere al procedimiento: si se repitiera el muestreo muchas veces, el 95 % de los intervalos construidos contendría el parámetro.
- **Pregunta que lo destapa:** si repites el estudio 100 veces y calculas cada vez un intervalo del 95 %, ¿cuántos esperas que no contengan la media real?

### La media representa lo típico
- **Error:** la media siempre describe el valor típico de los datos.
- **Realidad:** con datos asimétricos o valores extremos, la media se desplaza hacia la cola y la mediana describe mejor el centro.
- **Pregunta que lo destapa:** en una empresa, nueve personas ganan 1500 € y el director 30 000 €. ¿Qué describe mejor el sueldo típico, la media o la mediana?

### La falacia del jugador
- **Error:** después de cinco caras seguidas, es más probable que salga cruz.
- **Realidad:** cada lanzamiento de una moneda equilibrada es independiente: la probabilidad sigue siendo 1/2.
- **Pregunta que lo destapa:** ¿cuál es la probabilidad de sacar cruz en el sexto lanzamiento si ya han salido cinco caras?

### Subir y bajar el mismo porcentaje
- **Error:** subir un 20 % y después bajar un 20 % deja el precio como estaba.
- **Realidad:** el segundo porcentaje se aplica sobre una base distinta: 100 · 1,2 · 0,8 = 96.
- **Pregunta que lo destapa:** un precio de 100 € sube un 20 % y luego baja un 20 %. ¿Cuánto cuesta al final?

### El cuadrado de una suma
- **Error:** (a + b)² = a² + b².
- **Realidad:** (a + b)² = a² + 2ab + b². El término cruzado desaparece solo si a o b valen 0.
- **Pregunta que lo destapa:** calcula (3 + 4)² de las dos maneras. ¿Coinciden?

### La derivada de un producto
- **Error:** la derivada de f·g es f'·g'.
- **Realidad:** (f·g)' = f'·g + f·g'.
- **Pregunta que lo destapa:** si derivas x·x con las dos reglas, ¿cuál coincide con la derivada de x², que ya conoces?

### Derivada cero, máximo o mínimo
- **Error:** si f'(a) = 0, en a hay un máximo o un mínimo.
- **Realidad:** f'(a) = 0 es necesario para un extremo en un punto interior derivable, pero no suficiente: f(x) = x³ tiene f'(0) = 0 y en 0 no hay ni máximo ni mínimo.
- **Pregunta que lo destapa:** ¿qué le pasa a x³ en x = 0? ¿Es un máximo, un mínimo u otra cosa?

### Confundir P(A|B) con P(B|A)
- **Error:** si una prueba detecta el 99 % de los enfermos, un positivo significa un 99 % de probabilidad de estar enfermo.
- **Realidad:** P(positivo | enfermo) no es P(enfermo | positivo). La segunda depende también de lo frecuente que sea la enfermedad y de los falsos positivos (teorema de Bayes).
- **Pregunta que lo destapa:** con una enfermedad que tiene 1 de cada 1000 personas y una prueba con un 5 % de falsos positivos, de cada 1000 positivos, ¿cuántos son enfermos de verdad, más o menos?

### R² alto, modelo correcto
- **Error:** si el R² es alto, el modelo lineal es el adecuado.
- **Realidad:** R² mide qué parte de la variabilidad explica el ajuste, pero datos claramente curvos pueden dar un R² alto. Hay que mirar los residuos.
- **Pregunta que lo destapa:** si los residuos de un ajuste forman una U, ¿es buena idea usar la recta aunque R² = 0,97?

## Física y química de bachillerato

### Si se mueve, hay una fuerza en ese sentido
- **Error:** un cuerpo en movimiento necesita una fuerza en el sentido del movimiento para seguir moviéndose.
- **Realidad:** sin fuerza neta, un cuerpo mantiene su velocidad (primera ley de Newton). La fuerza neta cambia la velocidad; no la mantiene.
- **Pregunta que lo destapa:** un disco de hockey se desliza sobre hielo sin rozamiento. ¿Qué fuerza horizontal actúa sobre él mientras avanza?

### Calor y temperatura
- **Error:** el calor y la temperatura son lo mismo, o un cuerpo «tiene» calor.
- **Realidad:** la temperatura mide la agitación media de las partículas; el calor es energía que se transfiere por una diferencia de temperatura. Un cuerpo tiene energía interna, no calor.
- **Pregunta que lo destapa:** una bañera de agua a 40 °C y una taza a 80 °C: ¿cuál tiene más temperatura y cuál puede ceder más energía al enfriarse a 20 °C?

### Qué es un mol
- **Error:** un mol es una masa, o un mol de cualquier sustancia pesa lo mismo.
- **Realidad:** un mol es una cantidad de partículas (6,022 · 10²³). Su masa depende de la sustancia: es la masa molar.
- **Pregunta que lo destapa:** ¿pesan lo mismo un mol de hidrógeno (H₂) y un mol de oxígeno (O₂)? ¿Tienen el mismo número de moléculas?

### Masa y peso
- **Error:** masa y peso son lo mismo, y en la Luna tienes menos masa.
- **Realidad:** la masa es la cantidad de materia y no cambia de un sitio a otro. El peso es la fuerza con que la gravedad atrae esa masa (P = m·g), y en la Luna es unas seis veces menor.
- **Pregunta que lo destapa:** un astronauta de 80 kg viaja a la Luna. ¿Cuál es su masa allí, y su peso aproximado en newtons?

### Los cuerpos pesados caen más rápido
- **Error:** un cuerpo más pesado cae más rápido que uno ligero.
- **Realidad:** sin rozamiento con el aire, todos caen con la misma aceleración, g. Lo que cambia la caída en el aire es el rozamiento, que afecta más a los cuerpos ligeros y con mucha superficie.
- **Pregunta que lo destapa:** en una cámara de vacío se sueltan a la vez una pluma y una moneda. ¿Cuál llega antes al suelo?

### Acción y reacción se anulan
- **Error:** la fuerza de acción y la de reacción se cancelan, así que nada debería moverse.
- **Realidad:** son iguales y opuestas, pero actúan sobre cuerpos distintos. Solo se suman fuerzas que actúan sobre el mismo cuerpo.
- **Pregunta que lo destapa:** si el caballo tira del carro y el carro tira del caballo con la misma fuerza, ¿por qué se mueven?

### La corriente se gasta en la bombilla
- **Error:** la corriente se consume en la bombilla, así que después de ella circula menos.
- **Realidad:** en un circuito en serie, la intensidad es la misma en todos los puntos. Lo que se transforma en la bombilla es energía, no carga.
- **Pregunta que lo destapa:** en un circuito con una pila y una bombilla, un amperímetro marca 0,2 A antes de la bombilla. ¿Qué marca justo después?

### El NaCl forma moléculas
- **Error:** el cloruro de sodio está formado por moléculas de NaCl.
- **Realidad:** es un compuesto iónico: una red cristalina de iones Na⁺ y Cl⁻. «NaCl» indica la proporción, 1:1, no una molécula.
- **Pregunta que lo destapa:** ¿por qué el NaCl sólido no conduce la electricidad y fundido sí?

### Gases con grados Celsius
- **Error:** en la ecuación de los gases ideales se puede usar la temperatura en grados Celsius.
- **Realidad:** hay que usar kelvin. Con °C, una temperatura de 0 daría volumen o presión cero, lo que no tiene sentido físico.
- **Pregunta que lo destapa:** un gas pasa de 10 °C a 20 °C a presión constante. ¿Se duplica su volumen?

### Al diluir cambian los moles
- **Error:** al añadir agua a una disolución, cambia la cantidad de soluto.
- **Realidad:** los moles de soluto se mantienen; cambia el volumen y, con él, la concentración (C₁·V₁ = C₂·V₂).
- **Pregunta que lo destapa:** diluyes 10 mL de HCl 1 M hasta 100 mL. ¿Cuántos moles de HCl había antes y cuántos hay después?

### El reactivo limitante es el de menor masa
- **Error:** el reactivo limitante es el que está en menor cantidad en gramos.
- **Realidad:** se decide con los moles y la estequiometría: es el que se acaba primero según la proporción de la reacción.
- **Pregunta que lo destapa:** en 2 H₂ + O₂ → 2 H₂O, con 4 g de H₂ y 16 g de O₂, ¿cuál se acaba primero?

### En el equilibrio la reacción se para
- **Error:** en el equilibrio químico la reacción se detiene y las concentraciones de reactivos y productos son iguales.
- **Realidad:** el equilibrio es dinámico: las reacciones directa e inversa siguen, a la misma velocidad. Las concentraciones se mantienen constantes, pero no tienen por qué ser iguales.
- **Pregunta que lo destapa:** si en un equilibrio añades un isótopo marcado de un reactivo, ¿aparecerá al cabo de un rato en los productos?

### Velocidad cero, aceleración cero
- **Error:** en el punto más alto de un lanzamiento vertical, la aceleración es cero porque la velocidad es cero.
- **Realidad:** la aceleración sigue siendo g, hacia abajo, durante toda la trayectoria. Si fuera cero en ese instante, la pelota se quedaría parada en el aire.
- **Pregunta que lo destapa:** en el punto más alto de su subida, ¿qué aceleración tiene una pelota lanzada hacia arriba, y en qué sentido?
