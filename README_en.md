> **Template repository**: click "Use this template" to create a new project, then run `project-init`. Initialization removes this note.

<p align="center"><a href="README.md">简体中文</a> · <a href="README_en.md">English</a></p>

<h1 align="center">{{PROJECT_NAME}}</h1>

<p align="center">{{ONE_LINE_POSITIONING}}</p>

## Overview

{{PROJECT_DESCRIPTION_EN}}

## Quick Start

> The commands below are filled in during project initialization. When the stack is undecided, write `TODO:` instead of keeping placeholders.

```bash
# Install dependencies
{{INSTALL_COMMAND}}

# Start
{{START_COMMAND}}

# Run tests
{{TEST_COMMAND}}
```

## Project Structure

```
.
├── .agents/
│   ├── hooks/                 Repository hygiene hooks
│   └── skills/                Agent skills
├── .github/                   CI and PR template
├── doc/
│   ├── system-design/         Design documents (authoritative source)
│   ├── system-develop/        Engineering docs (mechanisms, testing, regression, tech debt)
│   └── history-version/       Archived version documents
├── .editorconfig              Shared editor settings
├── AGENTS.md                  Agent working guide
├── CHANGELOG.md               Version history
└── README.md / README_en.md   Project documentation
```

## Documentation

| Document | Purpose |
|---|---|
| `doc/system-design/` | Design documents: data dictionary, page/interaction design, business flow/functional design, permission matrix/interface list |
| `doc/system-develop/` | Engineering docs: project mechanisms, testing strategy, regression checklist, tech debt |
| `doc/history-version/` | Archived implementation guides and test reports |
| `AGENTS.md` | Agent working guide |
| `CHANGELOG.md` | Version history |
| [Wiki](https://github.com/SpeakingBottle/Cocoa/wiki) | Project overview and operation guide (Chinese and English) |

## Development Workflow

1. Requirements and design: use the `system-design` skill to produce design documents and an implementation guide.
2. Version preparation: create a version branch, update the single source of the version number, and record changes in `CHANGELOG.md`.
3. Implementation: work through the implementation guide task by task, verify, and commit.
4. Verification and review: run layered tests, the regression checklist, and CI.
5. Release: tag, create a release, and merge into the default branch.
6. Archive: move documents into `doc/history-version/`, then update the CHANGELOG and README.

See `AGENTS.md` for details.

## Using This Template

> Delete this section after initialization.

1. Copy this template into a new project directory, or use GitHub's "Use this template".
2. Run the `project-init` skill in an AI session. It interviews you about the project, removes placeholders, determines which design artifacts apply, and deletes itself when finished.
3. Run the `system-design` skill to complete the first version's requirements and implementation guide.
4. Develop according to `AGENTS.md`.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
