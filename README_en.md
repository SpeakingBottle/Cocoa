> **Template repository**: click "Use this template" to create a new project, then run `project-init`. Initialization rewrites this README for your project.

<p align="center"><img src="assets/icon.svg" width="104" height="104" alt="Cocoa"></p>

<p align="center"><a href="README.md">简体中文</a> · <a href="README_en.md">English</a></p>

<h1 align="center">Cocoa</h1>

<p align="center">A project template for AI-assisted development: requirements, design, implementation, verification, and release each have their place.</p>

## Overview

Cocoa is a project template for AI-assisted development. It is stack-agnostic and ships no business code; instead it turns the conventions, document structure, version workflow, and quality gates for long-term collaboration between people and AI agents into a reusable skeleton.

- **Documents are the source of truth**: business semantics live in `doc/system-design/`; code and documents stay in sync.
- **Staged gates**: requirements, design, implementation, verification, release, and archive proceed stage by stage, each confirmed before the next.
- **Automate what can be checked**: recurring issues become hooks or CI checks instead of long-lived review notes.
- **Every version leaves a trail**: each release has an implementation guide, a test report, and archive records.
- **One unreleased version at a time**: do not start work on the next version until the current one is fully released (tag, GitHub Release, merged into the default branch) and archived. Finished-but-unreleased versions must never pile up behind new work.

Suitable for any software project — web, API, CLI, desktop, data pipeline, games. Not intended for one-off scripts or throwaway prototypes.

## Quick Start

1. Click **Use this template** on GitHub, or copy this repository.
2. Run the `project-init` skill in an AI session in the new project: it interviews you about the project, clears placeholders, decides which design artifacts apply, and rewrites `README`, `AGENTS.md`, `CHANGELOG.md`, and `LICENSE` for your project, then deletes itself.
3. Run the `system-design` skill to complete the first version's requirements analysis and implementation guide.
4. Develop version by version according to `AGENTS.md`.

> After a new project is created from this template, CI stays red until `build-test` in `.github/workflows/ci.yml` is replaced with the project's own build and test commands. This is deliberate: an unconfigured CI should not look green.

## Project Structure

```
.
├── .agents/
│   ├── hooks/                 Repository hygiene hooks
│   └── skills/                Agent skills (project-init, system-design)
├── .github/                   CI and PR template
├── assets/                    Repository icon (SVG / PNG)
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
| `CHANGELOG.md` | Version history (the template's own versions are in [Releases](https://github.com/SpeakingBottle/Cocoa/releases)) |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guide: local checks, commits, and release flow |
| [Wiki](https://github.com/SpeakingBottle/Cocoa/wiki) | Project overview and operation guide (Chinese and English) |

## Development Workflow

1. Requirements and design: use the `system-design` skill to produce design documents and an implementation guide.
2. Version preparation: first confirm the previous version is fully released and archived; then create a version branch, update the single source of the version number, and record changes in `CHANGELOG.md`.
3. Implementation: work through the implementation guide task by task, verify, and commit.
4. Verification and review: run layered tests, the regression checklist, and CI.
5. Release: tag, create a release, and merge into the default branch.
6. Archive: move documents into `doc/history-version/`, then update the CHANGELOG and README.

See `AGENTS.md` for details.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
