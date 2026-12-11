# Changelog

## v1.1.0 — 2026-12-11

### Added & Improved

- **多平台执行适配层（WorkBuddy / Claude Code / Gemini CLI / Antigravity / Codex / Cursor）**：
  - 补齐 WorkBuddy 规范双语 Frontmatter 元数据（`version` / `author` / `display_name` / `display_name_en` / `description_zh` / `description_en`）。
  - 新增 `Multi-Platform Execution Adapter`：支持子 Agent 的宿主走原生多 Agent 隔离模式，单会话宿主（如 WorkBuddy / Gemini CLI / Codex / Cursor）自动切换为「严格角色隔离模式（Strict Persona-Isolated Role Mode）」，不再因缺少 `Agent` / `worktree` 工具而卡壳。
- **零依赖确定性技能矩阵引擎（`scripts/matrix_engine.py`）**：
  - 纯 Python 3 标准库实现，提供 `init`（含 `--force` 自动归档备份）、`score`（确定性优先级评分 + 虚假自信警报）、`update`（原子落盘 + 置信度 `[0.0, 1.0]` 钳制 + 冷却日期精确计算）、`stats` 与 `next-session` 子命令，彻底消除 LLM 心算漂移与 JSON 损坏风险。
- **技术栈去偏见化（全工程方向通用）**：
  - 移除 `preferred_language: "Swift"` 与 `iOS-specific` 硬编码及个人目标公司示例，默认从简历/JD 自动推断主语言与平台运行时，原生覆盖后端、前端、客户端、算法与全栈工程面试。
- **同日多次训练防覆盖**：
  - 支持 `sessions/YYYY-MM-DD/` 顺延至 `sessions/YYYY-MM-DD-02/`，一天内多次模拟面试不再互相覆盖记录。

## v1.0.0 — 2026-06-12

### Added

**多 Agent 面试备战系统初始化**

- 7 个专职 Agent 协同工作：Knowledge Archaeologist（知识考古员）→ Gap Analyzer（薄弱点分析师）→ Question Generator（出题官）→ Mock Interviewer（压力面试官）→ Solution Architect（方案设计师）→ Session Recorder（复盘记录员）→ Brainstorm Coach（决策教练）
- SKILL.md 主编排文件（660 行），自包含所有 Agent 定义
- Init & Onboarding 首次引导流程：自动检测未初始化 workspace → 创建数据目录 → 收集简历/JD → 路由到 Knowledge Archaeologist
- Read-Only 复盘模式：查看历史报告不修改 skill-matrix.json
- Behavioral Mode 完整工作流：Question Generator (behavioral) → Mock Interviewer (behavioral) → Session Recorder
- 落地性（Implementation Depth）审计系统：每个 Agent 在各自环节注入实现深度校验，区分"能讲概念"和"能写代码"
- Skill Matrix 自适应规则引擎：confidence 动态调整、cooldown、maintenance mode、avoidance risk 追踪
- Communication Model 文档：明确 Orchestrator prompt-injection 模式，worktree 隔离安全性说明
- README.md：安装指南、数据格式建议（推荐 Markdown，不推荐 PDF/DOCX）、5 层准确性机制分析
- TESTING.md：4 层测试体系（契约单元 → 集成 → 边界异常 → 压力模糊），含完整种子数据模板和测试记录模板

### Design Principles

- 角色边界硬隔离：NEVER 指令层级 + Agent 间反向约束
- 数据 Schema 作为跨 Agent 契约：JSON/Markdown 模板约束输入输出
- 确定性计算嵌入 LLM 流程：优先级公式、追问强度、矩阵更新均为硬编码规则
- 单通道数据流：所有 Agent 读写同一个 skill-matrix.json，防止幻觉累积
- Read-Only 模式防状态漂移：同一输入重复触发不导致数值漂移
