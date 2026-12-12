# Esquema del JSON

Un test es un archivo `test-<tema>.json` con dos claves: `meta` y `preguntas`. `scripts/validar.py` comprueba todo lo que aparece aquí. Lo marcado como error impide generar el HTML.

## meta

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

## preguntas[]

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

### tecnica_distractor

Dice con qué técnica se construyó cada opción falsa (catálogo en `variedad.md`).

- `multiple`, `multirrespuesta` y `caso`: lista de 4 elementos alineada con `opciones`, con `null` en la posición de cada correcta.
- `vf`: si el enunciado es falso, la técnica de la trampa que contiene (texto). Si es verdadero, `null`.
- `huecos`, `huecos_texto` y `respuesta_corta`: `null`.

Técnicas válidas: `concepto_vecino`, `inversion_causa_efecto`, `dato_parcial`, `generalizacion`, `error_calculo`, `cifra_cercana`, `orden_alterado`, `intercambio`, `funcion_opuesta`.

### Huecos

La comparación del HTML no distingue tildes ni mayúsculas, e ignora la puntuación de los extremos. Hay que incluir todas las formas válidas: sinónimos aceptados por la fuente, cifra y número escrito, número romano y arábigo. Si la respuesta está a una letra de una forma aceptada (de 3 letras o más), el HTML dice "¿Quisiste decir…?" y lo cuenta como fallo: en un término técnico, una letra cambia el significado.

- `huecos_texto`: el enunciado es el párrafo, con 3-6 `___`. Cada hueco es un punto de la nota (la pregunta pesa tanto como huecos tiene); un hueco mal rellenado resta la penalización y uno vacío no.
- Banco de palabras: el HTML muestra la primera forma de cada respuesta y los `distractores_banco`, barajados. Si la respuesta lleva artículo para no delatar el género ("la fibrina"), el artículo va dentro del hueco y en el banco.
- `validar.py` avisa si un hueco es una palabra trivial, si la respuesta ya está escrita en el texto o si, con banco, va justo detrás de un artículo.

### Respuesta corta

El HTML no puede corregir texto libre, así que el alumno se autoevalúa: escribe, pulsa "Ver respuesta", ve la respuesta modelo y marca los puntos clave que ha incluido. La nota de la pregunta es la proporción marcada, sin penalización. Las exportaciones del resultado copian su respuesta tal cual en una sección aparte para que un tutor la corrija. `validar.py` exige respuesta modelo y 2-4 puntos clave contenidos en ella (error) y avisa de los genéricos ("lo explica con claridad").

### Varias correctas

- El enunciado nunca dice cuántas correctas tiene esa pregunta ("señala las dos…" es error) ni lo delata con el número gramatical. El HTML y las exportaciones añaden el rango de `meta`: "Marca 1 o 2 respuestas: puede haber una o dos correctas".
- Puntuación por pregunta (k = nº de correctas de esa pregunta):
  - `todo_o_nada`: 1 punto solo si se marcan exactamente las correctas. Si no, es un fallo y resta la penalización de `meta`.
  - `parcial`: +1/k por cada correcta marcada y −1/k por cada incorrecta marcada, con mínimo 0. Ya penaliza por sí misma, así que no se le aplica la penalización de `meta`. Entre 0 y 1 cuenta como "Parcial".
  - Sin nada marcado, en blanco.
- `validar.py` trata como ERROR el reparto que se aprueba sin leer (umbrales en `variedad.md`), y `generar_html.py` no genera el HTML.
- Exportación: GIFT con casillas y pesos ±100/k % (Moodle no tiene "todo o nada" en GIFT: se avisa). Kahoot las omite: allí basta con elegir una de las correctas. Anki, Quizlet y Word dan todas las correctas.

## Un ejemplo de cada tipo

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
