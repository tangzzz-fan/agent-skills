# Career Coach

> 一个全局安装、局部运行的**多平台**职业发展与求职教练 skill（支持 **Claude Code / Gemini CLI / WorkBuddy / Antigravity / Codex**）。
> **先帮用户挖出有证据的核心优势，再用数据驱动求职漏斗验证优势，最终沉淀为长期可复用的职业资产。**

## 快速开始

### 1. 安装（按你使用的客户端任选一种）

#### 方式 A：腾讯云 WorkBuddy（最简单，图形界面直传 `.zip`）
1. 下载或运行 `./scripts/package.sh` 生成 `dist/career-coach-skill-v2.0.1.zip`（**切勿解压**）
2. 打开 WorkBuddy → 左侧「技能」→「添加技能 / 上传技能包」→ 选择该 `.zip` 即可
3. 也可通过命令行安装：`./install.sh --workbuddy`（或 Windows 手动解压到 `%APPDATA%\WorkBuddy\skills\`）

#### 方式 B：一键脚本安装（Claude Code / Gemini CLI / WorkBuddy / Antigravity / Codex）
下载 `dist/career-coach-cli-bundle-v2.0.1.zip` 解压（或克隆本仓库）后执行：

```bash
./install.sh                  # 自动检测本机已安装的客户端并安装
# 或按需指定单个/多个平台：
./install.sh --claude         # Claude Code (~/.claude/skills + ~/.claude/commands)
./install.sh --gemini         # Gemini CLI (~/.gemini/skills + ~/.gemini/commands/*.toml)
./install.sh --workbuddy      # WorkBuddy (~/.workbuddy/skills)
./install.sh --antigravity    # Antigravity (~/.gemini/antigravity/skills)
./install.sh --codex          # Codex (~/.codex/skills)
```

> **Claude Code 插件直连**：本仓库已包含 `.claude-plugin/plugin.json`，也支持 `claude --plugin-dir ./career-coach-claude-skill` 本地直接加载。
> **Gemini CLI 提示**：安装后在 Gemini CLI 内运行 `/commands reload` 即可启用全部 9 个 `/career-*` 斜杠命令。

### 2. 进入你的求职资料文件夹

在任意一个放了简历、JD、述职/项目总结或面试反馈的文件夹中打开你的 AI 客户端（空文件夹也可以，直接通过访谈冷启动）：

```text
我的求职资料/
├── 我的简历.md          # 随便叫什么，无需改名
├── JD-01-字节.md
├── JD-02-腾讯.md
├── 项目故事库.md
├── 面试反馈-01.md
└── (其他文件也完全没关系)
```

### 3. 运行初始化（支持斜杠命令或自然语言）

```bash
# Claude Code / Gemini CLI：
/career-init
# 也可直接带参数跳过问答，例如：/career-init 在职 产品

# WorkBuddy / Antigravity / Codex（直接说自然语言即可）：
帮我初始化求职工作区，我现在是在职看机会，做产品方向
```

初始化时会用 10 秒确认你的**求职状态**（脱产全职 / 在职看机会）与**岗位类型**（技术含算法 / 技术偏工程 / 产品设计增长 / 运营市场销售 / 管理岗），自动生成贴合你作息、底线与专项训练的模板：

```text
我的求职资料/
├── .claude/
│   └── settings.json              # 自动写入权限配置
└── .career-coach/
    ├── workspace.json              # 工作区标记、适配画像 profile 与 file_map
    ├── 个人优势画像.md             # 🧭 推荐先用 /career-discover 生成
    ├── 求职策略与定位.md           # 🧭 可由 /career-discover 自动回填
    ├── 求职执行计划.md             # 🔧 已按状态与岗位生成默认底线与作息
    ├── tracking/
    │   ├── 每日状态.md
    │   ├── 漏斗记录表.md
    │   └── 周复盘记录.md
    └── archive/
        └── raw/
