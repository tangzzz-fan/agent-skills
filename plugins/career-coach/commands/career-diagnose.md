---
description: Content diagnostic for your career coach. Spot buried strengths, build play-to-strength JD alignment, mine positive interview signals, and fix high-leverage gaps — isolated from execution engine.
argument-hint: (optional) what you want to diagnose, e.g. "检查优势隐身" "对比简历和JD-01" "面试反馈双向复盘" "故事库审查"
---

Invoke the career-coach skill in **content diagnostic mode (模式六·内容诊断)**.

**Workspace rule**: treat the current folder as the user's job-search workspace.
User-owned diagnostic materials stay in the visible workspace layer (any filename is supported via `file_map`). Prefer the workspace root; use `profile/` only as compatibility fallback for old workspaces.

**Your task**:

1. **File discovery via `file_map` (do NOT force fixed filenames)**:
   - Read `.career-coach/workspace.json` and check `file_map`.
   - If `file_map` is empty (or user mentions newly added files): scan root `.md`/`.pdf`/`.txt` files (skip `.career-coach/` and `.claude/`, fallback to `profile/` if root has none), inspect the first 50 lines to classify into `resumes`, `jds`, `stories`, `feedback` (falling back to `diagnostic_file_patterns` if inconclusive), confirm the mapping with the user, and save to `.career-coach/workspace.json`.
   - Reuse `file_map` for all subsequent diagnostics.

2. **Confirm diagnostic scope** (dual perspective: **长板放大 + 短板止血**):
   - **优势隐身诊断**：对比 `.career-coach/个人优势画像.md` 与当前简历，找出被埋没或写成流水账的核心长板（防范 AP8）
   - **JD 匹配与扬长避短**：既识别致命缺口，更给出“把哪 2 块长板推到第一屏 + 如何用优势叙事对冲非核心短板”
   - **五层故事质量与优势绑定**：审查故事结构（背景→决策→细节→数据→坑），并检查每条故事是否明确证明了某项核心优势
   - **面试反馈双向采矿**：既归因重复卡点，也提取**面试官追问最深、给予正向认可的优势信号**

3. **Targeted reading ONLY** (never preload unrelated files):
   - Read only the files needed for the confirmed scope via `file_map`.
   - Read `.career-coach/个人优势画像.md` (if populated) as the strengths baseline.
   - Read `.career-coach/tracking/漏斗记录表.md` to connect content issues to real reply/interview rates.

4. **Output structured diagnosis** (using SKILL.md 模式六 format):
   - **✨ 长板放大**：被埋没的高价值优势 / 面试官高频正向信号 + 具体放大改法
   - **⚠️ 关键缺口**：区分“必须止血的致命缺口”与“可用长板对冲的非核心缺口”
   - **📊 当前漏斗关联**：回复率 / 约面率与当前内容问题的相关性判断
   - **🎯 本周只改一项**：若可改项超过两项，强制收敛为唯一最高杠杆的本周行动

5. **Optional positive signal capture**:
   - If this diagnosis uncovered high-value positive market signals (e.g., recurring interviewer praise), offer to append them to `.career-coach/个人优势画像.md` →「市场正向信号日志」(write ONLY if user explicitly confirms).

**Hard constraints**:
- Do NOT modify gate trigger conditions based on diagnostic findings
- Do NOT write diagnostic data into `.career-coach/tracking/` files
- Do NOT modify user-owned files in the workspace root (resumes/JDs/stories/feedback)
- Do NOT override pre-committed rules — diagnostic results are advice only
- This mode is isolated from the execution engine. Its output does not change daily rhythm or gate logic.

$ARGUMENTS
