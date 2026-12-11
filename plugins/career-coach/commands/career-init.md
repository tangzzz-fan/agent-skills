---
description: Initialize the current folder as a Career Coach workspace. Tailors starter plans to your search mode (employed/full-time) and role family without moving your existing files.
argument-hint: (optional) e.g. "在职 产品" / "脱产 技术含算法" / "/Users/andy"
---

You are setting up the Career Coach environment for the user. This is a one-time initialization — it is NOT a coaching session. Do NOT invoke the career-coach skill persona. Work directly with Bash, Write, and Read tools.

**Workspace rule**: the current working directory is the user's job-search workspace. Do not write to `~/career-plan/`. Keep all system files inside `.career-coach/`, and leave the user's visible resume/JD files where they already are.

**Your task, in order**:

## Phase 1: Resolve identity, workspace, and user profile

1. Run `whoami` to get `$USER`, and run `printf '%s' "$HOME"` to get `$HOME_DIR`.
   - If `$ARGUMENTS` contains an absolute path starting with `/`, use it as `$HOME_DIR`.
2. Run `pwd` and store it as `$WORKSPACE`.
3. Resolve the two lightweight profile parameters (`search_mode` and `role_family`):
   - Check if `$ARGUMENTS` already mentions them (e.g., `在职`/`脱产`, `算法`/`工程`/`前端`/`后端`/`产品`/`设计`/`运营`/`销售`/`管理`).
   - If `.career-coach/workspace.json` already exists and has a `profile`, preserve it.
   - Otherwise, if either parameter is missing, ask the user **one concise 2-line question** before generating starter files:

```text
初始化前确认 2 项（10 秒，用于生成贴合你作息与岗位的计划模板）：
1. 求职状态：[A] 脱产全职求职  [B] 在职看机会
2. 岗位类型：[1] 技术·含算法/系统设计  [2] 技术·偏工程/前端/业务/数据  [3] 产品/设计/增长  [4] 运营/市场/销售/解决方案  [5] 技术/业务管理岗
（直接回复如 "B3" 或 "A1" 即可）
```

Map the answers to:
- `search_mode`: `A` → `full_time`（脱产求职） | `B` → `employed`（在职看机会）
- `role_family`:
  - `1` → `tech_algo`（技术·含算法/系统设计）
  - `2` → `tech_general`（技术·偏工程/前端/业务/数据）
  - `3` → `product_design`（产品/设计/增长）
  - `4` → `business_ops`（运营/市场/销售/解决方案）
  - `5` → `management`（管理岗/团队负责人）

4. Print:

```text
🔍 当前用户: $USER ($HOME_DIR)
📁 当前工作区: $WORKSPACE
⚙️ 适配画像: {SEARCH_MODE_LABEL} · {ROLE_FAMILY_LABEL}
```

## Phase 2: Survey what already exists

Check each of these paths and report status (exists / missing):
- `.career-coach/workspace.json`
- `.career-coach/个人优势画像.md`
- `.career-coach/求职策略与定位.md`
- `.career-coach/求职执行计划.md`
- `.career-coach/tracking/每日状态.md`
- `.career-coach/tracking/漏斗记录表.md`
- `.career-coach/tracking/周复盘记录.md`
- `.claude/settings.json`

Use `Bash(test -f <path> && echo "EXISTS" || echo "MISSING")` for each.

## Phase 3: Create directories

Create these directories if missing:
- `.career-coach/`
- `.career-coach/tracking/`
- `.career-coach/archive/raw/`
- `.claude/`

Do NOT create `profile/` by default.

## Phase 4: Create workspace marker

If `.career-coach/workspace.json` does not exist, write:

