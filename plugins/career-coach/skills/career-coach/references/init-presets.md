# 工作区初始化规范与画像预设（多平台通用）

> 本参考文件供所有平台（Claude Code、Gemini CLI、WorkBuddy、Antigravity、Codex 等）在执行「初始化求职工作区」或 `/career-init` 时读取使用。

---

## 一、初始化流程（一次性设置，非教练模式）

1. **确认当前工作区目录**：以当前打开的项目/资料文件夹为 `WORKSPACE_ROOT`。不创建 `~/career-plan/`，不移动、不改名、不改写用户现有简历/JD/面试反馈文件。
2. **确认 2 项适配画像（10 秒快选）**：若 `.career-coach/workspace.json` 已存在且包含 `profile`，保留原值；若用户已在指令中说明（如“在职 产品”），直接采用；否则只问一次：

```text
初始化前确认 2 项（10 秒，用于生成贴合你作息与岗位的计划模板）：
1. 求职状态：[A] 脱产全职求职  [B] 在职看机会
2. 岗位类型：[1] 技术·含算法/系统设计  [2] 技术·偏工程/前端/业务/数据  [3] 产品/设计/增长  [4] 运营/市场/销售/解决方案  [5] 技术/业务管理岗
（直接回复如 "B3" 或 "A1" 即可）
```

映射规则：
- `search_mode`：`A` → `full_time`（脱产求职） | `B` → `employed`（在职看机会）
- `role_family`：
  - `1` → `tech_algo`（技术·含算法/系统设计）
  - `2` → `tech_general`（技术·偏工程/前端/业务/数据）
  - `3` → `product_design`（产品/设计/增长）
  - `4` → `business_ops`（运营/市场/销售/解决方案）
  - `5` → `management`（管理岗/团队负责人）

3. **创建目录**（如不存在）：
   - `.career-coach/`
   - `.career-coach/tracking/`
   - `.career-coach/archive/raw/`
4. **写入 `.career-coach/workspace.json`**（若不存在，绝不覆盖已有文件）：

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

5. **按画像渲染 starter 模板**（从本技能目录的 `templates/<文件名>` 读取，绝不覆盖已存在文件）：
   - `.career-coach/个人优势画像.md`
   - `.career-coach/求职策略与定位.md`
   - `.career-coach/求职执行计划.md`
   - `.career-coach/tracking/每日状态.md`
   - `.career-coach/tracking/漏斗记录表.md`
   - `.career-coach/tracking/周复盘记录.md`
6. **平台专属权限配置（仅 Claude Code）**：
   - 若当前运行在 Claude Code 环境且工作区尚无 `.claude/settings.json`，写入以下权限配置（将 `HOME_DIR` 替换为 `$HOME`，`WORKSPACE_PATH` 替换为当前工作区绝对路径；若已存在则保留原文件、不覆盖）：
     ```json
     {
       "permissions": {
         "allow": [
           "Read(/HOME_DIR/.claude/skills/**)",
           "Read(/HOME_DIR/.claude/**)",
           "Read(WORKSPACE_PATH/**)",
           "Write(WORKSPACE_PATH/.career-coach/**)",
           "Write(WORKSPACE_PATH/.claude/**)"
         ]
       }
     }
     ```
   - 在 Gemini CLI / WorkBuddy / Antigravity / Codex 等非 Claude Code 环境中，直接跳过此步。
7. **收尾引导**：打印创建清单，并优先引导用户立即进入**模式零 · 优势挖掘与定位**（说“帮我挖掘我的优势”或运行 `/career-discover`）。

---

## 二、按 `search_mode` 的预设替换表

### `full_time`（脱产求职）
- `{{SEARCH_MODE_LABEL}}`：`脱产求职`
- `{{TARGET_APPLY}}`：`100`
- `{{TARGET_REPLY}}`：`25`
- `{{TARGET_INTERVIEW}}`：`4`
- `{{TARGET_ROUND2}}`：`2`
- `{{ROUND2_START_NOTE}}`：`第 3 周起评估`
- `{{TARGET_STORIES}}`：`8`
- `{{G1_CONDITION}}`：`连续 2 周新增约面 < 3`
- `{{G2_CONDITION}}`：`第 6 周约面率仍无改善`
- `{{G2_ACTION}}`：`开放第二目标城市，薪资预期下调 15–20%`
- `{{G3_CONDITION}}`：`现金 ≤ 3 个月生活费`
- `{{G3_ACTION}}`：`接受任何合格 offer，先止血`
- `{{G3_INIT_STATUS}}`：`⏳ 待评估`
- `{{G3_NOTE}}`：`需手动告知当前现金状态`
- `{{G5_CONDITION}}`：`连续 3 天以上未执行`
- `{{TIME_BLOCKS_TABLE}}`（`求职执行计划.md`；`每日状态.md` 额外多一列 `完成`）：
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
- `{{CONSTRAINT_SECTION}}`：
```md
- **月均生活费**：🔧
- **当前可用现金**：🔧
- **可支撑月数**：🔧
```