```

**你的简历、JD、故事库、面试反馈不会被移动，也不会被改名。**

### 4. 先挖优势再定方向（最值钱的一步，10–15 分钟）

```bash
/career-discover
```

教练不会让你对着空白模板硬想，而是：
- 先读取你现有的简历/项目资料（无资料则直接访谈），揪出你**习以为常但最值钱的隐性长板**
- 通过 **4 轮深度追问**（峰值成果 → 低耗高产 → 能量过滤 → 稀缺组合）+ **去水三问校验**，剔除空洞形容词和消耗型“伪优势”
- 输出 `.career-coach/个人优势画像.md`，并可一键同步回填 `.career-coach/求职策略与定位.md`，将优势转化为可被双轨漏斗验证的假设（H1 vs H2）

之后花 2 分钟确认 `.career-coach/求职执行计划.md` 中自动生成的底线与闸门即可开跑。

### 5. 开始日常执行与验证闭环

```bash
/career-discover                          # 首次挖掘优势；后续可运行 `/career-discover 校准`
/career-checkin                           # 晨间启动（30 秒锁定今日三件事）
/career-record Boss直聘 某公司 目标岗位 已投递 主赛道版/H1
/career-checkout 投递22 回复3 约面0
/career-review                            # 周六复盘：看漏斗、对比 H1/H2 优势转化率、评闸门
/career-diagnose 检查优势隐身               # 长板放大 + 短板止血（也可对比 JD / 面试双向复盘）
/career-decide 要不要接受目前唯一的offer还是继续面
/career-closeout 接受了某科技公司高级产品 35K  # 收官沉淀：含「经市场验证的个人核心优势」
```

## 这个 skill 做什么（四层能力）

### 定位与优势层（核心前置）
- `/career-discover`：证据驱动的 4 轮深度优势挖掘与市场校准，生成 `个人优势画像.md` 并反哺求职定位

### 执行层（轻量高速，不读简历全文）
- `/career-checkin`：晨间启动，30 秒锁定今天三件事
- `/career-record`：10 秒记一次投递/回复/约面事件（支持标注优势假设 H1/H2 与正向信号）
- `/career-checkout`：晚间复盘，记录数字与明日微调
- `/career-review`：周六看趋势、对照双轨优势假设转化率、评闸门、定下周唯一调整项
- `/career-decide`：结合规则、数据与能量红线做结构化决策，不替你做决定

### 诊断层（长板放大 + 短板止血）
- `/career-diagnose`：按需检查简历是否埋没核心优势（优势隐身）、制定 JD 扬长避短打法、双向采矿面试正向信号与卡点、审查五层故事

### 收官层（长期资产沉淀）
- `/career-closeout`：生成求职总结报告、职业资产包（含**经市场验证的个人核心优势**）、决策规则清单和下一阶段长板放大建议

## 深入说明

如果你想看这套 skill 的作用机制、四层引擎边界、文件职责和优势验证闭环，查看 [working-mechanism.md](docs/working-mechanism.md)。

## 路径原则

- `~/.claude/`：只放全局 skill 和命令
- `当前打开的资料文件夹`：就是工作区根目录
- `.career-coach/`：只放系统状态、优势画像、规则和输出资产
- `工作区可见层`：放用户自己的简历、JD、项目故事、述职总结、面试反馈

## 不会发生什么

- 不会默认创建 `~/career-plan`
- 不会把你的简历/JD 自动搬走或改写
- 不会把状态文件写到工作区外面
- 不会在日常执行模式（签到/签退/记录/周复盘）里自动读取你的简历全文
- 不会用 MBTI 或鸡汤式夸奖糊弄你——所有优势必须绑定可追问 3 分钟的事实证据并接受市场漏斗验证

## 文件命名

**你不需要改名。** `/career-discover`、`/career-diagnose` 与 `/career-closeout` 会通过内容特征自动识别工作区中的简历、JD、故事库/述职材料和面试反馈，首次确认后写入 `.career-coach/workspace.json` 的 `file_map`，后续直接复用。

不过，如果你的文件恰好叫下面这样，回退匹配会更快：

```text
简历-主赛道.md
简历-第二赛道.md
JD-01-字节.md
JD-02-腾讯.md
项目故事库.md
面试反馈-01.md
```

## 平台范围与分发打包

| 平台 | 兼容性 | 安装路径 / 方式 | 触发方式 |
|------|--------|------------------|----------|
| **Claude Code CLI** | 原生完整支持 | `./install.sh --claude` 或 `--plugin-dir` | `/career-*` 斜杠命令 + 自然语言 |
| **Gemini CLI** | 原生完整支持 | `./install.sh --gemini`（自动生成 `.toml` 命令） | `/career-*` 斜杠命令 + 自然语言 |
| **腾讯云 WorkBuddy** | 原生完整支持 | 界面直接上传 `career-coach-skill-v2.0.1.zip` 或 `./install.sh --workbuddy` | 自然语言触发（全模式覆盖） |
| **Antigravity** | 原生完整支持 | `./install.sh --antigravity` | 自然语言触发（全模式覆盖） |
| **Codex / Agent Skills 标准** | 原生支持 | `./install.sh --codex` 或导入纯 Skill `.zip` | 自然语言触发（全模式覆盖） |

### 自己打包发给别人

在合集仓库根目录运行校验与打包脚本（自动从 `SKILL.md` 读取版本号，打包前先通过 WorkBuddy & 自包含规范校验，并启用 UTF-8 文件名标记确保 Windows / macOS / Linux 解压中文不乱码）：

```bash
python3 scripts/lint-skill.py career-coach   # 单独运行发布前体检（可选）
./scripts/package.sh career-coach            # 自动校验并生成发行包（支持 --skill-only）
```

> 完整的 WorkBuddy 元数据要求、自包含检查清单与多平台适配规范见 [skill-spec.md](../../docs/skill-spec.md)。

会在 `dist/` 生成两份发行包：
1. `dist/career-coach-skill-v2.0.1.zip` — **通用纯 Skill 包**（发给 WorkBuddy 用户界面直传，或导入其他支持 Agent Skills 的客户端）
2. `dist/career-coach-cli-bundle-v2.0.1.zip` — **全功能多平台 CLI 安装包**（含 `install.sh`、`uninstall.sh`、Claude `.md` 命令、预编译 Gemini `.toml` 命令及 `.claude-plugin/plugin.json`）

## 说明

这是一个“全局安装、局部工作区运行”的 skill：
- 你只安装一次
- 你可以在任意一个求职资料文件夹中重复使用
- 每个文件夹都有自己独立的 `.career-coach/` 状态，不互相污染
