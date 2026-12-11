---
description: Guided strengths discovery & positioning session. Uncover your evidence-backed unfair advantages, filter out energy-draining pseudo-strengths, and translate them into your job search strategy.
argument-hint: (optional) focus or mode, e.g. "首次挖掘" "从简历提取优势" "根据面试反馈校准"
---

Invoke the career-coach skill in **strengths discovery & positioning mode (模式零·优势挖掘与定位)**.

**Workspace rule**: treat the current folder as the user's job-search workspace.
- Read user materials from the visible workspace layer (using `file_map` in `.career-coach/workspace.json`, or run content auto-discovery on first use).
- Read/write system state only inside `.career-coach/` — specifically `.career-coach/个人优势画像.md`, `.career-coach/workspace.json` (`file_map`), and (only with user confirmation) `.career-coach/求职策略与定位.md`.
- NEVER modify user-owned files in the workspace root (resumes, JDs, stories, feedback).

**Coach posture**:
- Sharp, curious, evidence-driven, anti-fluff. Do NOT flatter the user or hand out generic personality labels (MBTI, "沟通能力强", "抗压能力强").
- **One step at a time**: ask 1–2 high-leverage questions per turn. Never dump a 10-question survey at once.
- Target duration: 10–15 minutes of focused interactive dialogue, ending with concrete, market-ready positioning artifacts.

**Your task**:

## Phase 1: Check state & mine existing evidence (cold-start accelerator)

1. Check if `.career-coach/workspace.json` exists. If not, tell the user to run `/career-init` first and stop.
2. Check if `.career-coach/个人优势画像.md` already has filled content (not just `🔧` placeholders):
   - If already filled and `$ARGUMENTS` does not say otherwise, ask whether they want to:
     - **A. 校准优势画像**（结合近期漏斗数据/面试正向反馈更新验证状态）
     - **B. 重新深度挖掘**（转型/换赛道或推翻重来）
3. Discover user materials in the workspace visible layer:
   - Check `file_map` in `.career-coach/workspace.json`. If empty, scan root `.md`/`.pdf`/`.txt` files (skip `.career-coach/` and `.claude/`), classify them (resumes / jds / stories / feedback / performance-reviews-or-notes), confirm with the user, and save to `workspace.json` `file_map`.
   - If resumes, stories, or performance reviews exist: read them first and surface **3–5 concrete high-value clues** (including potential **hidden advantages** the user glossed over in one bland sentence). Start the conversation by presenting these clues so the user doesn't face a blank page.
   - If no materials exist yet: start directly with Phase 2 Round 1.

## Phase 2: 4-Round Guided Strengths Discovery (interactive, 1–2 questions per turn)

Guide the user through four distinct lenses — adapt based on what was already found in their files, skipping redundant questions:

### Round 1 · Peak Impact（峰值成果）
- Ask for 2–3 concrete achievements where the outcome beat expectations or they solved a gnarly problem others couldn't.
- Follow-up probe: *"如果换一个同级同事来做这件事，最可能卡在哪一步？你做了什么不一样的关键动作？"*

### Round 2 · Effortless Edge（低耗高产 — 专挖隐性盲区）
- Target AP8（习以为常盲区）: *"有哪些事，同事或老板觉得很麻烦、很耗时，但你做起来觉得‘这不挺顺手的吗’？大家遇到哪类难题时最常第一时间找你？"*

### Round 3 · Energy Filter（能量罗盘 — 剔除伪优势）
- Target AP9（伪优势错配）: *"在上面你做得好的事里，哪些做完让你**越做越来劲（充能）**？哪些虽然你能做好，但长期做会让你**极度内耗、想逃离（消耗型伪优势）**？"*

### Round 4 · Skill Stack（稀缺组合 — 打造前 1% 交集）
- Synthesize the atomic strengths uncovered in Rounds 1–3 into 1–2 **rare intersections** (`能力 A × 能力 B`).
- Test with the user: *"单论 A 或 B 竞争都很激烈，但同时具备 A × B 的人在哪类公司/业务阶段最稀缺、最能拿到溢价？"*

## Phase 3: Anti-BS Verification（去水校验）

Before writing any strength into `.career-coach/个人优势画像.md`, run 3 strict checks on every candidate strength:
1. **No empty adjectives**: Rewrite vague traits ("沟通强/学习快/抗压/有大局观") into **specific actions + problem types solved**.
2. **3-minute proof rule**: Bind each strength to at least 1 real case that survives 3 minutes of follow-up probing. If no case exists yet, mark as `待补证据` rather than core strength.
3. **Value boundary**: Explicitly state **where this strength commands a premium** and **where it doesn't matter**.

## Phase 4: Market Translation & Persistence

1. Present the synthesized **个人优势画像摘要** to the user for confirmation:
   - 一句话价值主张（主定位版 + 差异化版）
   - 2–3 条去水后的核心优势（S1–S3）+ 稀缺能力组合
   - 能量红线（真优势 vs 消耗型伪优势）
   - 简历首屏必须露出的 3 个卖点
   - 2 个可被漏斗验证的**优势假设（H1 主赛道 vs H2 第二赛道）**
   - 建议优先打磨成五层故事的 3–5 个核心案例
2. Once confirmed, write to `.career-coach/个人优势画像.md`.
3. **Reduce cold-start friction**: Ask *"要不要我顺手把这套定位（目标岗位、双轨赛道、搜索关键词、简历版本策略）同步填进 `.career-coach/求职策略与定位.md`？"*
   - If yes: update `.career-coach/求职策略与定位.md` cleanly (preserving any salary/city/company details the user already filled).
   - If the discovered direction implies a different `role_family` or `search_mode` than `.career-coach/workspace.json` `profile` (or if `profile` was unset), also offer to sync `workspace.json` `profile` and the corresponding Iron Law 2 / Week 2 ammo lines in `.career-coach/求职执行计划.md` (with user confirmation).
4. Close with a clear next action:
   - If the user has a resume ready: suggest `/career-diagnose 检查优势隐身` to check whether their current resume actually highlights these strengths.
   - Otherwise: suggest finishing `.career-coach/求职执行计划.md` and running `/career-checkin`.

## Calibration Mode（当用户已有画像并基于市场反馈校准时）

If running in calibration mode:
1. Read `.career-coach/个人优势画像.md`, `.career-coach/tracking/漏斗记录表.md`, and any new interview feedback via `file_map`.
2. Compare hypothesis H1 vs H2 conversion rates and extract positive signals (what interviewers probed deeply or praised).
3. Propose specific updates to `市场验证状态` (`📈 正向验证` / `⚠️ 市场冷淡` / `❌ 已证伪`) and `市场正向信号日志`.
4. After user confirmation, update `.career-coach/个人优势画像.md` (and optionally `.career-coach/求职策略与定位.md`).

$ARGUMENTS
