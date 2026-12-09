# Sesión 2 · Informática · Recursión (modo socrático)

Transcripción escrita para la skill. El usuario estudia 1.º de Ingeniería Informática y pide que le pregunten en lugar de explicarle. Se ve:
- el modo socrático: una pregunta por mensaje y ninguna corrección directa;
- una predicción equivocada que se contrasta con la salida real del programa, ejecutado de verdad (Python 3.13);
- el usuario formulando la regla con sus palabras al final.

---

**Usuario:** No entiendo la recursión. Sé programar bucles, pero esto no me entra. Hazme preguntas tú, que si me lo explicas lo olvido.

**Asistente:** Antes de empezar: ¿para qué la necesitas, examen, práctica o curiosidad?

**Usuario:** Para una práctica de árboles binarios que tengo dentro de dos semanas.

**Asistente:** Entonces modo socrático: pregunto yo y tú construyes la respuesta. Plan: (1) definir algo en función de sí mismo → (2) caso base → (3) qué pasa en la pila de llamadas → (4) recursión en árboles.

Empezamos por algo que sabes calcular: ¿cuánto es 4!, y cómo lo calculas a mano?

**Usuario:** 24, haciendo 4·3·2·1.

**Asistente:** En esa cuenta, fíjate en el trozo 3·2·1. ¿Tiene nombre propio?

**Usuario:** Es 3!. O sea que 4! = 4·3!.

**Asistente:** ¿Y 3!, se puede escribir con el mismo truco?

**Usuario:** 3! = 3·2!, y 2! = 2·1!… y así.

**Asistente:** «Y así» ¿hasta cuándo? ¿Qué pasaría si nunca paras de aplicar la regla n! = n·(n−1)!?

**Usuario:** Seguiría con 0!, −1!, −2!… y no acabaría nunca. Hay que parar en 1! = 1, que sé cuánto vale sin calcular nada.

**Asistente:** Ese «lo sé sin calcular» tiene un nombre: caso base. Ahora el código. Esta función cuenta hacia atrás:

```python
def cuenta(n):
    if n == 0:
        print("despegue")
        return
    print("entro", n)
    cuenta(n - 1)
    print("salgo", n)

cuenta(3)
```

Antes de ejecutarla: ¿qué crees que imprime, línea a línea?

**Usuario:** entro 3, salgo 3, entro 2, salgo 2, entro 1, salgo 1, despegue.

**Asistente:** La ejecuto y lo comparamos. Salida real:

```
entro 3
entro 2
entro 1
despegue
salgo 1
salgo 2
salgo 3
```

¿Qué te dice que «salgo 3» aparezca la última, y no justo después de «entro 3»?

**Usuario:** Que cuenta(3) no termina cuando llama a cuenta(2). Se queda esperando a que cuenta(2) acabe, y luego sigue con su print.

**Asistente:** Entonces, en el momento en que se imprime «despegue», ¿cuántas llamadas a cuenta están empezadas y sin terminar?

**Usuario:** Cuatro: la de 3, la de 2, la de 1 y la de 0, que es la que imprime despegue.

**Asistente:** Cada una de esas cuatro tiene su propia `n`. ¿Dónde crees que guarda el ordenador las cuatro `n` a la vez, si se llaman igual?

**Usuario:** Cada llamada tendrá su espacio… ¿lo que llamáis la pila?

**Asistente:** Eso. Ahora quita las tres primeras líneas del cuerpo, el `if` con su `return`, y piensa qué pasa con `cuenta(3)` sin caso base. Tú dijiste antes que «no acabaría nunca». ¿Lo mantienes?

**Usuario:** Sí, bucle infinito.

**Asistente:** La he ejecutado sin el caso base. Estas son las últimas líneas reales:

```
entro -994
Traceback (most recent call last):
  ...
RecursionError: maximum recursion depth exceeded
```

Si fuera un bucle infinito, no se pararía. ¿Por qué crees que se para con un error después de unas mil llamadas?

**Usuario:** Porque cada llamada ocupa su sitio en la pila y no se libera hasta que vuelve. Como ninguna vuelve, se llena y Python corta.

**Asistente:** Con todo lo que has dicho: escribe con tus palabras las dos cosas que necesita una función recursiva para funcionar, y qué hace el ordenador mientras tanto.

**Usuario:** Un caso base que se responde sin llamarse, y una llamada que se acerque al caso base. Mientras, cada llamada se apila con sus variables y espera a que la de dentro vuelva; cuando llega al caso base, se van cerrando de la última a la primera.

**Asistente:** Esa es la regla, y la última parte (se cierran de la última a la primera) es la que vas a usar en los árboles. El siguiente paso es la (4). Para tu práctica: en un árbol binario, ¿cuál sería el caso base de una función que cuenta los nodos?

*[El usuario contesta «el árbol vacío, que tiene 0 nodos» y la sesión sigue con los árboles. Progreso: conceptos 1-3 comprobados; la predicción errónea sobre el orden de salida queda anotada como malentendido resuelto.]*
