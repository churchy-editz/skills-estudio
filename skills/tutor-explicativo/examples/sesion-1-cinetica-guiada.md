# Sesión 1 · Bioquímica · Cinética enzimática (modo guiado)

Transcripción escrita para la skill. El usuario estudia 2.º de Bioquímica y trae sus apuntes del tema 4 (`material-tema4.md`). Se ve:
- el arranque con una sola pregunta;
- el mapa del tema;
- el ciclo de cada concepto;
- un malentendido sobre Km, detectado y explicado desde otro ángulo;
- una respuesta parcial que se completa;
- el cierre con la pregunta final.

Las líneas en cursiva entre corchetes son las órdenes que ejecuta el asistente; el usuario no las ve como mensajes. El progreso resultante está en `progreso-cinetica-enzimatica.json` y el resumen, en `resumen-cinetica-enzimatica.html`.

---

**Usuario:** Tengo examen de Bioquímica el jueves y no me entero de Michaelis-Menten. Te paso mis apuntes del tema 4.

**Asistente:** Antes de empezar: ¿qué sabes ya de cinética enzimática y para qué lo necesitas (examen, práctica, curiosidad)? Si no lo sabes, responde "nada" y empiezo desde la base.

**Usuario:** Sé que las enzimas aceleran reacciones y poco más. Es para el examen del jueves.

**Asistente:** Entonces vamos paso a paso, siguiendo el orden de tus apuntes.

Plan: (1) velocidad inicial → (2) saturación → (3) Vmax → (4) Km → (5) Km y afinidad → (6) inhibición competitiva. Para Km necesitas tener claras la saturación y la Vmax; la inhibición se apoya en Km.

*[`progreso.py crear progreso-cinetica-enzimatica.json --tema "Cinética enzimática (Michaelis-Menten)" --concepto "Velocidad inicial" --concepto "Saturación=Velocidad inicial" --concepto "Vmax=Saturación" --concepto "Km=Saturación,Vmax" --concepto "Km y afinidad=Km" --concepto "Inhibición competitiva=Km" --modo guiado --material "Apuntes del tema 4" --objetivo "el examen del jueves"`]*

**Velocidad inicial.** Es lo rápido que se forma producto justo al empezar la reacción (tus apuntes, 4.1).

En un tubo con enzima y sustrato, el producto aparece rápido al principio y cada vez más despacio. Pasan dos cosas a la vez: el sustrato se va gastando, y el producto acumulado puede volver a convertirse en sustrato o frenar a la enzima. Si mides tarde, mides una mezcla de todo eso.

Un ejemplo: pones 10 mM de sustrato. Al minuto 1 se han gastado 0,2 mM; a los 20 minutos, 6 mM. En el minuto 1, la enzima sigue trabajando prácticamente con los 10 mM que pusiste.

Pregunta: explícame con tus palabras por qué en todas las gráficas de tus apuntes la velocidad que se representa es v₀, y no la que mides a los 20 minutos.

*[`progreso.py estado … "Velocidad inicial" explicado`]*

**Usuario:** Porque al principio todavía no se ha gastado casi sustrato, así que sabes qué [S] tenía la enzima. A los 20 minutos ya no sabes cuánto queda.

**Asistente:** Eso es: v₀ es la única velocidad a la que puedes asignarle una [S] conocida, la que pusiste. Por eso cada punto de la curva es «una [S], una v₀».

*[`progreso.py estado … "Velocidad inicial" comprobado`]*

**Saturación.** Si sigues subiendo [S], v₀ deja de crecer porque la enzima ya no da más de sí (4.1).

La enzima trabaja uniéndose al sustrato y formando el complejo ES. Con poco sustrato, la mayoría de las moléculas de enzima están libres, esperando: si añades sustrato, se ocupan más y la velocidad sube casi en proporción. Con mucho sustrato, casi todas están ocupadas, y añadir más no tiene dónde unirse.

Una analogía: un aparcamiento con 100 plazas. Con 10 coches, que lleguen 10 más se nota mucho; con 98 ocupadas, que lleguen 50 más apenas cambia el número de coches aparcados. La analogía falla en algo: las plazas de la enzima se vacían y se vuelven a llenar continuamente.

Pregunta: con 50 mM de sustrato, la enzima va al 95 % de su velocidad máxima. ¿Qué esperas que pase con v₀ si pasas a 100 mM, y por qué?

*[`progreso.py estado … "Saturación" explicado`]*

**Usuario:** Que sube muy poco, porque casi todas las enzimas ya están ocupadas y solo queda un 5 % por llenar.

**Asistente:** Justo: por mucho sustrato que añadas, como mucho recuperas ese 5 %.

*[`progreso.py estado … "Saturación" comprobado`]*

**Vmax.** Es la velocidad cuando toda la enzima está en forma ES, el techo de la curva (4.2).

Tus apuntes dan Vmax = kcat · [E]total. kcat es cuántas moléculas de sustrato convierte cada molécula de enzima por segundo cuando está saturada. Por eso Vmax depende de dos cosas: de lo rápida que es cada enzima (kcat) y de cuántas hay ([E]total).

Pregunta: una enzima tiene kcat = 100 s⁻¹ y en el tubo hay 1 µM de enzima. ¿Cuánto vale Vmax, con sus unidades?

*[`progreso.py estado … "Vmax" explicado`]*

**Usuario:** 100 µM por segundo.

**Asistente:** Correcto: cada µM de enzima convierte 100 µM de sustrato por segundo.

*[`progreso.py estado … "Vmax" comprobado`]*

**Km.** Es la concentración de sustrato a la que la enzima va a la mitad de su Vmax (4.2).

