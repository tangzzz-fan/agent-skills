# Agent Skills Collection (`tangzzz-fan/agent-skills`)

> 实用型、证据驱动、多平台原生兼容的开源 Agent Skills 合集。
> 原生适配 **WorkBuddy / Claude Code / Gemini CLI / Antigravity / Codex**。

---

## 技能目录（Skills Catalog）

### 职业发展与技术面试（`plugins/career-coach` / `plugins/interviewprepskill`）

| Skill | 版本 | 一句话介绍 | 触发方式 | 详细文档 |
|---|---|---|---|---|
| **career-coach（职业发展教练）** | `v2.0.1` | 证据驱动的优势挖掘 + 数据驱动的求职漏斗与资产沉淀闭环 | `/career-*` & 自然语言 | [README](plugins/career-coach/README.md) |
| **interviewprepskill（技术面试备战系统）** | `v1.1.1` | 7 专职角色协同的技术面试备战与落地性深度审计 + 零依赖技能矩阵引擎 | `/interviewprepskill` & 自然语言 | [README](plugins/interviewprepskill/README.md) |

### 工程研发与代码库掌控（`plugins/reclaim-codebase-control` / `plugins/project-bootstrap`）

| Skill | 版本 | 一句话介绍 | 触发方式 | 详细文档 |
|---|---|---|---|---|
| **project-bootstrap（项目工程化引导）** | `v1.0.0` | 给任意仓库一键装上可复用、可增长的工程化配置：AGENTS.md + docs/agents 五件套、本地 issue tracker、测试/真机脚本、构建调试手册与 .gitignore 规则；探查→确认→渲染，幂等升级，项目特定值不进模板 | `/project-bootstrap` & 自然语言 | [README](plugins/project-bootstrap/README.md) |
| **reclaim-codebase-control（代码库掌控恢复）** | `v0.4.2` | 面向 AI / vibe coding 项目的只读掌控审计框架（先考后讲复盘、证据链、坑与绕行台账、反证门禁与零依赖 linter） | 自然语言 | [README](plugins/reclaim-codebase-control/README.md) |

### 深度学习与知识库生长（`plugins/rapid-domain-mastery` / `plugins/wiki-gardener`）

| Skill | 版本 | 一句话介绍 | 触发方式 | 详细文档 |
|---|---|---|---|---|
| **rapid-domain-mastery（快速领域精通）** | `v1.1.0` | MIT 四阶段生成式学习冲刺教练，内置零依赖状态机强制「先学生、后教练」隔断，支持概念与编程双模式 | 自然语言 | [README](plugins/rapid-domain-mastery/README.md) |
| **wiki-gardener（知识库园丁）** | `v1.3.2` | 自生长 Markdown 知识库建库、吸附挂载、零依赖去重与健康体检 | 自然语言 | [README](plugins/wiki-gardener/README.md) |
| **domain-expert（领域专家）** | `v1.2.2` | 领域无关的专家执笔成文与结构化事实审稿 | 自然语言 | [README](plugins/wiki-gardener/README.md) |
| **setup-knowledge-skills（知识库技能包引导）** | `v1.4.0` | 多平台技能探测、vault 选定与安装后一次性引导 | 自然语言 | [README](plugins/wiki-gardener/README.md) |
| **review-reviser（审查修订助手）** | `v1.0.1` | 按领域专家审查报告逐条修订草稿并输出 finding 账本 | 自然语言 | [README](plugins/wiki-gardener/README.md) |
| **knowledge-quiz（知识库测验复习）** | `v1.0.2` | 基于已入库笔记逐题测验与确定性间隔复习追踪 | 自然语言 | [README](plugins/wiki-gardener/README.md) |
| **knowledge-map（知识结构与掌握地图）** | `v1.0.1` | 只读生成可追溯 Mermaid 知识结构图与个人掌握图 | 自然语言 | [README](plugins/wiki-gardener/README.md) |

> 更多围绕个人成长、决策复盘与深度工作的实用 Skill 持续更新中。

---

## 快速安装

### 方式 1：腾讯云 WorkBuddy（推荐，图形界面直传 `.zip`）

```bash
./scripts/package.sh career-coach --skill-only
```

将生成的 `dist/<skill-name>-skill-v<version>.zip`（**切勿解压**）直接上传至 WorkBuddy →「技能」→「添加技能 / 上传技能包」即可。

### 方式 2：多平台一键脚本安装

```bash
# 安装全部 Skill 到本机自动检测的客户端
./scripts/install.sh

# 按需安装单个 Skill 到指定平台
./scripts/install.sh career-coach --claude
./scripts/install.sh career-coach --gemini
./scripts/install.sh career-coach --workbuddy
./scripts/install.sh career-coach --antigravity
./scripts/install.sh career-coach --codex
```

### 方式 3：Claude Code 插件 / Marketplace

本仓库根目录包含 `.claude-plugin/marketplace.json`，每个 Skill 在 `plugins/<name>/` 下拥有独立的 `.claude-plugin/plugin.json`：

```bash
# 本地直接加载单个插件
claude --plugin-dir ./plugins/career-coach
```

---

## 仓库结构

```text
agent-skills/
├── .claude-plugin/
│   └── marketplace.json            # Claude Code Marketplace 索引
├── docs/
│   └── skill-spec.md               # WorkBuddy & 多平台适配与打包规范
├── scripts/
│   ├── lint-skill.py               # 发布前自动规范校验（元数据 + 自包含 + 跨平台卫生）
│   ├── build-gemini-commands.py    # Claude commands/*.md → Gemini CLI .toml 编译器
│   ├── package.sh                  # 一键校验并打包单个/全部 Skill（UTF-8 ZIP）
│   ├── install.sh                  # 多平台选择安装脚本
│   └── uninstall.sh                # 卸载脚本（不删除用户工作区数据）
└── plugins/
    └── career-coach/               # 独立自包含插件目录
        ├── .claude-plugin/plugin.json
        ├── skills/career-coach/    # WorkBuddy 直接打包这一层，100% 自包含
        ├── commands/               # 可选：斜杠命令定义
        └── README.md
```

---

## 新增一个 Skill 的标准流程

完整的 WorkBuddy 必填元数据、自包含红线与多平台写法见 [docs/skill-spec.md](docs/skill-spec.md)。

1. 在 `plugins/<new-skill>/skills/<new-skill>/` 下创建 `SKILL.md`（按规范填好双语元数据与自然语言触发词）。
2. 如需 CLI 斜杠命令，在 `plugins/<new-skill>/commands/` 下添加 `.md` 命令文件，并补充 `plugins/<new-skill>/.claude-plugin/plugin.json` 与根目录 `.claude-plugin/marketplace.json` 索引。
3. 运行全仓校验与一键打包：
   ```bash
   python3 scripts/lint-skill.py --strict
   ./scripts/package.sh <new-skill>
   ```

---

## 关于开发者（`tangzzz-fan`）

专注打造**可落地、可验证、可沉淀**的实用型 Agent Skills。相比一次性的 Prompt 问答，我更关注如何把真实高频场景（职业发展、决策复盘、个人工作流等）做成低摩擦、状态化、数据驱动的执行闭环。

- **设计原则**：不做情绪哄人的一次性提示词，只做有结构、有状态、能把过程沉淀为长期资产的工作流型 Skill。
- **工程坚持**：工作区隔离、不侵入用户原有文件、全局安装局部运行，原生兼容 WorkBuddy / Claude Code / Gemini CLI / Antigravity / Codex 等多平台生态。
- **许可证**：MIT License