```json
{
  "workspace_version": 2,
  "workspace_root": ".",
  "state_dir": ".career-coach",
  "created_at": "{{TODAY}}",
  "profile": {
    "search_mode": "{{SEARCH_MODE}}",
    "role_family": "{{ROLE_FAMILY}}"
  },
  "diagnostic_file_patterns": {
    "resumes": ["简历-*.md", "简历-*.pdf", "resume-*.*"],
    "jds": ["JD-*.md", "jd-*.*"],
    "stories": ["项目故事库.md", "*述职*.md", "*总结*.md"],
    "feedback": ["面试反馈-*.md", "*面经*.md", "*复盘*.md"]
  },
  "file_map": {}
}
```

Replace `{{TODAY}}` with today's date from `date +%Y-%m-%d`, and replace `{{SEARCH_MODE}}` and `{{ROLE_FAMILY}}` with the resolved values from Phase 1.

## Phase 5: Write tailored starter documents (only if missing)

Template priority (use the first existing directory):
1. `$HOME_DIR/.claude/skills/career-coach/templates/<name>`
2. `$HOME_DIR/.gemini/skills/career-coach/templates/<name>`
3. `$HOME_DIR/.workbuddy/skills/career-coach/templates/<name>`
4. `$HOME_DIR/.gemini/antigravity/skills/career-coach/templates/<name>`
5. `./skills/career-coach/templates/<name>` (repo-development fallback)
6. minimal built-in fallback if template file is unavailable

For each file below: if missing, create it by copying the template and substituting the placeholders from the preset tables below. If it already exists, preserve it and mark as `⏭️`.

Write to:
- `.career-coach/个人优势画像.md`
- `.career-coach/求职策略与定位.md`
- `.career-coach/求职执行计划.md`
- `.career-coach/tracking/每日状态.md`
- `.career-coach/tracking/漏斗记录表.md`
- `.career-coach/tracking/周复盘记录.md`

### Preset Substitution Tables

#### A. By `search_mode`

**`full_time`（脱产求职）**:
- `{{SEARCH_MODE_LABEL}}`: `脱产求职`
- `{{TARGET_APPLY}}`: `100`
- `{{TARGET_REPLY}}`: `25`
- `{{TARGET_INTERVIEW}}`: `4`
- `{{TARGET_ROUND2}}`: `2`
- `{{ROUND2_START_NOTE}}`: `第 3 周起评估`
- `{{TARGET_STORIES}}`: `8`
- `{{G1_CONDITION}}`: `连续 2 周新增约面 < 3`
- `{{G2_CONDITION}}`: `第 6 周约面率仍无改善`
- `{{G2_ACTION}}`: `开放第二目标城市，薪资预期下调 15–20%`
- `{{G3_CONDITION}}`: `现金 ≤ 3 个月生活费`
- `{{G3_ACTION}}`: `接受任何合格 offer，先止血`
- `{{G3_INIT_STATUS}}`: `⏳ 待评估`
- `{{G3_NOTE}}`: `需手动告知当前现金状态`
- `{{G5_CONDITION}}`: `连续 3 天以上未执行`
- `{{TIME_BLOCKS_TABLE}}` (for `求职执行计划.md`):
```md
| 时间 | 动作 |
|------|------|
| 09:00–09:30 | 启动：更新漏斗表 + 写下今日 3 件事 |
| 09:30–11:30 | 投递黄金档：≥20 定向沟通/内推 |
| 11:30–12:30 | 跟进清零：全部回复、约面敲时间 |
| 14:00–16:00 | 面试弹药：一条经历 → 五层故事（绑定核心优势） |
| 16:00–17:30 | 岗位专项打磨（按当周阶段清单） |
| 19:30–21:00 | 复盘/深度准备（可选） |
| 21:00–21:15 | 晚间签退：记录漏斗数字 + 明日调整一句 |
```
- `{{DAILY_TIME_BLOCKS_TABLE}}` (for `每日状态.md`): same rows with a third `完成` column.
- `{{CONSTRAINT_SECTION}}`:
```md
- **月均生活费**：🔧
- **当前可用现金**：🔧
- **可支撑月数**：🔧
```

