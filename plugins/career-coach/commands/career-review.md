---
description: Weekly review (Saturday). Full funnel analysis with metric comparison and gate evaluation.
---

Invoke the career-coach skill in **weekly review mode (模式三·周复盘)**.

**Workspace rule**: treat the current folder as the user's job-search workspace.
Read and write only the workspace-local execution files under `.career-coach/`.

**Your task**:
1. Read `.career-coach/tracking/漏斗记录表.md`
2. Read `.career-coach/tracking/每日状态.md`
3. Read `.career-coach/tracking/周复盘记录.md`
4. Read `.career-coach/求职执行计划.md` section 二 for the 5 weekly metric thresholds
5. Read `.career-coach/求职策略与定位.md` sections 二 & 七 (only to map resume versions to strength hypotheses H1 vs H2; do NOT read resume files)
6. Compare each metric against its threshold: ✅ ⚠️ ❌
7. Calculate response rate, interview rate, conversion rate
8. Show week-over-week trends (↑ ↓ →)
9. **Compare strength hypotheses (if dual-track data exists)**: compare reply rate & interview rate across resume versions / strength hypotheses (e.g., H1 主赛道版 vs H2 第二赛道版), and summarize any positive interview signals logged this week
10. Evaluate all gates (G1-G5) strictly according to the user's `search_mode` and the rules written in `.career-coach/求职执行计划.md`:
   - G1 early trigger (full-time: 2 consecutive weeks <3 interviews; employed: 3 consecutive weeks <2 interviews or reply rate <15%)? → flag `/career-diagnose`
   - Week 4? → check dual-track experiment status (H1 vs H2)
   - G2 (full-time W6 expand city + lower salary; employed W8 expand target pool / revisit positioning) and G4 (rebalance dual-track based on H1 vs H2 data)
   - G3 bottom-line gate: for `full_time`, ask cash status if not known; for `employed`, skip cash panic and only evaluate if the user set a departure deadline / minimum bar
   - G5 interruption alarm (full-time: 3+ days gap; employed: 5+ days gap or 0 weekly progress) → surface alarm and check for workload / AP9 energy drain
11. Produce the single adjustment item for next week
12. Capture anomaly & calibration signals:
   - If reply rate or interview rate shows content-related patterns, flag `/career-diagnose` (do NOT diagnose within this mode)
   - If a strength hypothesis has enough data to be clearly validated or disproven, suggest running `/career-discover 校准`
13. Update `.career-coach/tracking/每日状态.md` and `.career-coach/tracking/周复盘记录.md`

Do NOT read resume/JD/story files here. Do NOT perform content diagnosis here — that belongs to `/career-diagnose`.

Be thorough on execution data. This is the most important execution session of the week.
