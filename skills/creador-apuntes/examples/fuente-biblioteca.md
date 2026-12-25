# Diseño de software. Tema 5: Componentes y API REST

> Fuente SINTÉTICA, escrita para el ejemplo de la skill. La biblioteca Arrayán, los exámenes y las soluciones son inventados.
>
> Petición del alumno: "Hazme apuntes detallados del tema 5. Te paso también lo que ha caído en los tres últimos exámenes, con la solución que publicó el profesor del último."

## 1. Dividir un sistema en componentes

Un componente es una parte del sistema que agrupa clases relacionadas y que se puede sustituir por otra equivalente sin tocar el resto. Lo que un componente enseña al exterior es su interfaz: la lista de operaciones que otros pueden pedirle. Cómo las resuelve por dentro es asunto suyo. Esa separación es lo que permite que dos equipos trabajen a la vez: mientras la interfaz no cambie, cada uno puede reescribir su parte sin avisar al otro.

Cada componente puede ofrecer interfaces (interfaz proporcionada) y necesitar las de otros (interfaz requerida). En UML, la interfaz proporcionada se dibuja con una bola unida al componente y la requerida con un semicírculo que abraza la bola. El componente es un rectángulo con el estereotipo «component».

Para decidir los componentes se agrupan las operaciones del enunciado por área: lo que cambia por el mismo motivo va junto. Un buen reparto tiene cohesión alta (cada componente hace una cosa) y acoplamiento bajo (pocas dependencias entre ellos). Si para cambiar una pantalla hay que tocar cuatro componentes, el reparto está mal hecho. Las aplicaciones de los usuarios y los servicios de otras empresas también son componentes, pero se dibujan fuera del servidor, porque no los programamos nosotros.

## 2. Caso: la biblioteca Arrayán

La biblioteca Arrayán quiere que sus socios pidan libros prestados desde una app. El servidor lleva el catálogo, registra los préstamos y manda avisos cuando un préstamo está a punto de vencer. El correo lo envía una empresa externa.

El servidor se divide en tres componentes:

- Préstamos: registra y cierra préstamos. Ofrece la API Préstamos, que es la que usa la app de socios.
- Catálogo: sabe qué libros hay y cuántos ejemplares quedan. Ofrece la interfaz Disponibilidad, que usa Préstamos antes de prestar un libro.
- Avisos: decide a quién hay que avisar. Ofrece la interfaz Recordatorios, que usa Préstamos. Necesita la API Correo del servicio de correo externo.

Fuera del servidor quedan la app de socios y el servicio de correo. Con este reparto, si la biblioteca cambia de empresa de correo solo hay que modificar Avisos: Préstamos sigue pidiendo recordatorios igual que antes y no sabe quién los envía.

## 3. La API REST de un componente

Cuando un componente se usa por la red, su interfaz suele publicarse como una API REST. Cada operación es un endpoint: un método HTTP más una ruta. El método dice la acción (GET consulta, POST crea, PUT sustituye, DELETE borra) y la ruta dice sobre qué recurso. Un recurso es cualquier cosa del sistema a la que se le pueda poner nombre: un libro, un socio, una reserva o un préstamo.

Los identificadores van dentro de la ruta: /prestamos/71. Los filtros van detrás del signo de interrogación: /libros?autor=Matute. Los datos para crear o cambiar algo viajan en el cuerpo, en JSON. La respuesta lleva un código de estado: 200 si va bien, 201 si se ha creado algo, 404 si no existe el recurso y 409 si la petición choca con el estado actual, por ejemplo prestar un libro sin ejemplares libres.

Ejemplo: para prestar el libro 340 al socio 12, la app envía POST /prestamos con el cuerpo {"socio": 12, "libro": 340}. El servidor responde 201 y el préstamo creado.

Convenciones que se corrigen en clase:

- La ruta nombra recursos, no acciones: GET /libros y no GET /verLibros.
- Las colecciones van en plural: /socios/12 y no /socio/12.
- El método lleva la acción: DELETE /reservas/8 y no POST /borrarReserva.
- Los filtros no forman parte de la ruta: /libros?autor=Matute y no /libros/autor/Matute.
- Se devuelve un código que diga qué ha pasado: 404 si no existe el libro, y no 200 con un texto de error.

## 4. Ejercicio de clase

La biblioteca abre salas de estudio. Los socios reservan una sala desde la app y, si nadie aparece en quince minutos, la reserva se anula y se avisa al socio. Añade al diagrama lo que haga falta. (Sin solución publicada.)

## Exámenes anteriores

- Junio de 2022: ejercicio 2, diagrama de componentes de un caso, 4 puntos.
- Junio de 2023: ejercicio 2, diagrama de componentes (4 puntos) y lista de operaciones de una de las interfaces (2 puntos).
- Junio de 2024: ejercicio 2, diagrama de componentes (4 puntos) y API REST de un componente con sus códigos de estado (3 puntos).

Pregunta de junio de 2024, apartado b: "Define los endpoints para renovar un préstamo y para consultar los préstamos activos de un socio. Indica método, ruta, datos y códigos de respuesta."

Solución publicada por el profesor: "PUT /prestamos/{id}/vencimiento, con la nueva fecha en el cuerpo; 200 si se renueva, 404 si el préstamo no existe y 409 si otro socio ha reservado el libro. GET /prestamos?socio={id}&estado=activo; 200 con la lista, que puede estar vacía."
