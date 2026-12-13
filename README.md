<div align="center">

# 🧠 dot-agents

**Curated, minified personal agent skills and unified voice/code routers — symlinked from one source of truth.**

[![CI](https://github.com/w0rxbend/dot-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/w0rxbend/dot-agents/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/w0rxbend/dot-agents)](https://github.com/w0rxbend/dot-agents/releases)
[![Skills](https://img.shields.io/badge/skills-382%20vendored-blue)](docs/catalog.md)
[![Agents](https://img.shields.io/badge/agents-10%20supported-brightgreen)](#-supported-agents)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)](install.sh)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

[Quick Start](#-quick-start) · [How It Works](#-how-it-works) · [Voice & Code Gates](#-voice--code-gates) · [Skill Groups](#-skill-groups) · [Supported Agents](#-supported-agents) · [Maintain](#-maintain)

</div>

---

One clone. [dotbot-go](https://github.com/worxbend/dotbot-go) symlinks each skill and voice router into every agent already installed on the machine. This repository stays the single source of truth.

## ⚡ Quick Start

Requires **Git** and **Python 3.10+** on Linux or macOS. No extra Python packages and no `sudo`.

```sh
git clone https://github.com/w0rxbend/dot-agents.git ~/.dot-agents
~/.dot-agents/install
```

`install` runs `install.sh`, plans the symlink graph, and hands it to `dotbot-go`. If `dotbot` is not on `PATH`, the script downloads the pinned [dotbot-go v0.4.2](https://github.com/worxbend/dotbot-go/releases/tag/v0.4.2) binary into `~/.local/bin/dotbot` and verifies its SHA-256 (set `DOTBOT` to override).

```sh
# Update later
cd ~/.dot-agents && git pull --ff-only && ./install

# Inspect, preview, or remove managed links
./install check
./install install --dry-run
./install uninstall
```

> [!NOTE]
> Any existing regular file at a link destination is backed up to `~/.local/share/dot-agents/backup/<timestamp>/` first (override with `DOTAGENTS_BACKUP`). Restart active agents after installing.

## 🗺️ How It Works

```mermaid
flowchart LR
    Repo["dot-agents repo<br/>skills/ + instructions/VOICE.md"]
    Installer["./install<br/>(install.sh + dotbot-go)"]
    Shared["Shared Skills Root<br/>~/.agents/skills"]
    Agents["Agent Skill Dirs<br/>Claude · Codex · Pi · Hermes<br/>Cursor · Gemini · Copilot · OpenCode"]
    Voice["Always-On Voice Routers<br/>CLAUDE.md · AGENTS.md · SOUL.md<br/>voice.mdc · voice.md"]

    Repo --> Installer
    Installer --> Shared
    Installer --> Agents
    Installer --> Voice
```

## 🗣️ Voice & Code Gates

### Always-on voice

Every reply, PR description, review comment, code comment, commit message, and doc routes through three layered skills defined in [`instructions/VOICE.md`](instructions/VOICE.md). Their own opt-in gates are overridden by the router.

| Layer | Skill | Controls |
| --- | --- | --- |
| 🎯 Shape | [`i-have-adhd`](skills/voice/i-have-adhd) | Next action first, numbered steps, short lists. |
| 🪨 Words | [`caveman`](skills/voice/caveman) | Answer first, short sentences, no fluff or emoji. |
| ✂️ Size | [`ponytail`](skills/voice/ponytail) | Smallest complete change, plus what was skipped. |

### Code quality gates

Every code edit loads the first three gates plus the matching review and optimization skills from [`instructions/VOICE.md`](instructions/VOICE.md). The rest load only when the change matches.

| Skill | Scope |
| --- | --- |
| [`code-complete`](skills/workflow/code-complete) | Routine shape, names, data, control flow, trust-boundary checks. |
| [`clean-code-guard`](skills/workflow/clean-code-guard) | SOLID, DRY, KISS, YAGNI, swallowed errors, invented APIs. |
| [`code-perfection`](skills/workflow/code-perfection) | Zero known smells in changed lines; worxbend Scala style on Scala. |
| [`legacy-seams`](skills/workflow/legacy-seams) | Untested code: pin current behavior, open one seam, defer logic edits. |
| [`stability-patterns`](skills/backend/stability-patterns) | Remote calls, pools, queues, retries: isolate slow dependencies. |
| [`strategic-ddd`](skills/architecture/strategic-ddd) | Multiple models: record the context map, translate at boundaries. |
| [`refactoring-guru`](skills/workflow/refactoring-guru) | One named structural refactor. |
| [`architecture-patterns`](skills/architecture/architecture-patterns) | Layers, ports, or tactical DDD inside one context. |

## 📚 Skill Groups

**382 vendored skills** organized across 20 topic groups under [`skills/`](skills), plus **2 external local-only skills**. Browse the full grouped index in [`docs/catalog.md`](docs/catalog.md).

| | Group | Skills | Focus |
| --- | --- | ---: | --- |
| 🗣️ | [`voice`](docs/catalog.md#voice) | 14 | ADHD, caveman, ponytail, and caveman companions |
| 🧰 | [`workflow`](docs/catalog.md#workflow) | 46 | Planning, TDD, code review, commits, teaching, and code gates |
| 🏗️ | [`architecture`](docs/catalog.md#architecture) | 10 | System shape, design patterns, GRASP, sagas, strategic DDD |
| 🖥️ | [`backend`](docs/catalog.md#backend) | 10 | APIs, CLIs, service structure, stability bounds |
| 🤖 | [`agents`](docs/catalog.md#agents) | 4 | Agent memory, observability traces, self-scheduling |
| 📈 | [`ops`](docs/catalog.md#ops) | 6 | Performance engineering, incidents, app observability |
| 🔐 | [`security`](docs/catalog.md#security) | 12 | App/infra hardening, SAST audits, compliance, Vault |
| 🗄️ | [`data`](docs/catalog.md#data) | 11 | Relational/document/graph/vector/timeseries DBs, pipelines, analytics |
| ☁️ | [`platforms`](docs/catalog.md#platforms) | 26 | AWS, Azure, GCP, Docker, Kubernetes, Pulumi, GitHub Actions |
| 🎨 | [`frontend`](docs/catalog.md#frontend) | 19 | UI engineering, Astro, dashboards, mobile, accessibility |
| 🎮 | [`pixi`](docs/catalog.md#pixi) | 9 | PixiJS v8 scenes, assets, events, performance |
| 🐹 | [`go`](docs/catalog.md#go) | 46 | Go modules, concurrency, testing, Cobra/Viper, Samber/Uber libs |
| ☕ | [`scala`](docs/catalog.md#scala) | 9 | Scala collections, types, functional patterns, library hardening |
| 🧱 | [`mill`](docs/catalog.md#mill) | 14 | Mill builds, JVM/polyglot monorepos, VirtusLab Scala Stack |
| 🟣 | [`kotlin`](docs/catalog.md#kotlin) | 29 | Kotlin Multiplatform, Compose performance, JVM backend, Gradle |
| 🔤 | [`languages`](docs/catalog.md#languages) | 44 | Java, Kotlin, Python, Rust, Lua, Nim, Effect-TS, fp-ts, Bash |
| 🏠 | [`domain`](docs/catalog.md#domain) | 15 | worxbend repository context and project-specific skills |
| 🧑 | [`mattpocock`](docs/catalog.md#mattpocock) | 29 | Adapted Matt Pocock workflow and agent-authoring skills |
| 📗 | [`zio`](docs/catalog.md#zio) | 28 | ZIO docs authoring pipeline and ZIO core/HTTP routers |
| 🧬 | [`scala-zio`](docs/catalog.md#scala-zio) | 1 | Direct ZIO reference pack |

> [!TIP]
> `mattpocock`'s `code-review` shares a name with `workflow/code-review`. It links into Claude, Codex, Hermes, Cursor, Gemini, Copilot, and OpenCode, and is intentionally omitted from `~/.agents/skills` and Pi where hosts drop duplicates.

## 🔌 Supported Agents

Default `./install` always links `~/.agents/skills`, `~/.claude/skills`, and `~/.claude/CLAUDE.md`, plus every other agent whose config directory already exists on the machine. Override with `./install install --agents all` or `./install install --agents claude,hermes,grok`.

| Agent | Skills Directory | Voice Router | Notes |
| --- | --- | --- | --- |
| **Shared** (Codex, Pi, Grok, Kimi) | `~/.agents/skills` | — | Always linked |
| **Claude Code** | `~/.claude/skills` | `~/.claude/CLAUDE.md` | Always linked |
| **Codex** | `~/.codex/skills` | `~/.codex/AGENTS.md` | Respects `AGENTS.override.md` if present |
| **Hermes** | `~/.hermes/skills` | `~/.hermes/SOUL.md` | Backs up existing `SOUL.md` before linking |
| **OpenCode** | `~/.config/opencode/skills` | `~/.config/opencode/AGENTS.md` | Linked when config dir exists |
| **Cursor** | `~/.cursor/skills` | `~/.cursor/rules/voice.mdc` | Linked when `~/.cursor` exists |
| **Gemini CLI** | `~/.gemini/skills` | — | Linked when `~/.gemini` exists |
| **GitHub Copilot CLI** | `~/.copilot/skills` | — | Linked when `~/.copilot` exists |
| **Pi** | `~/.pi/agent/skills` | — | Linked when `~/.pi/agent` exists |
| **Grok** | reads `~/.agents/skills` | `~/.grok/rules/voice.md` | Voice router only |
| **Kimi Code** | reads `~/.agents/skills` | `~/.kimi-code/AGENTS.md` | Voice router only |

Bundled system skills shipped by Codex, Hermes, Claude, and Render stay with their respective agents and are not vendored here.

<details>
<summary><strong>📦 Local-only external skills (VirtusLab Scala Stack &amp; private context)</strong></summary>

VirtusLab `direct-style-scala` and `worxbend-private-repository-context` stay off Git and are linked only when already present on disk:

```sh
python3 scripts/install_vss.py
./install install --include-local
```

Details: [`docs/providers.md`](docs/providers.md) · Mill setup: [`docs/mill-skills.md`](docs/mill-skills.md) · Repo skill boundaries: [`docs/repository-skills.md`](docs/repository-skills.md).

</details>

## 🔧 Maintain

Validate checksums, metadata, symlinks, installer unit tests, and rendered `install.conf.yaml`:

```sh
just check
```

After adding or editing a skill under `skills/<group>/<name>/`:

```sh
python3 scripts/catalog.py
./install.sh render
just check
```

Do not copy another agent's bundled skills into this repository. Adapted skills retain their upstream licenses — see [`THIRD_PARTY.md`](THIRD_PARTY.md), [`SECURITY.md`](SECURITY.md), and [`LICENSE`](LICENSE).