**`employed`（在职看机会）**:
- `{{SEARCH_MODE_LABEL}}`: `在职看机会`
- `{{TARGET_APPLY}}`: `25`
- `{{TARGET_REPLY}}`: `6`
- `{{TARGET_INTERVIEW}}`: `2`
- `{{TARGET_ROUND2}}`: `1`
- `{{ROUND2_START_NOTE}}`: `第 4 周起评估`
- `{{TARGET_STORIES}}`: `5`
- `{{G1_CONDITION}}`: `连续 3 周新增约面 < 2（或回复率持续 < 15%）`
- `{{G2_CONDITION}}`: `第 8 周目标岗仍无突破`
- `{{G2_ACTION}}`: `复盘定位假设，扩大目标公司池或调整切入赛道（不盲目降薪跳坑）`
- `{{G3_CONDITION}}`: `达到自设离职窗口/忍耐红线（无现金止血压力可填 N/A）`
- `{{G3_ACTION}}`: `触发策略复盘或放宽非核心条件`
- `{{G3_INIT_STATUS}}`: `⚪ N/A（在职）`
- `{{G3_NOTE}}`: `在职无现金止血压力；如需设置离职窗口期可手动启用`
- `{{G5_CONDITION}}`: `连续 5 天以上未推进（或整周 0 动作）`
- `{{TIME_BLOCKS_TABLE}}` (for `求职执行计划.md`):
```md
| 时段 | 动作 |
|------|------|
| 通勤/午休（20min） | 精准投递 3–5 家目标岗 + 清零猎头/内推回复 |
| 晚间专注档（60–90min，每周 3–4 次） | 打磨一条五层故事（绑定核心优势）或做岗位专项训练 |
| 睡前（5min） | 晚间签退：记录漏斗数字 + 明日最小动作一句 |
| 周末（2–3h） | 集中安排面试复盘 + 周六 `/career-review` |
```
- `{{DAILY_TIME_BLOCKS_TABLE}}` (for `每日状态.md`): same rows with a third `完成` column.
- `{{CONSTRAINT_SECTION}}`:
```md
- **当前状态**：在职看机会（无现金止血压力）
- **目标离职窗口 / 忍耐红线（可选）**：🔧（例如：6 个月内跳出 / 无硬截止期填 N/A）
- **跳槽底线（最低涨幅或核心诉求）**：🔧（例如：不低于现薪 / 涨幅 ≥ 15% / 必须避开能量红线）
```

#### B. By `role_family`

| `role_family` | `{{ROLE_FAMILY_LABEL}}` | `{{IRON_LAW_2_TITLE}}` | `{{IRON_LAW_2_DESC}}` | `{{W2_AMMO_TARGET}}` |
|---|---|---|---|---|
| `tech_algo` | `技术·含算法/系统设计` | `不因算法/白板恐惧拒面` | `不再因算法或系统设计恐惧主动放弃面试机会，把实战当免费诊断，定向补齐` | `五层故事 ×5 + 算法/系统设计高频题 ×20` |
| `tech_general` | `技术·偏工程/前端/业务/数据` | `不因深挖追问/实战排障拒面` | `架构取舍、底层原理与工程排障都是可修复短板，不因怕被问深而弃面` | `五层故事 ×5 + 核心技术原理/场景设计题 ×10` |
| `product_design` | `产品/设计/增长` | `不因白板题/作品集质疑拒面` | `业务拆解、指标归因与方案推演都是可修复短板，不因怕被挑战而弃面` | `五层故事 ×5 + 作品集/业务指标拆解案例 ×3` |
| `business_ops` | `运营/市场/销售/解决方案` | `不因数据复盘/方案模拟拒面` | `漏斗量化、ROI 拆解与客户异议演练都是可修复短板，拒绝凭感觉硬聊或弃面` | `五层故事 ×5 + 增长打法/客户案例复盘 ×3` |
| `management` | `管理岗/团队负责人` | `不因组织/战略追问拒面` | `梯队搭建、跨部门博弈与拿结果机制都是可修复短板，拒绝只讲个人执行或弃面` | `业务+组织双视角故事 ×5 + 管理决策案例 ×3` |

