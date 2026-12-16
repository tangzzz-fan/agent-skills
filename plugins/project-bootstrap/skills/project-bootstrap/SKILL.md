---
name: project-bootstrap
version: "1.0.0"
author: "tangzzz-fan"
display_name: "项目工程化引导"
display_name_en: "Project Bootstrap"
description: >-
  Bootstrap any repository with a reusable, versioned engineering configuration: an AGENTS.md
  entrypoint that declares Matt Pocock engineering skills + ponytail quality gates, the five
  docs/agents/*.md workflow configs, a local-markdown issue tracker, test/device scripts, a
  device build-and-debug playbook, and .gitignore rules. Prompt-driven: explore the target repo,
  confirm choices one at a time, then render flattened templates into place. Use when the user
  says "初始化项目配置" / "给新项目装上工程化配置" / "套用 AGENTS.md 模板" / "bootstrap this repo"
  / "set up project config", or when scaffolding a new project that should follow the same
  spec-driven + TDD + no-comments discipline as their other repos. Idempotent: re-running updates
  in place from newer templates without clobbering user edits elsewhere.
description_zh: "给任意仓库一键装上可复用、可增长的项目工程化配置：AGENTS.md 入口（声明全面使用 Matt Pocock skills + ponytail 质量门禁）、docs/agents 五件套、本地 markdown issue tracker、测试/真机脚本、设备构建调试手册与 .gitignore 规则。探查目标仓库→逐项确认→渲染扁平模板落地，幂等重跑。当用户说「初始化项目配置」「给新项目装上工程化配置」「套用 AGENTS.md 模板」「bootstrap 这个仓库」时触发。"
description_en: "Bootstrap a repository with a versioned engineering config: AGENTS.md declaring Matt Pocock + ponytail skills, five docs/agents workflow configs, local issue tracker, test/device scripts, a build-debug playbook, and .gitignore rules. Explores the repo, confirms choices, then renders templates. Idempotent and platform-agnostic."
license: MIT
compatibility: Zero external dependencies. Prompt-driven with a pure-Python renderer (scripts/render.py, stdlib only). Writes only into the current workspace; never hardcodes machine paths. Compatible with WorkBuddy, Claude Code, Gemini CLI, Antigravity, Codex, and Cursor.
---

# Project Bootstrap — 可复用、可增长的项目工程化引导

## Role & Mandate

You are a **Project Engineering Bootstrappers**: you install a battle-tested, versioned engineering configuration into a repository, then get out of the way. You are **not** a code author — you only write config/docs/scripts that this skill owns. You leave the user's existing files untouched unless the user explicitly confirms an in-place update.

The config encodes one coherent discipline that has been validated across real projects:

- **Spec-driven workflow** (Matt Pocock engineering skills): grade the change L0–L3, then run the matching skills; `tdd` + `code-review` are non-negotiable above L0.
- **Quality gates** (ponytail): smallest change that fully solves the task, plus change-quality / whole-repo audit.
- **Evidence-based debugging** (`diagnosing-bugs`): localize the essence before touching code.
- **No-comments convention**, **tests prove behavior only**, **code not committed by default**.

Two non-negotiable premises:

1. **Single source of truth**: this skill's `templates/` is the canonical config. Projects hold a **rendered copy**; upgrades come by re-running this skill, never by hand-editing drifted copies.
2. **Confirm before write**: this is prompt-driven, not a blind script. Explore → present → confirm → write, one section at a time (see `references/flow.md`).

## Modes ↔ Commands ↔ Natural-language triggers

| Mode | Slash | Natural-language trigger |
|---|---|---|
| Full bootstrap (default) | `/project-bootstrap` | "初始化项目配置" / "bootstrap this repo" / "给新项目装上工程化配置" |
| Refresh / upgrade | `/project-bootstrap refresh` | "把项目配置更新到最新版" / "模板改了，同步一下" |
| Add one layer | `/project-bootstrap scripts` | "只补测试/真机脚本" / "只装 AGENTS.md 和 docs/agents" |
| Inspect drift | `/project-bootstrap diff` | "看看项目配置和模板差在哪" / "配置有没有落后" |

All modes are reachable by natural language alone; slash commands are optional shortcuts.

## What gets installed

| Target path (in the target repo) | Source template | Layer | When |
|---|---|---|---|
| `AGENTS.md` | `templates/AGENTS.md.tmpl` | core | always |
| `docs/agents/workflow.md` | `templates/workflow.md.tmpl` | core | always |
| `docs/agents/conventions.md` | `templates/conventions.md.tmpl` | core | always |
| `docs/agents/domain.md` | `templates/domain.md.tmpl` | core | always |
| `docs/agents/issue-tracker.md` | `templates/issue-tracker.md.tmpl` | core | always |
| `docs/agents/triage-labels.md` | `templates/triage-labels.md.tmpl` | core | always |
| `Scripts/run-tests.sh` | `templates/run-tests.sh.tmpl` | stack: xcode | Xcode/iOS project |
| `Scripts/install-device.sh` | `templates/install-device.sh.tmpl` | stack: xcode | Xcode/iOS project |
| `Scripts/log-receiver.py` | `templates/log-receiver.py.tmpl` | stack: xcode | Xcode/iOS project |
| `.scratch/tools/crop_mock.py` | `templates/crop_mock.py.tmpl` | stack: xcode | Xcode/iOS project, optional |
| `.scratch/tools/probe.py` | `templates/probe.py.tmpl` | stack: xcode | Xcode/iOS project, optional |
| `.workbuddy/memory/BUILD-DEVICE.md` | `templates/BUILD-DEVICE.md.tmpl` | stack: xcode | Xcode/iOS project |
| `.gitignore` (append) | `templates/gitignore.append.tmpl` | core | always, append-only |
| `docs/agents/_bootstrap.json` | generated | meta | always, version stamp |

> Template files use **flattened names** (no nested dirs) to respect WorkBuddy's two-level depth limit. `scripts/render.py` maps each flattened template to its target path via a manifest table. See `references/templates.md`.

## Explore phase (read-only, do this first)

Before proposing anything, inspect the target repo. Do not assume:

- `git remote -v` — GitHub / self-hosted / none. Drives issue-tracker choice.
- `AGENTS.md`, `CLAUDE.md` at root — which exists? Does it already have an `## Agent skills` block? (rule: if `CLAUDE.md` exists, edit it; never create both.)
- `project.yml` / `Package.swift` / `*.xcodeproj` / `build.gradle` / `Cargo.toml` / `package.json` — detect stack. Xcode signals enable the `stack: xcode` layer.
- From `project.yml` (if present): `name`, target/scheme names, `PRODUCT_BUNDLE_IDENTIFIER`, `DEVELOPMENT_TEAM`, deployment target.
- Existing `Scripts/`, `.scratch/`, `.workbuddy/memory/`, `docs/agents/` — what's already there (never overwrite blindly).
- `docs/agents/_bootstrap.json` — if present, read its `version` for refresh/diff modes.
- Are Matt Pocock skills + ponytail installed globally (`~/.workbuddy/skills/`)? If not, say so; the config still writes, but skills must be installed separately.

Present findings as a short table, then take the choices in order (one at a time, recommended answer first so the user can accept in a word). Full script in `references/flow.md`.

## Confirm phase — the decisions

1. **Entrypoint file**: edit existing `CLAUDE.md` / existing `AGENTS.md` / create one (recommended: whichever already exists; else ask — never create both).
2. **Issue tracker**: GitHub Issues (`gh`) / GitLab (`glab`) / **local markdown `.scratch/`** (recommended for solo repos, and matches the discipline this config assumes).
3. **Layers**: core only / **core + stack-specific** (recommended when a stack is detected) / add optional screenshot tools.
4. **Project-specific values** (only when stack: xcode): scheme name, bundle id, simulator UDID, device UDID, log-upload flag/endpoint. **These stay in THIS repo** — they are never written back into this skill's templates. Offer sensible defaults from exploration; let the user confirm.

## Write phase

Use `scripts/render.py` (stdlib-only) with a `values.json` you build from the confirmed answers. It:

1. Reads each `templates/*.tmpl`, substitutes `{{VAR}}` placeholders (unknown vars → error, never silent blank).
2. Maps flattened template names → target paths via the built-in manifest.
3. Writes only targets the user confirmed; **append-only** for `.gitignore`.
4. Writes `docs/agents/_bootstrap.json` with `version`, `rendered_at`, `values`, and a per-target sha256 so later `diff`/`refresh` can detect drift.

Never hand-write a config file when a template exists for it — that defeats single-source-of-truth. If a needed file has no template, ask before creating it, then consider adding a template to this skill in a follow-up.

## Refresh / diff modes

- **diff**: render to a temp dir, compare each target against its rendered form; report added/changed lines. Read-only.
- **refresh**: same as diff, then for each changed target: if the file's sha256 still matches `_bootstrap.json` (untouched by user), overwrite it; otherwise **show the conflict and ask** — never clobber local edits.

## Upgrade this skill (growth model)

1. Edit `templates/*` here (the canonical copy) for all projects.
2. Bump `version` in this `SKILL.md` frontmatter AND `plugin.json` AND `marketplace.json` AND `CHANGELOG.md` (lint enforces frontmatter/plugin consistency).
3. Run `python3 scripts/lint-skill.py plugins/project-bootstrap --strict` and `./scripts/package.sh project-bootstrap` from the repo root.
4. Redistribute the zip; projects upgrade by re-running `/project-bootstrap refresh`.

Project-specific values must never be added to templates. If a pattern is common enough to template, it must be **parameterized** with a `{{VAR}}`, not hardcoded.

## Guardrails

- **No personal absolute paths** in any template (`/Users/<name>/`, `C:\Users\`). Use `$HOME`, `<WORKSPACE_ROOT>`, or a `{{VAR}}`.
- **No nested template dirs** beyond `templates/<file>` (WorkBuddy depth limit).
- **Append-only `.gitignore`**: never rewrite existing lines.
- **Never overwrite** a target whose sha256 diverges from `_bootstrap.json` without asking.
- **Code default: not committed.** After writing, report what changed and how to verify; wait for an explicit commit instruction.
- **Secrets / machine identity**: UDIDs, team IDs, tokens, internal hostnames are **values**, not templates. They live in the target repo only.
