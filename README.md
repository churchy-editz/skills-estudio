# skills-estudio

**Español** · [English](README.en.md)

Cinco skills para agentes de IA: convierten material de estudio en apuntes y en tests de práctica, explican un tema como un profesor particular, reescriben textos para que suenen escritos por una persona y corrigen trabajos universitarios como lo haría un profesor. Pensadas para estudiantes, opositores y profesores.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)](LICENSE)
[![Tests](https://github.com/churchy-editz/skills-estudio/actions/workflows/validar.yml/badge.svg)](https://github.com/churchy-editz/skills-estudio/actions/workflows/validar.yml)
[![Agent Skills compatible](https://img.shields.io/badge/Agent%20Skills-compatible-6f42c1.svg)](https://agentskills.io)

## Las skills

### creador-apuntes

Convierte un PDF, un DOCX, una transcripción de clase o fotos de apuntes en apuntes para aprender el tema. Cada sección toma la forma que pide su contenido: pasos para un proceso, línea de tiempo para una cronología, tabla para conceptos que se confunden. Al final propone unos ejercicios con la solución plegada, y cada ejemplo y cada solución dice si es oficial, del material o una propuesta. Entrega un HTML imprimible y un DOCX.

| Biología: un proceso | Historia: una cronología |
|---|---|
| ![Apuntes de hemostasia con pasos numerados y cadena de la coagulación](docs/img/apuntes-hemostasia.png) | ![Apuntes de la Transición con línea de tiempo](docs/img/apuntes-transicion.png) |

En asignaturas de problemas (física, estadística, matemáticas) usa otro formato: una tabla para decidir qué fórmula toca según los datos, la teoría con el porqué de cada fórmula y los ejercicios resueltos tal como se entregan en el examen, con sus gráficas.

![Ejercicio de cinemática resuelto en una hoja rayada, con la gráfica v–t sombreada](docs/img/apuntes-cinematica.png)

En las técnicas dibuja los diagramas que pide la asignatura (UML, entidad-relación, de flujo) y enfrenta cada convención bien y mal escrita. Si le das exámenes de otros años, empieza por lo que suele caer.

![Apuntes de diseño de software con el diagrama de componentes de una biblioteca inventada](docs/img/apuntes-biblioteca.png)

> «Hazme apuntes de este PDF para el examen del jueves.»

### creador-tests

Genera un test a partir del material o de los apuntes. Las opciones falsas son errores que comete un alumno de verdad, y cada pregunta explica por qué la correcta lo es y por qué falla la opción más tentadora. Entrega un HTML interactivo que da la nota y el desglose por secciones y permite repetir los fallos, y un Word imprimible con las soluciones aparte. Se puede exportar a Moodle, Kahoot, Anki o Quizlet.

| Pregunta con su explicación | Resultado final |
|---|---|
| ![Pregunta fallada con la correcta marcada y la explicación](docs/img/test-pregunta.png) | ![Nota sobre 10 y aciertos por sección](docs/img/test-resultado.png) |

Además de opción múltiple, verdadero/falso y casos prácticos, admite preguntas con varias correctas, tests solo de huecos (con banco de palabras) y respuesta corta con autoevaluación:

| Varias correctas | Texto con huecos | Respuesta corta |
|---|---|---|
| ![Pregunta de varias correctas comprobada](docs/img/test-varias.png) | ![Texto con huecos y banco de palabras](docs/img/test-huecos.png) | ![Respuesta modelo y puntos clave para autoevaluarse](docs/img/test-corta.png) |

> «Hazme un test de este tema con penalización de -1/3, que es para la oposición.»

### reescritor-estilo

Reescribe un texto para que suene natural y propio de su registro (académico, profesional, cercano o redes). Con textos tuyos como muestra, imita tu voz. Conserva todas las ideas, cifras, fechas, nombres y citas, y un script comprueba que no falte ninguna.

![Email original con las muletillas marcadas, junto a su reescritura](docs/img/reescritor-antes-despues.png)

> «Reescribe este email para que suene más natural, sin cambiar los datos.»

### corrector-trabajos

Corrige informes de laboratorio, memorias de prácticas, TFG, ensayos y trabajos bibliográficos. Los comentarios citan la frase exacta, explican qué falla y por qué, y dicen cómo arreglarlo, pero el trabajo no se reescribe. Los cálculos de laboratorio se rehacen con un script antes de darlos por malos, y las citas se cruzan con la bibliografía. El resultado es un informe HTML con una nota orientativa por criterios y, si el trabajo es un DOCX, una copia con comentarios de Word.

| Informe con la nota por criterios | Comentarios en Word |
|---|---|
| ![Informe de corrección con la nota orientativa, 6,7, y los 3 cambios que más la suben](docs/img/corrector-informe.png) | ![Informe de laboratorio abierto en Word con comentarios en el margen sobre una dilución y el R²](docs/img/corrector-word.png) |

> «Revisa mi informe de laboratorio antes de entregarlo: ¿qué nota sacaría?»

### tutor-explicativo

Un profesor particular en la conversación: en lugar de resumir el tema, lo divide en conceptos y explica cada uno en bloques cortos. Antes de seguir, comprueba con una pregunta que hay que razonar si lo has entendido. Si fallas, busca qué idea concreta está mal y la explica desde otro ángulo, con números, una analogía, un diagrama o código que ejecuta. Tiene modo guiado, socrático, repaso exprés y otro para desatascar ejercicios con pistas, y guarda el progreso para seguir otro día. Al terminar sabes qué dominas y qué no.

![Resumen de una sesión sobre cinética enzimática: cuatro conceptos comprobados, uno pendiente y un malentendido resuelto](docs/img/tutor-resumen.png)

> «Tengo examen de Bioquímica el jueves y no me entero de Michaelis-Menten.»

## Instalación

### a) Cualquier agente compatible, con el CLI `skills`

Hace falta Node.js 22.20 o posterior. Desde la carpeta de tu proyecto:

```bash
npx skills add churchy-editz/skills-estudio
```

El CLI detecta los agentes instalados y pregunta dónde instalar. Otras opciones:

```bash
npx skills add churchy-editz/skills-estudio --list                  # ver las skills sin instalar
npx skills add churchy-editz/skills-estudio --skill creador-tests   # solo una
npx skills add churchy-editz/skills-estudio -g -a claude-code       # para todos tus proyectos, solo en Claude Code
```

### b) Claude Code, Codex, Cursor u OpenCode, copiando la carpeta

1. Descarga el repositorio: `git clone https://github.com/churchy-editz/skills-estudio.git`
2. Copia la carpeta de cada skill que quieras (entera: `SKILL.md`, `scripts/`, `references/` y `assets/`) en la ruta de tu agente:

| Agente | Para todos tus proyectos | Solo para un proyecto |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |

macOS o Linux:

```bash
mkdir -p ~/.claude/skills && cp -r skills-estudio/skills/creador-tests ~/.claude/skills/
```

Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse skills-estudio\skills\creador-tests "$HOME\.claude\skills\"
```

Claude Code, Codex y Cursor detectan las skills nuevas solos. Cuando una no aparece, basta con reiniciar el agente. Cursor también lee `.agents/skills/` y `.claude/skills/`.

OpenCode también lee `~/.claude/skills/` y `~/.agents/skills/`, así que si ya las instalaste para Claude Code o Codex no hace falta copiarlas otra vez.

### c) Claude.ai, Gemini y ChatGPT

> [!IMPORTANT]
> Las skills subidas a Claude.ai o Gemini NO se actualizan solas. Cada vez que salga una versión nueva, descarga el zip de la Release y reemplaza la skill (borra la antigua y sube la nueva). Si no, seguirás con la versión anterior y sus fallos.

**Claude.ai.** Descarga el zip de la skill desde la página de [Releases](https://github.com/churchy-editz/skills-estudio/releases) y súbelo en **Customize > Skills** ([claude.ai/customize/skills](https://claude.ai/customize/skills)): botón «+», «Create skill» y «Upload a skill». Necesita la ejecución de código activada, en **Settings > Capabilities**.

Usa los zips de la página de Releases, no el botón «Code > Download ZIP» de GitHub: ese descarga el repositorio entero y Claude.ai lo instalaría como un único plugin que no se puede actualizar por partes.

**Gemini.** Descarga el zip de la skill desde [Releases](https://github.com/churchy-editz/skills-estudio/releases). En [gemini.google.com](https://gemini.google.com), abre **Personalizar** en la barra lateral (si no aparece, primero **Más**) y entra en **Skills**. Pulsa **Crear > Subir** y elige el zip. Se sube una skill cada vez. Funciona en cuentas personales de Google (gratuitas y de pago) si tienes 18 años o más. Con una cuenta de centro educativo (Workspace for Education) puede que aún no esté disponible o que dependa del administrador. Tampoco aquí se actualiza sola: con cada versión nueva, abre la skill y sube el zip nuevo desde **Más > Reemplazar skill**.

Gemini no siempre ejecuta los scripts. El test sale igual en HTML y el reparto de respuestas usa las tablas de claves; lo que se pierde es el validador automático. Los nombres de los menús vienen de la [ayuda de Google](https://support.google.com/gemini/answer/17094296) y pueden cambiar con el idioma.

**ChatGPT, y Gemini sin skills.** Cada skill trae dos portables en su carpeta (`skills/<skill>/`), pensados para chats sin soporte de skills:

1. Crea un GPT o un Gem y pega el contenido de `prompt-portable-lite.md` en el campo de instrucciones. Son menos de 7.500 caracteres: el flujo, las reglas duras, el formato de salida y las comprobaciones principales.
2. Sube `prompt-portable.md` como archivo de conocimiento. Lleva la skill completa, con todas sus referencias y plantillas, y las instrucciones cortas remiten a él. En creador-tests, sube también `assets/plantilla-test.html`: con ella el chat genera el test interactivo en HTML sin ejecutar código.

Sin ejecución de código, los dos indican qué comprobaciones hacer a mano.

## Requisitos

- Python 3.11 o posterior para los scripts, que solo usan la librería estándar.
- [python-docx](https://pypi.org/project/python-docx/), solo para leer y escribir Word (también los comentarios del corrector): `python -m pip install python-docx`. El script que lo necesita da el comando exacto cuando falta.

## Cómo se evita que suene a IA

Los textos generados suelen delatarse por patrones repetidos más que por una frase concreta, así que cada skill mide esos patrones con un script en lugar de confiar en una lista de consejos. `skills/creador-tests/scripts/validar.py` comprueba que las preguntas no salgan en molde: que no empiecen igual, que la correcta no sea siempre la más larga ni caiga siempre en la misma letra, que se repartan los niveles cognitivos y los tipos de distractor y, con varias correctas, que marcar siempre lo mismo no apruebe. `skills/reescritor-estilo/scripts/analizar.py` mide el ritmo de las frases, los arranques repetidos, las tríadas, los conectores, los cierres de manual y unas 350 muletillas y frases hechas en español e inglés. Además compara el texto con el original y da error si se ha perdido una cifra, una fecha, un nombre o una cita. Los apuntes siguen una lista de prohibiciones de tono y una autorrevisión antes de entregar.

## Uso responsable

En contextos académicos, respeta las normas de tu centro sobre el uso de IA. El reescritor está pensado para mejorar el estilo de textos propios.

## Contribuir

- **Muletillas y tópicos nuevos:** abre un issue con la plantilla «Nueva muletilla o tópico». Pide el idioma, la frase, la alternativa y un ejemplo de dónde aparece.
- **Errores:** usa la plantilla «Error», con la skill, el agente, la entrada y la salida esperada frente a la obtenida.
- **Tests:** desde la raíz del repo, con Python 3.11 o posterior y python-docx instalado:

```bash
python -m unittest discover -s skills/corrector-trabajos/tests
python -m unittest discover -s skills/creador-apuntes/tests
python -m unittest discover -s skills/creador-tests/tests
python -m unittest discover -s skills/reescritor-estilo/tests
python -m unittest discover -s skills/tutor-explicativo/tests
python -m unittest discover -s tools/tests
python tools/comprobar_independencia.py
python tools/validar_frontmatter.py
python tools/generar_portables.py --comprobar
```

Si cambias un `SKILL.md` o algo de `references/`, regenera los portables con `python tools/generar_portables.py`. El test de portables avisa cuando se te olvida, y también cuando cambia un `SKILL.md` y hay que revisar su versión lite en `tools/lite/`. Ninguna skill puede depender de otra: nada de rutas a la carpeta de otra skill. Las capturas se regeneran con `python tools/generar_capturas.py` (necesita Chrome o Edge) y los zips de las Releases, con `python tools/empaquetar.py`.

## Licencia y autor

[MIT](LICENSE) © 2026 Iker Iglesias Vigil.