### `employed`（在职看机会）
- `{{SEARCH_MODE_LABEL}}`：`在职看机会`
- `{{TARGET_APPLY}}`：`25`
- `{{TARGET_REPLY}}`：`6`
- `{{TARGET_INTERVIEW}}`：`2`
- `{{TARGET_ROUND2}}`：`1`
- `{{ROUND2_START_NOTE}}`：`第 4 周起评估`
- `{{TARGET_STORIES}}`：`5`
- `{{G1_CONDITION}}`：`连续 3 周新增约面 < 2（或回复率持续 < 15%）`
- `{{G2_CONDITION}}`：`第 8 周目标岗仍无突破`
- `{{G2_ACTION}}`：`复盘定位假设，扩大目标公司池或调整切入赛道（不盲目降薪跳坑）`
- `{{G3_CONDITION}}`：`达到自设离职窗口/忍耐红线（无现金止血压力可填 N/A）`
- `{{G3_ACTION}}`：`触发策略复盘或放宽非核心条件`
- `{{G3_INIT_STATUS}}`：`⚪ N/A（在职）`
- `{{G3_NOTE}}`：`在职无现金止血压力；如需设置离职窗口期可手动启用`
- `{{G5_CONDITION}}`：`连续 5 天以上未推进（或整周 0 动作）`
- `{{TIME_BLOCKS_TABLE}}`（`求职执行计划.md`；`每日状态.md` 额外多一列 `完成`）：
```md
| 时段 | 动作 |
|------|------|
| 通勤/午休（20min） | 精准投递 3–5 家目标岗 + 清零猎头/内推回复 |
| 晚间专注档（60–90min，每周 3–4 次） | 打磨一条五层故事（绑定核心优势）或做岗位专项训练 |
| 睡前（5min） | 晚间签退：记录漏斗数字 + 明日最小动作一句 |
| 周末（2–3h） | 集中安排面试复盘 + 周六复盘 |
```
- `{{CONSTRAINT_SECTION}}`：
```md
- **当前状态**：在职看机会（无现金止血压力）
- **目标离职窗口 / 忍耐红线（可选）**：🔧（例如：6 个月内跳出 / 无硬截止期填 N/A）
- **跳槽底线（最低涨幅或核心诉求）**：🔧（例如：不低于现薪 / 涨幅 ≥ 15% / 必须避开能量红线）
```

---

## 三、按 `role_family` 的预设替换表

| `role_family` | `{{ROLE_FAMILY_LABEL}}` | `{{IRON_LAW_2_TITLE}}` | `{{IRON_LAW_2_DESC}}` | `{{W2_AMMO_TARGET}}` |
|---|---|---|---|---|
| `tech_algo` | `技术·含算法/系统设计` | `不因算法/白板恐惧拒面` | `不再因算法或系统设计恐惧主动放弃面试机会，把实战当免费诊断，定向补齐` | `五层故事 ×5 + 算法/系统设计高频题 ×20` |
| `tech_general` | `技术·偏工程/前端/业务/数据` | `不因深挖追问/实战排障拒面` | `架构取舍、底层原理与工程排障都是可修复短板，不因怕被问深而弃面` | `五层故事 ×5 + 核心技术原理/场景设计题 ×10` |
| `product_design` | `产品/设计/增长` | `不因白板题/作品集质疑拒面` | `业务拆解、指标归因与方案推演都是可修复短板，不因怕被挑战而弃面` | `五层故事 ×5 + 作品集/业务指标拆解案例 ×3` |
| `business_ops` | `运营/市场/销售/解决方案` | `不因数据复盘/方案模拟拒面` | `漏斗量化、ROI 拆解与客户异议演练都是可修复短板，拒绝凭感觉硬聊或弃面` | `五层故事 ×5 + 增长打法/客户案例复盘 ×3` |
| `management` | `管理岗/团队负责人` | `不因组织/战略追问拒面` | `梯队搭建、跨部门博弈与拿结果机制都是可修复短板，拒绝只讲个人执行或弃面` | `业务+组织双视角故事 ×5 + 管理决策案例 ×3` |
