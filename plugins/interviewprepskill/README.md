# InterviewPrepSkill — 多 Agent 面试备战系统

基于多 Agent 协作的面试准备系统。7 个独立 Agent 协同工作，从诊断 → 出题 → 压力面试 → 复盘全程自动化，支持技能矩阵动态调整和决策支持。

## 安装

原生支持 **WorkBuddy / Claude Code / Gemini CLI / Antigravity / Codex / Cursor**：

### 方式 1：腾讯云 WorkBuddy（推荐，图形界面直传 `.zip`）

可通过合集仓库 [tangzzz-fan/agent-skills](https://github.com/tangzzz-fan/agent-skills) 打包生成 `interviewprepskill-skill-v1.1.0.zip`（切勿解压），在 WorkBuddy →「技能」→「添加技能 / 上传技能包」直接上传，随后用自然语言说「初始化面试备战」或「今天练什么」即可。

### 方式 2：CLI 安装（Claude Code / 多平台）

```bash
# 通过合集仓库多平台脚本安装（推荐）
git clone https://github.com/tangzzz-fan/agent-skills.git
cd agent-skills && ./scripts/install.sh interviewprepskill --workbuddy   # 或 --claude / --gemini / --antigravity / --codex

# 或通过 Claude Code 注册本仓库
claude add-skill https://github.com/tangzzz-fan/interviewprepskill.git --name interviewprepskill
```

安装后在任意 workspace 中输入 `/interviewprepskill` 或自然语言「初始化面试备战」即可调用。首次加载会自动检测并引导初始化。

### 零依赖确定性引擎（`scripts/matrix_engine.py`）

本仓库内置纯 Python 3 标准库脚本 `scripts/matrix_engine.py`（无需 `pip install`），将优先级评分、置信度更新、冷却期日期计算与同日多轮 Session 防覆盖全部落到确定性代码：

```bash
python3 scripts/matrix_engine.py init <workspace>       # 初始化（--force 自动备份旧数据到 archive/）
python3 scripts/matrix_engine.py score <workspace>      # 计算今日训练优先级 & 虚假自信警报
python3 scripts/matrix_engine.py update <workspace> --topic "Distributed Lock" --outcome FULL_SOLVE --depth deep
python3 scripts/matrix_engine.py stats <workspace>      # 技能矩阵概览
python3 scripts/matrix_engine.py next-session <workspace> # 获取不冲突的当日 session 目录
```

## 数据格式建议

Skill 使用 `.interviewprepskill/` 隐藏目录存储所有状态。以下格式建议帮助 Agent 获得最准确的结果：

| 文件 | 推荐格式 | 原因 |
|------|---------|------|
| `resume.md` | Markdown，含明确的项目经历小节 | Knowledge Archaeologist 需要解析项目名、技术栈、角色来建立矩阵。纯文本比 PDF 更容易被 Agent 准确提取 |
| `jd-*.md` | Markdown，技术要求用列表 | Gap Analyzer 做关键词提取和频率统计。结构化的列表比段落文本更容易精确匹配 |
| `transcript.md` | Markdown，对话原文 | Session Recorder 需要对话原文做落地性审计。Orchestrator 自动落盘，不需要用户手动创建 |
| `skill-matrix.json` | JSON（系统自动维护） | 结构化数据，自适应规则引擎依赖精确字段。用户无需手动编辑 |

**不推荐 PDF**：Agent 可以读 PDF，但解析过程可能丢失格式（表格变成流文本、中英文混排错位），影响 Gap Analyzer 的 JD 关键词提取精度。如果只有 PDF，Orchestrator 会在 init 时提示用户贴纯文本。

**不推荐 `.docx`**：与 PDF 同理，转换层增加不确定性。

---

## 核心设计

- **全局可用** — 注册为 Cowork skill，所有会话可调用 `/interviewprepskill`
- **Workspace 隔离** — 数据存在当前 workspace 的 `.interviewprepskill/` 隐藏目录下，切换 workspace 不会混数据
- **自包含** — 所有 7 个 Agent 定义内嵌在 SKILL.md 中，不依赖外部文件
- **落地性驱动的自适应** — 每个 Agent 都注入实现深度审计，确保"能讲"和"能写"是两个独立维度

## 架构

```
Orchestrator (调度中心) — 路由用户请求，启动Agent，写转录
  ├── Knowledge Archaeologist (知识考古员) — 扫描技术背景+落地性探针，建立技能矩阵
  ├── Gap Analyzer (薄弱点分析师) — 对比JD，包括虚假自信警报，输出优先级Gap Report
  ├── Question Generator (出题官) — 基于Gap动态生成L1/L2/L3题目，surface-depth强制代码级
  ├── Mock Interviewer (压力面试官) — 6类落地性追问武器库，刻薄但专业
  ├── Solution Architect (方案设计师) — 卡壳时引导，推动落地思考，不给答案
  ├── Session Recorder (复盘记录员) — 生成报告+落地性审计+更新矩阵+自适应规则引擎
  └── Brainstorm Coach (决策教练) — 读数据给建议，surface-depth加权×2，帮用户决定今天练什么
```

## 数据存储

```
{workspace}/.interviewprepskill/   ← 隐藏目录，不侵染项目文件
├── data/
│   ├── skill-matrix.json          # 核心技能矩阵（动态更新）
│   ├── resume.md                  # 你的简历
│   ├── jd-*.md                    # 目标岗位JD
│   └── gap-report.md              # 当前薄弱点分析
└── sessions/
    └── YYYY-MM-DD/
        ├── focus.md               # 今日训练主题
        ├── questions.md           # 今日题目
        ├── transcript.md          # 面试对话记录
        └── report.md              # 复盘报告
```

## 快速开始

1. 安装 skill: `claude add-skill git remote <url> --name interviewprepskill`
2. 在任意 workspace 中启动: `/interviewprepskill`
3. 首次加载自动引导初始化（创建数据目录 → 收集简历 → 收集 JD → 技术摸底）
4. 日常使用: `今天练什么` → Brainstorm Coach 分析数据 → 推荐今日训练

## 如何确保多 Agent 流程的高准确性

这是一个深刻的问题：如果 Orchestrator 只是一个 LLM 在"读提示词然后自己决定做什么"，系统为什么不退化成一个通用对话模型靠"专家直觉"在运作？

答案是：**这个 Skill 的设计不是让 LLM 替代 Agent 的专家判断，而是通过一套结构性契约把 LLM 锁死在一个路由角色上**。具体来说，有 5 层机制：

### 1. 角色边界硬隔离（不是软约束）

SKILL.md 给 Orchestrator 的指令不是"你优先考虑路由给 Agent"，而是：

> "Your job is NOT to do everything yourself — your job is to route"
> "For structured work, ALWAYS launch the appropriate agent"
> "Handle greeting and final summary. Agents handle the deep work."

每个 Agent 定义内部还有反向边界：

> Mock Interviewer: "Do NOT give any evaluation, feedback, or summary. That's the Session Recorder's job."
> Brainstorm Coach: "You do NOT interview. Mock Interviewer does that. You do NOT teach. Solution Architect does that."

这意味着：如果 Orchestrator 试图自己做 Gap Analysis，它违反了自己的基础指令。如果 Mock Interviewer 试图给反馈，它违反了 NEVER 清单。这不是概率性约束，而是系统提示词的指令层级——Claude 对指令层级中"NEVER"的遵守率极高。

### 2. 数据 Schema 作为跨 Agent 契约

Agent A 的输出不是自由文本——它被约束到精确的 JSON Schema（`skill-matrix.json`）或 Markdown 模板（`questions.md`, `report.md`）。

```
Knowledge Archaeologist → 输出 json {matrix: [{domain, topic, implementation_depth, ...}]}
                                     └─→ Gap Analyzer 的输入契约就是这些精确字段
Question Generator → 输出 questions.md（含 Source Gap 引用）
                           └─→ Mock Interviewer 读这个文件，topic 和 level 确定
Mock Interviewer → 对话文本
        └─→ Orchestrator → 转录为 transcript.md
                └─→ Session Recorder → 按 topic 逐条对照矩阵更新
```

这类似于编程语言中的类型系统——Agent 间不是传"一段话"，而是传"符合 schema 的结构化数据"。下游 Agent 的行为由上游 Agent 写入的 `implementation_depth` 字段精确驱动（"如果是 surface，部署 ≥3 个落地性探针"），不是由下游 Agent "感觉用户很厉害"来决定。

### 3. 确定性计算嵌入 LLM 流程

系统中最关键的决策点**不是 LLM 判断**，而是**确定性公式**：

| 决策点 | 谁做 | 机制 |
|--------|------|------|
| 今天练什么？ | Brainstorm Coach | `score = gap_priority × (1-confidence) × freq × recency × (surface?2:1)` |
| 题目难度？ | Question Generator | 查 `implementation_depth` → surface → 强制代码级题目 |
| 追问几次？ | Mock Interviewer | 查 `implementation_depth` → surface → 至少 3 个落地性探针 |
| 矩阵更新？ | Session Recorder | `FULL_SOLVE: conf+0.1`、`STUCK: conf-0.1`（规则表，不是自由评估） |

这些**不是**"Agent 根据自己的判断决定怎么做"。这些是**硬编码在 Agent 定义中的规则**。Agent 被要求按规则执行，它的"智能"只用在如何执行规则的具体细节上（比如追问时选哪类探针更合适），而不是用在要不要改变规则上。

### 4. 单通道数据流防止幻觉累积

一个常见的失败模式是：Agent A 产生了一个错误 → Agent B 基于它做出判断 → Agent C 基于 B 的判断做决策，错误被放大。

这个系统的设计约束了这个风险：

```
skill-matrix.json 是单一真相来源
        ↑
        所有 Agent 都读写同一个文件，而不是传递"摘要"或"判断"
        
Session Recorder 的更新不是"我觉得用户这题表现怎样"
而是：Outcome 分类（FULL/PARTIAL/STUCK）→ 确定性规则 → 数值更新
```

Gap Analyzer 对比 JD 和 skill-matrix 时，不是靠"我觉得这个用户不太行"，而是精确的字段匹配（`JD keyword in matrix?` → `confidence ≤ 0.5?` → `WEAK`）。每一步的输入输出是文件落盘的，可以被追溯。

### 5. Read-Only 模式防止状态回环污染

上一次修复加入的 Session Recorder Mode A/B 区分：

```
用户说"上次怎么样" → Read-Only Review → 禁止更新 skill-matrix.json
用户刚完成 Mock → Full Review → 允许更新
```

这防止了一个致命场景：用户反复说"复盘" → Agent 反复分析 → 每次分析都修改 confidence_score → 数值在多次无新证据的"复盘"中漂移。这个保护不是 LLM"聪明地判断"，而是模式判断（是否传入了 transcript.md？）驱动的行为分支。

---

### 直觉类比

可以把这条系统类比为一个**医生+化验室的组合**：

- **LLM 专家直觉** = 老医生凭经验说"这患者面色不好，可能肝有问题"
- **本系统的机制** = 化验单上的数值 + 诊断标准阈值 + 治疗方案对照表

老医生的直觉在单次判断上可能更快，但同一个患者看 10 次可能会得到 10 种不同的判断。化验单+标准阈值的组合每次都给出一致的结果——不是因为 AI 更聪明，而是因为判断依据是确定性数据和规则。

这个 Skill 把 LLM 的专家能力用在它**应该**在的地方（追问时选哪个角度更刁钻、如何把 STAR 故事引导得更具体），而把**不应该**依赖 LLM 的地方（数据格式、状态更新、模式判断、优先级排序）交给确定性契约。

---

## 与 interview-prep skill 的关系

- `interview-prep`: 单 Agent 全能教练，适合快速问答和单一模块训练
- `interviewprepskill`: 多 Agent 协同系统，适合系统化、长周期的备战训练

两者互补。日常快速练习用 interview-prep，完整训练流程用 interviewprepskill。

## 文件结构

```
interviewprepskill/                ← 源代码文件夹（git 管理）
├── SKILL.md                       # 主编排文件（自包含所有 Agent 定义）
├── README.md                      # 本文件
├── TESTING.md                     # 测试指南（4 层 + 种子数据 + 记录模板）
├── agents/                        # Agent 详细定义（本地参考用）
│   ├── knowledge-archaeologist.md
│   ├── gap-analyzer.md
│   ├── question-generator.md
│   ├── mock-interviewer.md
│   ├── solution-architect.md
│   ├── session-recorder.md
│   └── brainstorm-coach.md
└── data/                          # 模板文件（本地参考用）
    ├── skill-matrix.template.json
    ├── resume.template.md
    ├── jd.template.md
    └── gap-report.template.md
```