Leave all remaining `🔧` placeholders untouched for user input. Replace `{{TODAY}}` with today's date (`YYYY-MM-DD`).

## Phase 6: Bootstrap local Claude settings (Claude Code only)

If running inside **Claude Code**, check for a settings example file in this order (otherwise skip Phase 6 cleanly):
1. `$HOME_DIR/.claude/settings.example.json`
2. `./settings.example.json`

If found:
1. Read the file
2. Replace `HOME_DIR` with `$HOME_DIR` (also replace legacy `YOUR_USERNAME` with `$USER` if present)
3. Replace `WORKSPACE_PATH` with the absolute path from Phase 1 `$WORKSPACE`
4. If `.claude/settings.json` does NOT exist, write the substituted JSON to `.claude/settings.json`
5. If `.claude/settings.json` already exists, do NOT overwrite it. Preserve the file and instead print the substituted JSON for manual merge
6. Explain the permissions briefly:
   - `Read($WORKSPACE/**)` — 读取工作区内的简历、JD、面试反馈和系统文件
   - `Write($WORKSPACE/.career-coach/**)` — 只把系统状态和优势画像写进隐藏目录
   - `Write($WORKSPACE/.claude/**)` — 写入当前工作区的 Claude 设置

If no settings example file is found, tell the user to manually configure permissions per the README and list the required permission entries.

## Phase 7: Final checklist

Print:

```text
═══════════════════════════════════
  Career Coach 工作区初始化完成
═══════════════════════════════════

适配画像：{SEARCH_MODE_LABEL} · {ROLE_FAMILY_LABEL}

工作区：
  {✅/⏭️} .career-coach/workspace.json
  {✅/⏭️} .career-coach/tracking/
  {✅/⏭️} .career-coach/archive/raw/
  {✅/⏭️} .claude/settings.json

定位与优势文件：
  {✅/⏭️} .career-coach/个人优势画像.md
  {✅/⏭️} .career-coach/求职策略与定位.md
  {✅/⏭️} .career-coach/求职执行计划.md

执行追踪文件：
  {✅/⏭️} .career-coach/tracking/每日状态.md
  {✅/⏭️} .career-coach/tracking/漏斗记录表.md
  {✅/⏭️} .career-coach/tracking/周复盘记录.md

═══════════════════════════════════

🧭 推荐第一步（10–15 分钟，最值钱的一步）：
1. 运行 `/career-discover` —— 教练会结合你现有的简历/项目资料 + 4 轮深度追问，帮你挖出真正有溢价的核心长板，生成 `个人优势画像.md`，并可自动帮你填好 `求职策略与定位.md`（无需对着占位符硬想）
2. 检查 `.career-coach/求职执行计划.md`（已按你的状态与岗位生成默认底线与作息，微调 `🔧` 处即可）
3. 把你的简历、JD、项目故事库、面试反馈留在当前工作区可见层（无需改名）
4. 准备就绪后，运行 `/career-checkin` 开启第一天执行
```

For each file, use ✅ if you created it, ⏭️ if it already existed.

Close with: `先挖长板再开跑。推荐立即运行 /career-discover 找到你的核心优势定位（若定位已完全清晰，也可直接运行 /career-checkin）。`

## Guardrails

- NEVER overwrite existing files.
- This is setup, not coaching. Do NOT invoke the career-coach skill persona.
- Do NOT move, rename, or rewrite the user's existing resume/JD files.
- Do NOT create `~/career-plan/`.
- Do NOT create `profile/` by default.
- `archive/` stays empty until `/career-closeout`.
- Keep output concise — the user wants a ready workspace, not a tutorial.

$ARGUMENTS
