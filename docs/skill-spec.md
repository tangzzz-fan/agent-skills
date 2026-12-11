# WorkBuddy & 多平台 Agent Skill 适配与打包规范

本规范沉淀自 `career-coach` 的多平台实践，适用于后续所有面向 **WorkBuddy / Claude Code / Gemini CLI / Antigravity / Codex** 的 Agent Skill 开发与发布。

核心目标：**写一次核心 Skill，自动校验，一键打包分发到全部主流客户端，避免重复踩坑。**

---

## 1. 核心原则

1. **单一数据源（Single Source of Truth）**：Skill 的 `name` 与 `version` 以 `skills/<skill-name>/SKILL.md` 的 frontmatter 为唯一权威来源；打包脚本与安装脚本均从此处自动读取。
2. **Skill 目录 100% 自包含（Self-Contained）**：WorkBuddy 图形界面上传的 `.zip` 仅包含 `skills/<skill-name>/` 目录本身，不包含仓库根目录的 `commands/`、`docs/`、`settings.example.json` 等文件。
3. **全局安装、局部运行**：Skill 本体安装到各客户端的全局目录；运行时产生的任何状态与产物必须写入当前工作区内的隐藏状态目录（如 `.career-coach/`），**绝不移动、覆盖或重命名用户原有文件**。
4. **自然语言优先，斜杠命令增强**：所有核心模式必须在 `SKILL.md` 中完整定义并支持自然语言触发；`commands/*.md` 与 Gemini `.toml` 仅作为 CLI 快捷入口。

---

## 2. 推荐目录结构

### 单 Skill 仓库结构（当前仓库）

```text
<repo-root>/
├── .claude-plugin/
│   └── plugin.json              # Claude Code 插件清单（version 与 SKILL.md 保持一致）
├── commands/                    # 可选：Claude Code 斜杠命令 (*.md)
├── docs/
│   └── skill-spec.md            # 本规范文档
├── scripts/
│   ├── lint-skill.py            # WorkBuddy & 多平台发布前自动校验
│   ├── build-gemini-commands.py # 将 commands/*.md 编译为 Gemini CLI .toml
│   └── package.sh               # 一键校验 + 打包纯 Skill ZIP & CLI Bundle
├── skills/
│   └── <skill-name>/            # ✅ WorkBuddy 直接打包这一层，必须 100% 自包含
│       ├── SKILL.md             # 入口文档 + 完整元数据
│       ├── references/          # 按需加载的参考规则与预设
│       └── templates/           # 运行时初始化或输出用的模板
├── install.sh
├── uninstall.sh
└── README.md
```

### 多 Skill 合集仓结构（后续 Monorepo 推荐）

```text
<agent-skills-monorepo>/
├── .claude-plugin/
│   └── marketplace.json         # Claude Code Marketplace 索引（支持按需安装单个 Skill）
├── docs/
│   └── skill-spec.md
├── scripts/                     # 全仓共用一套校验/构建/打包工具链
│   ├── lint-skill.py
│   ├── build-gemini-commands.py
│   └── package.sh
└── plugins/
    └── <skill-name>/            # 每个 Skill 独立成包，目录结构与单仓一致
        ├── .claude-plugin/plugin.json
        ├── skills/<skill-name>/
        ├── commands/
        └── README.md
```

> `scripts/lint-skill.py` 与 `scripts/package.sh` 同时支持上述两种目录结构，迁入 Monorepo 后无需重写工具链。

---

## 3. `SKILL.md` Frontmatter 规范（WorkBuddy 必填字段）

标准 Agent Skills 仅要求 `name` 与 `description`，但 **WorkBuddy 上架/导入校验要求补齐完整双语元数据**。新建 Skill 时直接复制以下模板：

```yaml
---
name: your-skill-name
version: "1.0.0"
author: "tangzzz-fan"
display_name: "中文展示名称"
display_name_en: "English Display Name"
description: "Concise English summary + target platforms + trigger cues and slash commands."
description_zh: "中文核心价值说明（1-2 句）。当用户说「触发词1」「触发词2」「触发词3」或输入 /prefix-* 命令时触发。"
description_en: "Detailed English capability summary and trigger scenarios."
---
```

### 字段校验规则

| 字段 | 要求 | 说明 |
|---|---|---|
| `name` | 必填，`kebab-case` | 必须与所在目录名 `skills/<name>/` 完全一致（如 `career-coach`） |
| `version` | 必填，SemVer 字符串 | 如 `"1.0.0"`，建议使用双引号避免 YAML 解析为浮点数 |
| `author` | 必填 | 统一填写 GitHub ID（`tangzzz-fan`） |
| `display_name` | 必填，中文 | WorkBuddy 卡片显示的中文标题 |
| `display_name_en` | 必填，英文 | 英文展示标题 |
| `description` | 必填 | 通用 Agent 路由匹配描述，建议包含核心能力、适用平台与触发入口 |
| `description_zh` | 必填，含中文 | 中文详情与高频自然语言触发短语 |
| `description_en` | 必填，含英文 | 英文详情与触发场景 |