Mira la ecuación de tus apuntes: v₀ = Vmax · [S] / (Km + [S]). Si pones [S] = Km, el cociente queda Km / (2 Km) = 1/2, así que v₀ = Vmax/2. Por eso Km se mide en mM o µM: es una concentración de sustrato.

En la gráfica, Km se encuentra así: trazas una línea horizontal a la altura de Vmax/2, bajas hasta el eje x desde donde corta la curva, y ese valor de [S] es Km. Una Km pequeña significa que la enzima llega a la mitad de su velocidad con muy poco sustrato.

Pregunta: si duplicas la cantidad de enzima del tubo, ¿qué les pasa a Vmax y a Km?

*[`progreso.py estado … "Km" explicado`]*

**Usuario:** Se duplican las dos. Con el doble de enzima necesitas el doble de sustrato para llenarla a la mitad.

**Asistente:** Con Vmax aciertas: tus apuntes dicen Vmax = kcat · [E]total, así que se duplica. Con Km no, y el razonamiento tiene un fallo concreto: estás tratando Km como si dependiera de cuánta enzima hay que «llenar».

Míralo con números. Una enzima con Km = 2 mM y Vmax = 10 µmol/min; al lado, el mismo tubo con el doble de enzima:

| [S] (mM) | v₀ con 1× enzima | v₀ con 2× enzima |
|---|---|---|
| 0,5 | 2 | 4 |
| 2 | 5 | 10 |
| 8 | 8 | 16 |
| 18 | 9 | 18 |

Toda la columna se duplica, también el techo: Vmax pasa de 10 a 20. Y la mitad de 20, que es 10, se alcanza en [S] = 2 mM, igual que antes. El doble de enzima también trae el doble de sustrato atrapado en ES: la fracción de enzima ocupada solo depende de [S] frente a Km.

Pregunta, aplicada: con el doble de enzima y [S] = 2 mM, ¿a qué fracción de la nueva Vmax va la reacción, y por qué?

*[`progreso.py estado … "Km" falla --motivo "creía que Km se duplica al duplicar la enzima"` y `progreso.py malentendido … "Km" "cree que Km depende de la cantidad de enzima (al duplicar [E] se duplicaría Km)"`]*

**Usuario:** A la mitad. La parte de enzima que está ocupada depende de cuánto sustrato hay comparado con Km, no de cuánta enzima haya. Entonces Km es algo de la enzima, no del tubo.

**Asistente:** Exacto, y esa última frase es la que te ahorrará el fallo en el examen: Km es una propiedad de la pareja enzima-sustrato, en unas condiciones de pH y temperatura (4.3), y Vmax depende además de cuánta enzima pongas.

*[`progreso.py estado … "Km" comprobado` y `progreso.py resolver … "Km"`]*

**Km y afinidad.** Tus apuntes dicen que Km mide la afinidad: cuanto menor Km, mayor afinidad (4.3). Es lo que te van a pedir, pero tiene un matiz.

Esto no está en tus apuntes, pero ayuda a entenderlo. En el modelo de Michaelis-Menten, Km = (k₋₁ + kcat) / k₁. k₁ y k₋₁ son la velocidad a la que ES se forma y se deshace, y kcat la de convertirse en producto. Si kcat es mucho menor que k₋₁, el complejo ES se deshace muchas veces antes de dar producto, y Km se parece a la constante de disociación de ES: ahí sí mide afinidad. Si kcat es grande, Km sube aunque la unión sea igual de fuerte.

Para el examen, da la definición de tus apuntes. Si te preguntan por qué, el matiz suma.

Pregunta: un compañero dice: «La enzima A tiene Km = 0,1 mM y la B, Km = 5 mM, así que B se une mejor a su sustrato». ¿Qué le corriges, y qué tendrías que saber además para estar seguro de la comparación?

*[`progreso.py estado … "Km y afinidad" explicado`]*

**Usuario:** Que es al revés, A llega a la mitad de su velocidad con mucho menos sustrato, así que A tiene más afinidad.

**Asistente:** La primera parte está bien: con la regla de tus apuntes, menos Km es más afinidad, y por eso A. Te falta la segunda, la del matiz.

Vuelve a Km = (k₋₁ + kcat) / k₁ y piensa en un caso extremo: si B tuviera una kcat enorme, ¿podría tener Km = 5 mM y, aun así, unirse al sustrato igual de fuerte que A?

**Usuario:** Lo dejamos aquí, que tengo que irme. Seguimos otro día.

**Asistente:** Vale. Dónde estás:

- **Dominas** la velocidad inicial, la saturación, la Vmax y la Km. Km te costó un intento, pero ya distingues lo que depende de la enzima de lo que depende de cuánta enzima hay.
- **A medias:** Km y afinidad. Tienes la regla de tus apuntes; falta comprobar el matiz de kcat.
- **Sin ver:** la inhibición competitiva.

Una pregunta que junta varias cosas, para que la pienses antes de irte: una enzima tiene Km = 2 mM. Pones el doble de enzima y mides a [S] = 20 mM. ¿A qué fracción aproximada de la nueva Vmax va, y por qué tiene que ser la velocidad inicial?

*[`progreso.py estado … "Km y afinidad" explicado`]*

**Usuario:** A 20/22, más o menos el 91 % de la nueva Vmax, que es el doble que antes; Km no cambia. Y tiene que ser la inicial porque solo así [S] sigue siendo 20 mM.

**Asistente:** Bien razonado, las dos partes. El resumen de hoy está en `resumen-cinetica-enzimatica.html`; la próxima vez empezamos por la pregunta de kcat que ha quedado pendiente y seguimos con la inhibición competitiva. Si quieres, también te preparo unos apuntes del tema con creador-apuntes o un test con creador-tests.

*[`progreso.py resumen progreso-cinetica-enzimatica.json resumen-cinetica-enzimatica.html`]*
