# Flow — 四步引导流程（prompt-driven）

本 skill 是 prompt-driven，不是盲跑脚本。严格按 Explore → Present → Confirm → Write 走，**一次一个选择**，推荐答案放前面让用户一个字接受。

## Step 1 — Explore（只读，动手前必做）

不假设，实际读：

1. `git remote -v` —— GitHub / 自托管 / 无。决定 issue tracker 默认。
2. 根目录 `AGENTS.md`、`CLAUDE.md` —— 哪个存在？是否已有 `## Agent skills` 块？
   - 规则：`CLAUDE.md` 存在就改它；否则 `AGENTS.md` 存在就改它；都没有才问用户建哪个。**绝不两个都建。**
   - 已有 `## Agent skills` 块就**就地更新**，不追加重复块，不覆盖周边用户内容。
3. 技术栈信号：`project.yml` / `Package.swift` / `*.xcodeproj` / `build.gradle` / `Cargo.toml` / `package.json`。有 Xcode 信号 ⇒ 启用 `stack: xcode` 层。
4. 若 `project.yml` 存在，提取：`name`、target / scheme 名、`PRODUCT_BUNDLE_IDENTIFIER`、`DEVELOPMENT_TEAM`、deployment target。
5. 已有 `Scripts/`、`.scratch/`、`.workbuddy/memory/`、`docs/agents/` —— 已有什么（绝不盲目覆盖）。
6. `docs/agents/_bootstrap.json` —— 若有，读 `version` 供 refresh / diff 用。
7. 全局 skills：`$HOME/.workbuddy/skills/` 下是否有 Matt Pocock 全套与 ponytail？没有就明说：配置仍写，但技能本体需另装。

把发现用一张短表呈现，然后进入 Confirm。

## Step 2 — Confirm（一次一个，推荐在前）

按序问，问完一个再问下一个：

1. **入口文件**：改现有 `CLAUDE.md` / 现有 `AGENTS.md` / 新建（推荐：已存在哪个改哪个；都没有才问；绝不都建）。
2. **Issue tracker**：GitHub Issues(`gh`) / GitLab(`glab`) / **本地 markdown `.scratch/`**（solo 仓与本文纪律默认推荐）。
   - 若非本地模式，用对应的 tracker 模板替换 `issue-tracker.md`，并改 `AGENTS.md` 里的 `{{ISSUE_TRACKER_LINE}}`。
3. **层**：core only / **core + stack-specific**（检测到技术栈时推荐）/ 加可选截图工具。
4. **stack: xcode 的项目特定值**：scheme、bundle id、simulator UDID、device UDID + 名字、log flag + 端口 + 路径。
   - **这些值只写进目标仓库，绝不回写本 skill 模板。** 从 Explore 给合理默认，让用户确认。

## Step 3 — Write（用渲染器，不手写）

从确认答案构建 `values.json`（字段见 `templates.md`），写到临时文件，然后：

```sh
python3 <skill>/scripts/render.py \
  --templates <skill>/templates \
  --values <临时 values.json> \
  --out <目标仓库根> \
  --mode write \
  [--only 模板文件名 ...]
```

- 有模板的文件一律走渲染器，**不手写**（手写会破坏单一真值源）。
- `.gitignore` 是 append-only，渲染器保证不重写已有行。
- 渲染器写 `docs/agents/_bootstrap.json`（版本 + 每目标 sha256）。
- 渲染后：若 Xcode 项目，跑一次 `xcodegen generate`（若用 XcodeGen）+ 全量测试确认可正常开发。

## Step 4 — Report

只报告「改了什么 / 怎么验证 / 版本戳」，**不 commit**。等用户明确指令才提交；push 单独确认。

## Refresh 模式

```sh
python3 <skill>/scripts/render.py --templates ... --values ... --out ... --mode diff
```

先看差异。对变化的目标：若其 sha256 仍等于 `_bootstrap.json`（用户没改过）⇒ 覆盖升级；否则**显示冲突并询问**，绝不覆盖本地改动。确认可覆盖的用 `--confirm <target路径>` 再跑 write。

## Gating 纪律（贯穿全程）

spec / 讨论定稿后、动配置之前还有四道闸，每道需用户明确指令：**方案门 → 测试门 → 实施门 → 交付门**。「继续」= 继续当前已批准单元的下一步，不扩大范围；删文件 / 反转已定决策，单独确认。
