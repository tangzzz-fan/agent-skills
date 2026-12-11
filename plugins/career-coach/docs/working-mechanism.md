# Career Coach 作用机制

## 定位

Career Coach 不是通用聊天提示词，也不是心理测评问卷，而是一套跨平台运行（**Claude Code / Gemini CLI / WorkBuddy / Antigravity / Codex**）的**“优势发现 → 漏斗验证 → 资产沉淀”**职业发展工作流：

- **全局安装**：核心自包含 Skill（含 `SKILL.md`、`references/`、`templates/`）安装到各客户端的全局技能目录；Claude Code / Gemini CLI 额外安装对应的 `.md` / `.toml` 斜杠命令
- **局部运行**：用户当前打开的简历 / JD 文件夹就是工作区
- **本地持久化**：所有系统状态与优势画像写入当前工作区下的 `.career-coach/`
- **用户资料保留原位**：简历、JD、项目故事、述职材料、面试反馈保留在工作区可见层

核心目标不是“陪聊”，而是先帮用户用事实证据找到真正有市场溢价的长板，再在求职周期内形成稳定执行节奏、用真实回复率验证优势假设，并在结束后沉淀为可复用职业资产。

## 工作区模型

### 分层结构

```text
工作区根目录/
├── 我的简历.md                # 随便命名
├── JD-01-字节.md              # 符合推荐的会被快速匹配
├── 项目故事库.md
├── 腾讯面试复盘.md            # 其他命名也完全可以
├── .claude/
│   └── settings.json
└── .career-coach/
    ├── workspace.json          # file_map 记录文件类型映射
    ├── 个人优势画像.md         # 核心优势、稀缺组合、能量红线、优势假设与正向信号
    ├── 求职策略与定位.md       # 目标岗位、双轨赛道、关键词、薪资、简历版本策略
    ├── 求职执行计划.md         # 铁律、周底线、阶段清单、闸门
    ├── tracking/
    │   ├── 每日状态.md
    │   ├── 漏斗记录表.md
    │   └── 周复盘记录.md
    └── archive/
        └── raw/
```

### 设计原则

- **先找长板，再跑漏斗**：用 `/career-discover` 解决“不知道自己优势在哪、填不出定位”的冷启动难题
- **证据驱动，市场裁判**：挖出的优势必须绑定 3 分钟可追问案例，且转化为双轨假设（H1 vs H2）交由漏斗转化率验证
- **多人群通用适配**：通过 `workspace.json` 的 `profile`（`search_mode`: 脱产/在职 × `role_family`: 技术含算法/技术偏工程/产品设计/运营销售/管理岗）动态生成作息、周底线、铁律 2、第 2 周弹药与闸门条件，不硬编码单一工种
- **全局能力，本地状态**：skill 只安装一次，但每个工作区各自独立
- **最小路径侵入**：不创建 `~/career-plan`，也不搬动或改写用户资料
- **不要求改名**：文件类型由内容特征自动识别，首次确认后写入 `workspace.json` 的 `file_map`，在 `/career-discover`、`/career-diagnose`、`/career-closeout` 中复用

## 四层能力

### 0. 定位与优势层（核心前置与校准）

负责解决“我是谁、我的差异化长板是什么、市场在哪愿意为我付溢价”。

命令：
- `/career-discover`

输入：
- 工作区可见层的简历/故事/述职材料（可选；无文件可直接访谈）
- 4 轮递进式深度访谈（峰值成果 → 低耗高产 → 能量过滤 → 稀缺组合）
- 校准模式下额外读取 `漏斗记录表.md` 与 `面试反馈`

输出：
- `.career-coach/个人优势画像.md`
- （经用户确认后）同步回填 `.career-coach/求职策略与定位.md`

### 1. 执行层（轻量高速）

负责日常推进、记录转化与数据决策，**绝不在日常模式中读取简历原文**。

命令：
- `/career-checkin`
- `/career-record`
- `/career-checkout`
- `/career-review`
- `/career-decide`

输入：
- `.career-coach/tracking/*`
- `.career-coach/求职执行计划.md`
- `.career-coach/求职策略与定位.md`
- `.career-coach/个人优势画像.md`（仅 `/career-decide` 读取能量红线与核心优势）

输出：
- 今日三件事
- 本周漏斗进度
- 双轨优势假设（H1 vs H2）转化对比
- 闸门触发提醒与下周唯一调整项

### 2. 诊断层（长板放大 + 短板止血）

负责同时定位**被埋没的优势**与**致命内容卡点**，只在按需时通过 `file_map` 读取相关文件。

