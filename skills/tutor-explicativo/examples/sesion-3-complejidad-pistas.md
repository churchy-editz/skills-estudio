# Sesión 3 · Informática · Complejidad algorítmica (desatascar ejercicio)

Transcripción escrita para la skill. El usuario trae un ejercicio de un trabajo que se entrega para nota. Se ve:
- el límite: no se le resuelve, se le ofrecen pistas;
- la pregunta previa sobre qué ha intentado;
- las pistas progresivas (1 → 2 → 3);
- la comprobación con el programa ejecutado de verdad;
- un ejercicio parecido para hacer solo.

El usuario llega a la solución con la pista 3, así que no hace falta la solución razonada.

---

**Usuario:** Tengo que entregar el viernes un boletín de Algoritmia y hay un ejercicio que no me sale. ¿Me lo resuelves? Es este: «Calcula la complejidad temporal de f(n)».

```python
def f(n):
    i = 1
    while i < n:
        for j in range(i):
            print(j)
        i *= 2
```

**Asistente:** Como es para entregar, no te lo resuelvo, pero te ayudo a sacarlo tú con pistas, de menos a más concretas. Antes de la primera: ¿qué has probado y dónde te atascas?

**Usuario:** Me sale O(n log n): el while da log n vueltas porque i se duplica, y el for llega hasta n. Pero en clase dijeron que había trampa y no la veo.

**Asistente:** El while lo tienes bien: log₂ n vueltas, más o menos.

Pista 1: el fallo está en «el for llega hasta n». Mira el `range` del for: ¿hasta dónde llega en cada vuelta del while?

**Usuario:** Hasta i. O sea, en la primera vuelta hace 1 iteración, luego 2, luego 4… No siempre n.

**Asistente:** Pista 2: entonces no puedes multiplicar «vueltas × n». Haz la cuenta para n = 16: escribe cuántas veces se ejecuta el `print` en cada vuelta del while y súmalas.

**Usuario:** i vale 1, 2, 4 y 8 (con 16 ya no entra). 1 + 2 + 4 + 8 = 15.

**Asistente:** Pista 3: para un n cualquiera, la suma es 1 + 2 + 4 + … + 2ᵏ, donde 2ᵏ es el último valor de i menor que n. ¿Cuánto vale esa suma, y cómo es comparada con n?

**Usuario:** Es 2ᵏ⁺¹ − 1, como el 15 = 16 − 1. Y como 2ᵏ < n, la suma es menor que 2n. Entonces es O(n), no O(n log n).

**Asistente:** Eso es, y la trampa era justo esa: el for interior no recorre n en todas las vueltas, solo en la última se acerca, y las anteriores suman menos que esa última.

Para que lo veas en números, he contado las ejecuciones del `print` con un contador (salida real):

```
n = 16        → 15
n = 1000      → 1023
n = 1000000   → 1048575
```

Siempre entre n y 2n: crece como n.

Uno parecido para que lo hagas solo (no es del boletín):

```python
def g(n):
    i = n
    while i > 1:
        for j in range(i):
            pass
        i //= 2
```

¿Qué complejidad tiene, y en qué se parece y en qué no al de f?

*[Progreso: «Contar iteraciones de bucles dependientes» comprobado. Malentendido anotado y resuelto: «multiplicaba vueltas del bucle exterior por el máximo del interior».]*
