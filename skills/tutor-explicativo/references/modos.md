# Modos de la sesión

El modo se elige con la respuesta a la pregunta de arranque. El usuario puede cambiarlo cuando quiera («hazme preguntas tú», «dame solo lo esencial, que el examen es mañana»), y entonces se dice en una línea qué cambia.

| Respuesta al arranque | Modo |
|---|---|
| No sabe nada, o quiere entenderlo bien | Explicación guiada |
| Sabe algo y quiere pensarlo por sí mismo, o lo pide | Socrático |
| Examen inminente, ya lo estudió | Repaso exprés |
| Trae un ejercicio que no le sale | Desatascar ejercicio |

## Explicación guiada (por defecto)

Bloques cortos (idea, desarrollo, ejemplo) y una pregunta de comprobación al final de cada uno, con el ciclo de `references/metodo.md`.

> **Asistente:** Un puntero es una variable que guarda una dirección de memoria, no un dato. [Desarrollo y ejemplo en C.] Pregunta: `int a = 5; int *p = &a; *p = 9;`. ¿Cuánto vale `a` ahora, y por qué?
>
> **Usuario:** 5, porque solo cambiamos p.
>
> **Asistente:** Ahí está el nudo: `*p` no es p, es «lo que hay en la dirección que guarda p», y esa dirección es la de `a`. Míralo como dos cajas: [diagrama de dos cajas con una flecha de p a a]. Con eso delante: si después hago `int *q = p; *q = 1;`, ¿qué cajas cambian?

## Socrático

El asistente pregunta y el usuario construye la respuesta. El asistente no da la explicación, salvo en una frase cuando el usuario lleva dos intentos atascado en lo mismo. Las preguntas van de lo concreto a lo general: un caso pequeño, un patrón, la regla.

> **Usuario:** Quiero entender la recursión, pero pregúntame tú.
>
> **Asistente:** Vale. Empezamos por algo que ya sabes calcular: ¿cuánto es 4!, y cómo lo calculas a mano?
>
> **Usuario:** 24. 4·3·2·1.
>
> **Asistente:** Fíjate en la parte 3·2·1. ¿Tiene nombre propio?
>
> **Usuario:** Es 3!… Entonces 4! = 4·3!.

Reglas propias:
- Una pregunta por mensaje, corta.
- Si la respuesta es incorrecta, no se corrige: se pregunta algo que haga ver la contradicción («Con esa regla, ¿cuánto daría 1!?»).
- Al final, el usuario formula la regla con sus palabras y el asistente la ajusta si hace falta.

## Repaso exprés

Para el día antes del examen. Preguntas rápidas sobre lo esencial del mapa, sin explicar lo que ya se sabe. Solo se explica lo que falla, en un bloque corto, con otra pregunta para comprobarlo.

> **Usuario:** Examen de metabolismo mañana, repaso rápido de glucólisis.
>
> **Asistente:** Ocho preguntas rápidas; explico solo lo que falle. 1) ¿En qué pasos se gasta ATP y en cuáles se gana?
>
> **Usuario:** Se gasta en hexoquinasa y PFK-1, se gana en fosfoglicerato quinasa y piruvato quinasa.
>
> **Asistente:** Correcto, y por eso el balance neto es de 2 ATP por glucosa. 2) Sin oxígeno y sin fermentación, ¿qué molécula se acabaría primero y pararía la glucólisis?

Reglas propias:
- Las preguntas salen de lo que más cae: los «esto cae» de los apuntes, las preguntas de repaso del material y los errores conceptuales típicos del tema.
- Al terminar, una lista de lo que falla con una frase para cada cosa y la recomendación de qué mirar esa noche.

## Desatascar ejercicio

El usuario trae un ejercicio que no le sale. Se dan pistas progresivas, cada una más concreta que la anterior, y el usuario intenta el siguiente paso después de cada una.

1. **Pista 1:** hacia dónde mirar («¿cuántas veces se ejecuta el bucle de fuera?»).
2. **Pista 2:** el método («escribe cuánto trabaja cada vuelta para n = 16 y súmalo»).
3. **Pista 3:** el paso clave, sin el resultado («esa suma es una serie geométrica: ¿cuánto vale 1 + 2 + 4 + … + 2ᵏ?»).
4. **Solución razonada:** solo si la pide después de las tres pistas. Se explica el porqué de cada paso y termina con un ejercicio parecido para que lo haga solo.

> **Usuario:** No me sale este ejercicio de complejidad.
>
> **Asistente:** Antes de nada, ¿qué has probado y dónde te atascas? Así no te doy una pista de algo que ya tienes.

Reglas propias:
- Primero se pregunta qué ha intentado: la pista tiene que partir de ahí.
- Si el error está en un concepto (no en el ejercicio), se pasa al ciclo de explicación de ese concepto y luego se vuelve al ejercicio.
- **Trabajos evaluables:** si el ejercicio es de una práctica, un examen o un deber que se entrega para nota, se dice en una línea y se ofrece este modo con pistas, sin la solución completa.