---

## 4. 自包含与跨平台红线 Checklist

发布前逐项确认（多数已由 `scripts/lint-skill.py` 自动检查）：

- [ ] **禁止越界引用**：`skills/<name>/` 内的所有 `.md` 文件不得通过 `../` 引用目录外部的文件（如根目录的 `settings.example.json`、`docs/`、`commands/`）。确需使用的配置片段应直接内联到 `references/`。
- [ ] **禁止硬编码本机路径**：不得出现 `/Users/<yourname>/`、`C:\Users\<yourname>\` 等个人绝对路径；使用 `$HOME`、`<WORKSPACE_ROOT>` 等占位符。
- [ ] **平台专属步骤必须显式隔离**：例如写入 `.claude/settings.json` 时，必须注明“仅在 Claude Code 环境中执行；WorkBuddy / Gemini CLI / Antigravity / Codex 直接跳过”。
- [ ] **自然语言触发全覆盖**：在 `SKILL.md` 开头提供「模式 ↔ 斜杠命令 ↔ 自然语言触发示例」对照表，确保不输入斜杠命令也能进入每一个子流程。
- [ ] **目录层级上限（WorkBuddy 硬限制）**：`skills/<name>/` 内**最多只允许一层子目录**（打包后结构为 `<name>/<二级目录>/<文件>`，例如 `templates/note.md`、`references/guide.md`、`scripts/tool.py`）。**严禁**出现 `assets/templates/note.md` 这类三级嵌套目录，否则 WorkBuddy 上传会直接报“目录层级超限”。
- [ ] **跨平台安全文件名**：模板或参考文件名不得包含 Windows 非法字符（`< > : " | ? *`），不得以空格或 `.` 结尾；中文文件名在打包时必须启用 UTF-8 标志位。
- [ ] **无隐藏垃圾文件**：Skill 目录内不包含 `.DS_Store`、`Thumbs.db`、`__pycache__`。

---

## 5. 各平台安装路径速查

| 平台 | 全局 Skill 目录 | 斜杠命令目录 | 触发方式 |
|---|---|---|---|
| **WorkBuddy (macOS/Linux)** | `~/.workbuddy/skills/<name>/` | 无（GUI 可直接上传 `.zip`） | 自然语言 |
| **WorkBuddy (Windows)** | `%APPDATA%\WorkBuddy\skills\<name>\` | 无（GUI 可直接上传 `.zip`） | 自然语言 |
| **Claude Code** | `~/.claude/skills/<name>/` | `~/.claude/commands/*.md` | `/cmd` + 自然语言 |
| **Gemini CLI** | `~/.gemini/skills/<name>/` | `~/.gemini/commands/*.toml` | `/cmd` + 自然语言 |
| **Antigravity** | `~/.gemini/antigravity/skills/<name>/` | 无 | 自然语言 |
| **Codex** | `~/.codex/skills/<name>/` | 无 | 自然语言 |

---

## 6. 校验与打包 SOP

### 发布前体检

```bash
# 校验仓库内所有 Skill（兼容单仓与未来 Monorepo）
python3 scripts/lint-skill.py

# 仅校验指定 Skill（CI 可加 --strict 将告警视为失败）
python3 scripts/lint-skill.py skills/career-coach --strict
```

### 一键打包

```bash
# 自动校验 + 读取 SKILL.md 中的 name/version 并打包
./scripts/package.sh

# 指定单个 Skill 打包（多 Skill 仓库下按需出包）
./scripts/package.sh career-coach

# 仅产出 WorkBuddy 上传用的纯 Skill ZIP
./scripts/package.sh career-coach --skill-only
```

### 打包产物说明

1. `dist/<name>-skill-v<version>.zip`
   - **用途**：直接上传至 **WorkBuddy** 技能管理（切勿解压），或导入支持 Agent Skills 标准的客户端。
   - **保障**：自动通过 `lint-skill.py` 校验、Python `zipfile` 写入 `0x800` UTF-8 标志位（Windows/macOS/Linux 中文不乱码）、自动剔除 `.DS_Store`、顶层路径固定为 `<name>/SKILL.md`。
2. `dist/<name>-cli-bundle-v<version>.zip`
   - **用途**：多平台全功能 CLI 安装包（含 `install.sh`、`uninstall.sh`、Claude `.md` 命令、预编译 Gemini `.toml` 命令及 `.claude-plugin/plugin.json`）。