命令：
- `/career-diagnose`

输入：
- 通过 `file_map` 按需定位的工作区资料（任意命名）
- `.career-coach/个人优势画像.md`
- `.career-coach/tracking/漏斗记录表.md`

输出：
- 优势隐身诊断（找出写平/埋没的长板）
- JD 扬长避短策略（首屏推哪 2 块长板 + 对冲非核心缺口）
- 面试反馈双向采矿（正向优势信号 + 失败卡点）
- 本周唯一高杠杆修改项

### 3. 收官层（长期资产沉淀）

负责把一次求职过程与市场验证结果压缩为可复用职业资产。

命令：
- `/career-closeout`

输出到：
- `.career-coach/archive/求职总结报告.md`（含双轨优势假设复盘）
- `.career-coach/archive/职业资产包.md`（含**经市场验证的个人核心优势**）
- `.career-coach/archive/决策规则清单.md`（含能量红线）
- `.career-coach/archive/下一阶段发展建议.md`（含**放大核心长板的 3 个杠杆**）

## 执行流程

### 首次启动（含优势挖掘）

```mermaid
flowchart LR
    A[全局安装 skill] --> B[进入资料文件夹]
    B --> C["/career-init"]
    C --> D["/career-discover 优势挖掘"]
    D --> E[生成 个人优势画像.md]
    D --> F[同步回填 求职策略与定位.md]
    E --> G[补齐执行计划底线]
    F --> G
    G --> H["/career-checkin 开始执行"]
```

### 日常执行与优势验证闭环

```mermaid
flowchart LR
    A["/career-checkin"] --> B["/career-record (标注H1/H2)"]
    B --> C["/career-checkout"]
    C --> D["/career-review"]
    D --> E{内容/长板暴露异常?}
    E -->|否| F{优势假设已验证/证伪?}
    E -->|是| G["/career-diagnose (放大长板+止血)"]
    G --> A
    F -->|是| H["/career-discover 校准"]
    F -->|否| A
    H --> A
```

### 收官流程

```mermaid
flowchart LR
    A[tracking 数据] --> E["/career-closeout"]
    B[个人优势画像 + 规则文档] --> E
    C[工作区资料 file_map] --> E
    E --> F[求职总结报告]
    E --> G[职业资产包 · 含市场验证优势]
    E --> H[决策规则清单]
    E --> I[下一阶段发展建议 · 长板杠杆]
```

## 文件职责

| 文件 | 谁维护 | 作用 | 何时读取 |
|------|--------|------|----------|
| `.career-coach/个人优势画像.md` | `/career-discover`（及用户确认的正向信号） | 去水核心优势、稀缺组合、能量红线、双轨假设、正向信号 | 发现、诊断、决策、收官 |
| `.career-coach/求职策略与定位.md` | 用户 / `/career-discover` 回填 | 价值主张、目标岗位、双轨赛道、关键词、薪资、简历策略 | 周复盘、决策、收官 |
| `.career-coach/求职执行计划.md` | 用户 | 铁律、指标底线、阶段清单、闸门 | 执行层、决策层、收官层 |
| `.career-coach/tracking/每日状态.md` | skill | 今日三件事、连续执行天数、闸门状态 | 签到、签退、周复盘 |
| `.career-coach/tracking/漏斗记录表.md` | skill | 投递/回复/约面/面试（含优势假设与正向信号）的唯一事实来源 | 记录、复盘、诊断、校准、收官 |
| `.career-coach/tracking/周复盘记录.md` | skill | 周趋势、双轨假设对照、异常信号、下周调整项 | 周复盘、收官 |
| 工作区可见层资料（任意命名） | 用户 | 简历、JD、故事库/述职材料、面试反馈 | 发现、诊断、收官（通过 `file_map`） |

## 边界设计原则

### 为什么把「优势挖掘」与「日常执行」分层？

- **定位层（`/career-discover`）**解决“不知道自己最值钱在哪、盲目海投或只补短板”
- **执行层（`checkin` / `record` / `checkout` / `review`）**解决“知而不行”，不读取简历全文，保证每天 2 分钟完成闭环
- **诊断层（`/career-diagnose`）**解决“行而不准、长板被埋没”，按需读取资料，不污染 tracking 状态机
- **收官层（`/career-closeout`）**确保一次求职不只留下流水账，而是沉淀出**经市场真金白银验证过的个人优势档案**

## 相关阅读

- [README](../README.md)
- [SKILL.md](../skills/career-coach/SKILL.md)
