<div align="center">

<img src="docs/screenshots/mapa-detalhado.png" alt="Architecture map in detailed mode, with logos" width="100%">

# system-design-skill

**Your project's architecture map, live and reviewable, for you and your AI.**

![Python 3](https://img.shields.io/badge/Python-3-blue)
![No dependencies](https://img.shields.io/badge/dependencies-none-lightgrey)
[![License MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Screenshots](#screenshots) • [Install](#install) • [Updating](#updating) • [Usage](#usage) • [What init changes](#what-init-changes-in-your-project) • [Confidentiality](#confidentiality) • [What leaves your machine](#what-leaves-your-machine)

English • <a href="README.pt-BR.md">Português</a>

</div>

system-design is a skill for AI agents. It keeps the project's architecture in `.system-design/` (components, connections, capacity limits, recommendations and dependency vulnerabilities) and shows everything on a local n8n-style page.

It also maps **code flows**: for each important route (for example `POST /api/orders`), the path the request takes through the code (route, middlewares, validation, controller, action, repository, response), with each file's code and a summary of what it does. A **With recommendations** toggle shows suggested new steps and suggested code changes.

And it maps **user journeys**: each feature step by step from the user's point of view (click, screen, system, third party), with branches for cancel, error and expired link, linked to the components and code flows that run each step.

The AI reads a summary of the map before touching the backend. When a task changes the flow (a new database, queue, external API or deploy), it proposes the change, you approve it on the page, and only then does it implement it, reporting progress in real time.

## Screenshots

The map shows components and connections. The button in the bottom-left corner switches between simplified mode (icons by type) and detailed mode (logos and technologies). The light and dark themes follow the system.

<p align="center">
  <img src="docs/screenshots/mapa-simplificado.png" alt="Map in simplified mode" width="49%">
  <img src="docs/screenshots/mapa-claro.png" alt="Map in the light theme" width="49%">
</p>

The **Com recomendações** (With recommendations) button, at the bottom right of the **Infraestrutura** tab, draws the suggested architecture over the current one: what comes in is dashed purple and what goes out is dashed red.

<p align="center">
  <img src="docs/screenshots/recomendacoes-mapa.png" alt="Map with recommendations, detailed mode" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/recomendacoes-mapa-simplificado.png" alt="Map with recommendations, simplified mode" width="49%">
  <img src="docs/screenshots/recomendacoes-lista.png" alt="Recommendations list with priority, effort and cost" width="49%">
</p>

Below the map are the lists of limits and dependency vulnerabilities. Clicking a limit highlights the affected component on the map.

<p align="center">
  <img src="docs/screenshots/limitacoes.png" alt="Limits list by severity" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/cves.png" alt="CVE list with the fixed version" width="100%">
</p>

The **Fluxo de código** (Code flow) tab draws one route at a time. Pick the route at the top; each step is a node with its file. Clicking a step opens its summary, the file and lines, and the code with syntax highlighting. Without inline code, `sd.py` reads the snippet from the file on disk, so the page follows the code.

<p align="center">
  <img src="docs/screenshots/fluxo-codigo.png" alt="Code flow of POST /api/orders: route, middlewares, validation, controller, action, repository and response" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/fluxo-codigo-arquivo.png" alt="Step panel with summary, file, linked component and code" width="100%">
</p>

The flow's **CVEs** list shows only the vulnerabilities of the packages its files import, directly or through their dependencies, and flags the affected step on the map.

The **Com recomendações** (With recommendations) toggle adds suggested steps (dashed purple, such as an idempotency middleware), marks steps whose code should change (blue, with *Atual* and *Sugerido* views) and the connections that go away (dashed red). Each recommendation has a button that copies a ready request, with the suggested code, to paste into the agent.

<p align="center">
  <img src="docs/screenshots/fluxo-codigo-recomendacoes.png" alt="Code flow with recommended steps" width="49%">
  <img src="docs/screenshots/fluxo-codigo-sugerido.png" alt="Current and suggested code of a step" width="49%">
</p>

The **Jornadas** (Journeys) tab draws one journey at a time, such as "delete client > confirm > delete in the database > back to the list". Each step shows who acts (user, screen, system, third party, decision, end), and the lines branch with short labels. Clicking a step opens its summary and links to the infrastructure component and to the code flow step that runs it; the code flow panel links back to the journeys that use it. With recommendations on, it shows missing steps (confirmation, warning, undo, notification), steps to change and lines that go away.

The map covers every area of the app, not only what shows up in the infrastructure: each journey lists the `areas` it covers, areas left out on purpose go in `journey_skip` with the reason, and `sd.py check` lists every feature folder (or Next.js route) without a journey.

> [!NOTE]
> The screenshot data comes from [`examples/`](examples) and is fictional. The page itself is in Portuguese for now.

> [!NOTE]
> Independent project. The skill uses only the Python 3 standard library.

## Try the demo

See the page with a fictional store (infrastructure, 4 code flows, 4 journeys and CVEs) without mapping a project:

```bash
git clone https://github.com/CarlosAllberto/system-design-skill
cd system-design-skill
python3 scripts/sd.py demo --open
```

If the skill is already installed, run the same command with the installed copy (in Claude Code, `python3 ~/.claude/skills/system-design/scripts/sd.py demo --open`) or, in a project you already mapped, `python3 .system-design/sd.py demo --open`.

The command copies [`examples/map.example.json`](examples/map.example.json) and [`examples/cves.example.json`](examples/cves.example.json) to a new temporary folder, builds the page and serves it at `http://localhost:4747/` (Ctrl+C stops it). It never touches your projects: no `AGENTS.md` or `.gitignore` is written. Options: `--port 4800` for another port, `--dir demo-sd` to keep the folder somewhere you choose (it must be new or empty) and `--no-serve` to only build. The folder also has `src/features/` folders, so `sd.py check` inside it shows the journey coverage check.

## Install

```bash
npx skills add CarlosAllberto/system-design-skill
```

The command installs the skill in the compatible agents you use. The repository is called `system-design-skill`, but the installed skill is called `system-design`, the name set in `SKILL.md`. Requirement: Python 3 (on Windows the command may be `python`).

## Updating

**Update the skill.** Run `npx skills add CarlosAllberto/system-design-skill` again. It fetches the latest version from GitHub.

**Bring the new version into a project you already mapped.** Ask the agent "update the system design of this project", or run:

```bash
python3 <skill path>/scripts/sd.py init
python3 .system-design/sd.py build
```

`init` only re-copies `sd.py` and the page. The map, flows, history and CVEs are kept. `build` warns when the project copy is older than the installed skill, and `python3 .system-design/sd.py version` shows the version.

**Re-read the project after the code changed outside the agent.** Ask the agent to resync the map (mode 5). To do it by hand, `python3 .system-design/sd.py check` lists what drifted from the code and `check --fix` fixes the line ranges of the flow steps. Infrastructure changes still go through the approval proposal. After dependency changes, run `sd.py cves` again.

## Usage

Ask the agent something like "map the system design of this project". The skill has 5 modes:

| Mode | When | What happens |
| --- | --- | --- |
| 1. Map an existing project | The project already has code | The AI reads the code, asks all its questions in one round and writes `map.json` with nodes, connections, limits, recommendations and the code flows of the main routes |
| 2. Design a new backend | New app, no backend yet | The target architecture and the planned code flows (with starter code) become a proposal with implementation tasks |
| 3. Propose before changing the flow | New component, database, queue, cache, external API, authentication or deploy | The AI registers the proposal and waits for you to approve it in the update tab |
| 4. Run the approved update | After approval | Each item goes through `waiting`, `in_progress` and `done`; at the end `finalize` updates the map |
| 5. Resync with the code | The code changed outside the agent, or after a skill update | The AI starts from the current map, runs `check`, fixes flow line ranges, proposes infrastructure changes for approval and refreshes the CVEs if dependencies changed |

To map only the code of one route, ask something like "map the code flow of api/users" or "show the code flow of POST /api/orders with recommendations".

Useful commands, from the project root:

```bash
python3 .system-design/sd.py serve --open
python3 .system-design/sd.py cves
python3 .system-design/sd.py build
python3 .system-design/sd.py check
python3 .system-design/sd.py version
```

To open the example map, run `sd.py demo` (see [Try the demo](#try-the-demo)).

## What init changes in your project

`sd.py init` creates the `.system-design/` folder and touches only this:

- **`AGENTS.md`:** adds a block between `<!-- system-design:start -->` and `<!-- system-design:end -->` with one conditional line ("if `.system-design/AI-MAP.md` exists, read it"). The rest of the file is not touched, and running `init` again duplicates nothing.
- **`CLAUDE.md`:** only removes the system-design block, if there is one. If the file does not import `AGENTS.md`, `init` warns you.
- **`.gitignore`:** adds `.system-design/`.

## Confidentiality

The `.system-design/` folder describes the project's architecture, limits and vulnerabilities. If it leaks, it becomes an attack roadmap.

- Do not commit it or paste its content into an issue, PR, public chat or external service. The generated `index.html` also embeds the code of the flow steps.
- `init` adds the folder to `.gitignore` and warns you if git already tracks any file in it.
- For backups, keep the folder somewhere private.

## What leaves your machine

Only this:

1. `sd.py cves` sends package names and versions to [OSV](https://osv.dev).
2. The page asks [Simple Icons](https://simpleicons.org) for logos by brand slug. To turn this off, set `"logos": false` in `project` in `map.json`.
3. The page asks Google Fonts for the Inter font.

No content from `map.json` (project names, limits, descriptions) is sent to third parties.

## Structure

```
system-design-skill/
├── SKILL.md          Instructions for the agent
├── scripts/sd.py     Lifecycle CLI (propose, approve, set, finalize, cves, check, serve, demo)
├── assets/viewer.html Map page
├── docs/screenshots/ README screenshots
├── references/       map.json schema, code flows, journeys, limits, recommendations, new app
└── examples/         Example map
```

## License

[MIT](LICENSE)
