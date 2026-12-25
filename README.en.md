# skills-estudio

[Español](README.md) · **English**

Five skills for AI agents: they turn study material into notes and practice tests, explain a topic the way a private tutor would, rewrite texts so they read as written by a person, and mark university assignments the way a lecturer would. Built for students, people preparing for civil-service exams, and teachers.

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Tests](https://github.com/churchy-editz/skills-estudio/actions/workflows/validar.yml/badge.svg)](https://github.com/churchy-editz/skills-estudio/actions/workflows/validar.yml)
[![Agent Skills compatible](https://img.shields.io/badge/Agent%20Skills-compatible-6f42c1.svg)](https://agentskills.io)

The skills' instructions are written in Spanish and they work in Spanish and English (corrector-trabajos also in Basque): they answer in the language of the material or the conversation.

## The skills

### creador-apuntes (study notes)

Turns a PDF, a DOCX, a lecture transcript or photos of handwritten notes into notes for learning the topic. Each section takes the shape its content needs: steps for a process, a timeline for a chronology, a table for concepts that get mixed up. It ends with a few exercises whose solutions stay folded, and every example and solution says whether it is official, from your material or a suggestion. The output is a printable HTML file and a DOCX.

| Biology: a process | History: a chronology |
|---|---|
| ![Haemostasis notes with numbered steps and the coagulation chain](docs/img/apuntes-hemostasia.png) | ![Notes on the Spanish Transition with a timeline](docs/img/apuntes-transicion.png) |

For problem-solving subjects (physics, statistics, maths) it switches to another format: a table for picking the right formula from the data you're given, theory that explains why each formula looks the way it does, and worked exercises written the way you'd hand them in, with their graphs.

![Kinematics exercise solved on a lined sheet, with the shaded v–t graph](docs/img/apuntes-cinematica.png)

For technical subjects it draws the diagrams the course uses (UML, entity-relationship, flowcharts) and shows each convention written right and wrong. If you give it past papers, the notes open with what tends to come up.

![Software design notes with the component diagram of a made-up library](docs/img/apuntes-biblioteca.png)

> "Make study notes from this PDF for Thursday's exam."

### creador-tests (practice tests)

Generates a test from the material or from the notes. Wrong options are mistakes real students make, and every question explains why the right answer is right and why the most tempting wrong one fails. It delivers an interactive HTML file that shows the score and a breakdown by section and lets you retry only the questions you missed, plus a printable Word file with the answers on a separate page. Tests can be exported to Moodle, Kahoot, Anki or Quizlet.

| A question with its explanation | Final result |
|---|---|
| ![A missed question with the right answer marked and the explanation](docs/img/test-pregunta.png) | ![Score out of 10 and correct answers per section](docs/img/test-resultado.png) |

Besides single-answer multiple choice, true/false and case questions, it supports questions with several correct answers, fill-in-the-gap-only tests (with an optional word bank) and short-answer questions you mark yourself against key points:

| Several correct answers | Text with gaps | Short answer |
|---|---|---|
| ![A checked question with several correct answers](docs/img/test-varias.png) | ![A text with gaps and a word bank](docs/img/test-huecos.png) | ![Model answer and key points for self-assessment](docs/img/test-corta.png) |

> "Make a quiz from this chapter, with a -1/3 penalty for wrong answers."

### reescritor-estilo (style rewriter)

Rewrites a text so it sounds natural and fits its register (academic, professional, casual or social media). Given samples of your own writing, it imitates your voice. Every idea, number, date, name and quote stays, and a script checks that nothing is missing.

![Original email with its filler phrases marked, next to the rewrite](docs/img/reescritor-antes-despues.png)

> "Make this email sound more natural without changing any of the details."

### corrector-trabajos (assignment feedback)

Marks lab reports, internship and project reports, final-year projects, essays and literature reviews. Every comment quotes the exact sentence, explains what is wrong and why, and says how to fix it, but the work itself is never rewritten. Lab calculations are redone with a script before anything is called a mistake, and citations are checked against the reference list. The output is an HTML report with an indicative grade per criterion and, when the assignment is a DOCX, a copy with Word comments.

| Report with the grade per criterion | Comments in Word |
|---|---|
| ![Feedback report with an indicative grade of 6.7 and the 3 changes that would raise it most](docs/img/corrector-informe.png) | ![Lab report open in Word with margin comments about a dilution and the R²](docs/img/corrector-word.png) |

> "Review my lab report before I hand it in: what grade would it get?"

### tutor-explicativo (private tutor)

A private tutor in the chat. Instead of summarising the topic, it splits it into concepts and explains them one at a time, a few lines each. Before moving on, it checks your understanding with a question that needs reasoning, not repeating. When you get one wrong, it finds the specific idea that is off and explains it from another angle: with numbers, an analogy, a diagram or code it actually runs. There are guided, Socratic, quick-review and exercise modes (the last one with progressive hints), and your progress is saved so you can pick up another day. At the end you know what you have mastered and what you haven't.

![Summary of a session on enzyme kinetics: four concepts checked, one pending and one misconception cleared up](docs/img/tutor-resumen.png)

> "I've got a biochemistry exam on Thursday and I don't get Michaelis-Menten."

## Installation

### a) Any compatible agent, with the `skills` CLI

You need Node.js 22.20 or later. From your project folder:

```bash
npx skills add churchy-editz/skills-estudio
```

The CLI detects the agents you have installed and asks where to install. Other options:

```bash
npx skills add churchy-editz/skills-estudio --list                  # list the skills without installing
npx skills add churchy-editz/skills-estudio --skill creador-tests   # just one
npx skills add churchy-editz/skills-estudio -g -a claude-code       # all your projects, Claude Code only
```

### b) Claude Code, Codex, Cursor or OpenCode, by copying the folder

1. Download the repository: `git clone https://github.com/churchy-editz/skills-estudio.git`
2. Copy the folder of each skill you want (the whole folder: `SKILL.md`, `scripts/`, `references/` and `assets/`) into your agent's path:

| Agent | All your projects | One project only |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |

macOS or Linux:

```bash
mkdir -p ~/.claude/skills && cp -r skills-estudio/skills/creador-tests ~/.claude/skills/
```

Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse skills-estudio\skills\creador-tests "$HOME\.claude\skills\"
```

Claude Code, Codex and Cursor pick up new skills on their own. When one doesn't show up, restart the agent. Cursor also reads `.agents/skills/` and `.claude/skills/`.

OpenCode also reads `~/.claude/skills/` and `~/.agents/skills/`, so if you already installed them for Claude Code or Codex, there's no need to copy them again.

### c) Claude.ai, Gemini and ChatGPT

> [!IMPORTANT]
> Skills uploaded to Claude.ai or Gemini do NOT update themselves. Every time a new version comes out, download the zip from the Release and replace the skill (delete the old one and upload the new one). Otherwise you'll keep the previous version and its bugs.

**Claude.ai.** Download the skill's zip from the [Releases](https://github.com/churchy-editz/skills-estudio/releases) page and upload it under **Customize > Skills** ([claude.ai/customize/skills](https://claude.ai/customize/skills)): the "+" button, "Create skill", then "Upload a skill". Code execution has to be turned on, under **Settings > Capabilities**.

Use the zips from the Releases page, not GitHub's "Code > Download ZIP" button: that one downloads the whole repository, and Claude.ai would install it as a single plugin that can't be updated skill by skill.

**Gemini.** Download the skill's zip from [Releases](https://github.com/churchy-editz/skills-estudio/releases). On [gemini.google.com](https://gemini.google.com), open **Customize** in the sidebar (click **More** first if you don't see it) and go to **Skills**. Click **Create > Upload** and pick the zip. Skills go up one at a time. It works on personal Google accounts (free and paid) if you're 18 or older. On a school account (Workspace for Education) it may not be available yet, or it may be up to the administrator. It doesn't update itself here either: with each new version, open the skill and upload the new zip from **More > Replace skill**.

Gemini won't always run the scripts. You still get the interactive HTML test, and the answer spread follows the answer keys; only the automatic validator is missing. Menu names are taken from [the Gemini help pages](https://support.google.com/gemini/answer/17094296) and may differ by language.

**ChatGPT, and Gemini without skills.** Each skill ships two portable files in its folder (`skills/<skill>/`), meant for chats without skill support:

1. Create a GPT or a Gem and paste the contents of `prompt-portable-lite.md` into the instructions field. The text stays under 7,500 characters: the workflow, the hard rules, the output format and the main checks.
2. Upload `prompt-portable.md` as a knowledge file. This one holds the whole skill, with all its references and templates, and the short instructions point to it. For creador-tests, also upload `assets/plantilla-test.html`: with it the chat builds the interactive HTML test without running code.

Without code execution, both files say which checks to do by hand.

## Requirements

- Python 3.11 or later for the scripts, which only use the standard library.
- [python-docx](https://pypi.org/project/python-docx/), only for reading and writing Word files (including the feedback comments): `python -m pip install python-docx`. The script that needs it prints the exact command when it's missing.

## How the skills avoid sounding like AI

Generated text usually gives itself away through repeated patterns rather than one particular phrase, so each skill measures those patterns with a script instead of relying on a list of tips. `skills/creador-tests/scripts/validar.py` checks that the questions don't come out of a mould: that they don't all open the same way, that the right answer isn't always the longest or always under the same letter, that cognitive levels and distractor types are spread out, and, with several correct answers, that ticking the same boxes every time can't pass. `skills/reescritor-estilo/scripts/analizar.py` measures sentence rhythm, repeated openings, lists of three, connectors, textbook endings and about 350 filler phrases and clichés in Spanish and English. It also compares the text with the original and reports an error if a number, date, name or quote has gone missing. The notes skill follows a list of banned tone patterns and a self-review before delivering.

## Responsible use

In academic settings, follow your institution's rules on AI use. The rewriter is meant to improve the style of your own texts.

## Contributing

- **New filler phrases or clichés:** open an issue with the "Nueva muletilla o tópico" template. The template asks for the language, the phrase, the alternative and an example of where it shows up.
- **Bugs:** use the "Error" template, with the skill, the agent, the input, and the expected versus actual output.
- **Tests:** from the repo root, with Python 3.11 or later and python-docx installed:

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

If you change a `SKILL.md` or anything under `references/`, regenerate the portable files with `python tools/generar_portables.py`. The portable-file test catches it when you forget, and also when a `SKILL.md` changes and its lite version in `tools/lite/` needs a review. No skill may depend on another: no paths into another skill's folder. Screenshots are rebuilt with `python tools/generar_capturas.py` (needs Chrome or Edge) and the release zips with `python tools/empaquetar.py`.

## License and author

[MIT](LICENSE) © 2026 Iker Iglesias Vigil.
