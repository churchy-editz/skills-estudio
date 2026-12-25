# Paletas por asignatura

Cada paleta tiene 6 valores: 4 colores semánticos, fondo y texto. Se copian tal cual en el `:root` de `assets/plantilla-base.html`.

## Significado fijo de los colores

| Variable    | Caja        | Etiqueta impresa | Para qué                                        |
|-------------|-------------|------------------|-------------------------------------------------|
| `--def`     | `.def`      | DEFINICIÓN       | Qué es algo. De él salen también la banda de la cabecera, el índice y el subrayado de los títulos. |
| `--ejemplo` | `.ejemplo`  | EJEMPLO          | Un caso concreto de la fuente.                  |
| `--ojo`     | `.ojo`      | OJO              | Error frecuente, confusión típica o "verificar". |
| `--clave`   | `.clave`    | DATO CLAVE       | Lo que hay que saberse sí o sí.                 |

No hay que elegir más colores: el resto se calcula en la plantilla a partir de estos 6 con `color-mix`. En modo oscuro (automático, según el sistema) los colores semánticos se aclaran al 50 % con blanco; al imprimir, todo pasa a blanco y negro. Los seis valores se escriben siempre en claro.

El fondo de cada caja no es un color aparte: es el 10 % del color semántico mezclado con `--fondo` (`color-mix` en CSS; el conversor a DOCX hace la misma cuenta).

## Paletas

| Paleta | `--fondo` | `--texto` | `--def` | `--ejemplo` | `--ojo` | `--clave` | Fuente sugerida |
|---|---|---|---|---|---|---|---|
| **Neutra (por defecto)** | `#ffffff` | `#1f1f1f` | `#1f5f8b` | `#2e6b30` | `#a3261b` | `#7a4b00` | sans |
| **Ciencias** (biología, química, física) | `#fbfdfb` | `#18261f` | `#0b6e69` | `#3d6b1f` | `#b02a1f` | `#6b3fa0` | sans |
| **Matemáticas** (y estadística) | `#fdfdfd` | `#1a1c24` | `#1d4e89` | `#2f6b4f` | `#b3261e` | `#8a4b00` | sans |
| **Historia** (y geografía) | `#fcf9f2` | `#2b2118` | `#7a3e12` | `#4f6228` | `#9e1c1c` | `#23527c` | serif |
| **Lengua y literatura** | `#fffdf9` | `#241b26` | `#6a2c70` | `#1f6f6b` | `#a8321e` | `#8a5a00` | serif |
| **Idiomas** | `#fafcff` | `#1a2230` | `#1560a0` | `#1b7340` | `#b4261a` | `#7b3f98` | sans |
| **Derecho / oposiciones** | `#ffffff` | `#1b1b1b` | `#1c3d6e` | `#3f5f3a` | `#8f1d1d` | `#6b4e16` | serif |
| **Economía** (y empresa) | `#fbfcfd` | `#1c2329` | `#0f5c6e` | `#2f6b2f` | `#b03a12` | `#5b3d99` | sans |
| **Arte y humanidades** (filosofía, música) | `#fdfbf8` | `#2a2226` | `#8a2f4c` | `#2d6a5e` | `#a32d1a` | `#5a4a8a` | serif |

Fuentes (sin descargas, solo fuentes del sistema):
- sans: `--fuente: system-ui, "Segoe UI", Roboto, Arial, sans-serif;`
- serif: `--fuente: Georgia, Cambria, "Times New Roman", serif;`

Si la asignatura no encaja en ninguna, usar la neutra. Si el tema mezcla dos (historia del derecho, por ejemplo), elegir la del examen para el que se estudia.

## Contraste verificado (WCAG 2.1 AA, mínimo 4,5:1)

`tests/test_diseno.py` calcula el contraste sobre el CSS de la plantilla, en claro y en oscuro: texto, texto suave y enlaces sobre la página, las tarjetas y las cuatro cajas; etiquetas y números de paso (texto sobre el color sólido); cabecera, índice y cabecera de las tablas (blanco sobre la banda). La tabla da el peor valor de cada paleta.

| Paleta | Peor caso en claro | Peor caso en oscuro |
|---|---|---|
| Neutra | 5,63 | 5,97 |
| Ciencias | 4,93 | 5,87 |
| Matemáticas | 6,07 | 5,75 |
| Historia | 5,49 | 5,37 |
| Lengua y literatura | 5,83 | 5,38 |
| Idiomas | 5,25 | 5,83 |
| Derecho / oposiciones | 6,12 | 5,39 |
| Economía | 5,68 | 5,57 |
| Arte y humanidades | 5,51 | 5,25 |

Si se cambia un color o se añade una paleta, volver a pasar ese test antes de usarla.
