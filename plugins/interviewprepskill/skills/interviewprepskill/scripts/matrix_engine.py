#!/usr/bin/env python3
"""Deterministic skill-matrix engine for InterviewPrepSkill (Python 3 stdlib only).

Eliminates LLM arithmetic drift and JSON corruption when initializing workspaces,
scoring daily training priorities, or applying post-session adaptive updates.

Usage:
  python3 matrix_engine.py init <workspace> [--language <lang>] [--force]
  python3 matrix_engine.py score <workspace> [--top 5] [--json]
  python3 matrix_engine.py update <workspace> --topic <name> --outcome <OUTCOME>
      [--depth surface|partial|deep] [--evidence <text>] [--add-if-missing] [--domain <cat>]
  python3 matrix_engine.py stats <workspace> [--json]
  python3 matrix_engine.py next-session <workspace> [--date YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR_NAME = ".interviewprepskill"
VALID_OUTCOMES = ("FULL_SOLVE", "HINTED_SOLVE", "PARTIAL", "STUCK", "SKIPPED")
VALID_DEPTHS = ("surface", "partial", "deep")
RISK_WEIGHT = {"🔴": 3.0, "🟡": 2.0, "🟢": 1.0}
HIGH_SELF_RATINGS = {"熟练", "精通"}


def today_iso(override: Optional[str] = None) -> dt.date:
    if override:
        return dt.date.fromisoformat(override)
    return dt.date.today()


def matrix_path(workspace: Path) -> Path:
    return workspace / DATA_DIR_NAME / "data" / "skill-matrix.json"


def atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".matrix-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def load_matrix(workspace: Path) -> Dict[str, Any]:
    p = matrix_path(workspace)
    if not p.is_file():
        sys.exit(f"未找到技能矩阵文件: {p}（请先运行 init 初始化）")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"技能矩阵 JSON 格式损坏 ({p}): {exc}")
    if not isinstance(data, dict) or "matrix" not in data:
        sys.exit(f"技能矩阵结构不完整 ({p}): 缺少顶层 matrix 字段")
    data.setdefault("meta", {})
    data.setdefault("resume_first_impression", {})
    data.setdefault("behavioral_stories", [])
    data.setdefault("interview_history", [])
    adaptive = data.setdefault("adaptive_state", {})
    adaptive.setdefault("current_priority_topics", [])
    adaptive.setdefault("maintenance_mode_topics", [])
    adaptive.setdefault("avoidance_risk_topics", [])
    return data


def is_false_confidence(entry: Dict[str, Any]) -> bool:
    return (
        entry.get("self_rating") in HIGH_SELF_RATINGS
        and entry.get("implementation_depth") == "surface"
    )


def compute_score(entry: Dict[str, Any], adaptive: Dict[str, Any], today: dt.date) -> Dict[str, Any]:
    topic = str(entry.get("topic", "")).strip()
    conf = float(entry.get("confidence_score", 0.5))
    conf = max(0.0, min(1.0, conf))
    freq = float(entry.get("frequency_multiplier", 1.0))
    depth = str(entry.get("implementation_depth", "partial"))
    risk = str(entry.get("risk_level", "🟡"))
    gap_priority = float(entry.get("gap_priority", RISK_WEIGHT.get(risk, 2.0)))

    cooldown_raw = entry.get("cooldown_until")
    in_cooldown = False
    if cooldown_raw:
        try:
            if dt.date.fromisoformat(str(cooldown_raw)) >= today:
                in_cooldown = True
        except ValueError:
            pass

    last_tested_raw = entry.get("last_tested")
    recency_factor = 1.5
    days_since: Optional[int] = None
    if last_tested_raw:
        try:
            days_since = (today - dt.date.fromisoformat(str(last_tested_raw))).days
            if days_since >= 3:
                recency_factor = 1.5
            elif days_since <= 1:
                recency_factor = 0.5
            else:
                recency_factor = 1.0
        except ValueError:
            recency_factor = 1.5

    depth_weight = 2.0 if depth == "surface" else 1.0
    in_maintenance = topic in adaptive.get("maintenance_mode_topics", [])

    if in_cooldown:
        score = 0.0
    else:
        score = gap_priority * (1.0 - conf) * freq * recency_factor * depth_weight
        if in_maintenance:
            score *= 0.2

    return {
        "topic": topic,
        "domain": entry.get("domain", ""),
        "score": round(score, 3),
        "confidence_score": conf,
        "implementation_depth": depth,
        "self_rating": entry.get("self_rating", ""),
        "risk_level": risk,
        "false_confidence": is_false_confidence(entry),
        "in_cooldown": in_cooldown,
        "in_maintenance": in_maintenance,
        "days_since_tested": days_since,
        "avoidance_count": int(entry.get("avoidance_count", 0)),
    }


def cmd_init(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).resolve()
    root = workspace / DATA_DIR_NAME
    data_dir = root / "data"
    sessions_dir = root / "sessions"
    mpath = matrix_path(workspace)

    if mpath.exists() and not args.force:
        print(f"工作区已初始化: {mpath}（如需重置并备份旧数据，请加 --force）")
        return 0

    if mpath.exists() and args.force:
        stamp = dt.datetime.now().strftime("%Y-%m-%d-%H%M%S")
        backup_dir = root / "archive" / f"backup-{stamp}"
        backup_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(data_dir, backup_dir / "data", dirs_exist_ok=True)
        if sessions_dir.exists():
            shutil.copytree(sessions_dir, backup_dir / "sessions", dirs_exist_ok=True)
        print(f"已自动备份旧状态到: {backup_dir}")

    data_dir.mkdir(parents=True, exist_ok=True)
    sessions_dir.mkdir(parents=True, exist_ok=True)
    today_str = today_iso(args.date).isoformat()

    scaffold = {
        "meta": {
            "created_at": today_str,
            "last_updated": today_str,
            "version": 1,
            "target_roles": [],
            "preferred_language": args.language or "",
            "years_of_experience": 0,
        },
        "resume_first_impression": {
            "immediate_impression": "",
            "standout_line": "",
            "unclear_points": [],
        },
        "matrix": [],
        "behavioral_stories": [],
        "interview_history": [],
        "adaptive_state": {
            "current_priority_topics": [],
            "maintenance_mode_topics": [],
            "avoidance_risk_topics": [],
        },
    }
    atomic_write_json(mpath, scaffold)

    gap_file = data_dir / "gap-report.md"
    if not gap_file.exists() or args.force:
        gap_file.write_text(
            "# Gap Report — Pending\n\nGap Analyzer 尚未运行。请先提供目标 JD，然后运行薄弱点分析。\n",
            encoding="utf-8",
        )

    print(f"初始化完成: {root}")
    return 0


def cmd_score(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).resolve()
    data = load_matrix(workspace)
    today = today_iso(args.date)
    adaptive = data["adaptive_state"]

    scored = [compute_score(entry, adaptive, today) for entry in data["matrix"]]
    scored.sort(key=lambda r: (-int(r["false_confidence"]), -r["score"], r["topic"]))

    top_items = scored[: args.top] if args.top > 0 else scored
    false_conf_topics = [r["topic"] for r in scored if r["false_confidence"]]

    result = {
        "date": today.isoformat(),
        "total_topics": len(scored),
        "false_confidence_count": len(false_conf_topics),
        "false_confidence_topics": false_conf_topics,
        "ranked": top_items,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"优先级评分（基准日期 {today.isoformat()}，共 {len(scored)} 个技能点）")
    if false_conf_topics:
        print(f"虚假自信警报 ({len(false_conf_topics)}): {', '.join(false_conf_topics)}")
    print("")
    for idx, item in enumerate(top_items, 1):
        tags: List[str] = []
        if item["false_confidence"]:
            tags.append("FALSE_CONFIDENCE")
        if item["in_cooldown"]:
            tags.append("COOLDOWN")
        if item["in_maintenance"]:
            tags.append("MAINTENANCE")
        tag_str = f" [{' | '.join(tags)}]" if tags else ""
        print(
            f"{idx}. {item['topic']} ({item['domain'] or '未分类'}) | "
            f"score={item['score']} | conf={item['confidence_score']} | "
            f"depth={item['implementation_depth']}{tag_str}"
        )
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).resolve()
    data = load_matrix(workspace)
    today = today_iso(args.date)
    adaptive = data["adaptive_state"]

    target_entry: Optional[Dict[str, Any]] = None
    for entry in data["matrix"]:
        if str(entry.get("topic", "")).strip().lower() == args.topic.strip().lower():
            target_entry = entry
            break

    if target_entry is None:
        if not args.add_if_missing:
            sys.exit(f"技能矩阵中未找到 topic '{args.topic}'（若为新盲区，请加 --add-if-missing）")
        target_entry = {
            "domain": args.domain or "未分类",
            "topic": args.topic.strip(),
            "self_rating": "了解",
            "project_depth": "低",
            "implementation_depth": args.depth or "surface",
            "project_evidence": args.evidence or "",
            "interview_exposure": "高",
            "risk_level": "🔴",
            "confidence_score": 0.2,
            "frequency_multiplier": 2.0,
            "last_tested": None,
            "correct_streak": 0,
            "cooldown_until": None,
            "related_topics": [],
            "avoidance_count": 0,
            "flags": ["NEW_BLIND_SPOT"],
        }
        data["matrix"].append(target_entry)

    old_conf = float(target_entry.get("confidence_score", 0.5))
    old_depth = str(target_entry.get("implementation_depth", "partial"))
    freq = float(target_entry.get("frequency_multiplier", 1.0))
    streak = int(target_entry.get("correct_streak", 0))
    avoidance = int(target_entry.get("avoidance_count", 0))
    flags = list(target_entry.get("flags", []))

    outcome = args.outcome
    if outcome == "FULL_SOLVE":
        new_conf = min(1.0, round(old_conf + 0.1, 2))
        freq = max(0.25, round(freq * 0.7, 2))
        streak += 1
        cooldown = (today + dt.timedelta(days=7)).isoformat()
        if new_conf >= 0.7 and "HIGH_RISK" in flags:
            flags.remove("HIGH_RISK")
        target_entry["risk_level"] = "🟢" if new_conf >= 0.75 else "🟡"
    elif outcome == "HINTED_SOLVE":
        new_conf = min(1.0, round(old_conf + 0.05, 2))
        freq = max(0.25, round(freq * 0.85, 2))
        streak += 1
        cooldown = (today + dt.timedelta(days=5)).isoformat()
    elif outcome == "PARTIAL":
        new_conf = max(0.0, round(old_conf - 0.05, 2))
        freq = min(4.0, round(freq * 2.0, 2))
        streak = 0
        cooldown = None
        target_entry["risk_level"] = "🔴" if new_conf <= 0.4 else "🟡"
    elif outcome == "STUCK":
        new_conf = max(0.0, round(old_conf - 0.1, 2))
        freq = min(4.0, round(freq * 2.0, 2))
        streak = 0
        cooldown = None
        if "HIGH_RISK" not in flags:
            flags.append("HIGH_RISK")
        target_entry["risk_level"] = "🔴"
    else:  # SKIPPED
        new_conf = old_conf
        avoidance += 1
        cooldown = target_entry.get("cooldown_until")

    target_entry["confidence_score"] = new_conf
    target_entry["frequency_multiplier"] = freq
    target_entry["correct_streak"] = streak
    target_entry["cooldown_until"] = cooldown
    target_entry["avoidance_count"] = avoidance
    target_entry["flags"] = flags
    target_entry["last_tested"] = today.isoformat()

    if args.depth:
        target_entry["implementation_depth"] = args.depth
    if args.evidence:
        prev = str(target_entry.get("project_evidence", "")).strip()
        target_entry["project_evidence"] = f"{prev}; {args.evidence}" if prev else args.evidence

    topic_name = target_entry["topic"]
    maint = adaptive["maintenance_mode_topics"]
    if streak >= 3 and topic_name not in maint:
        maint.append(topic_name)
    elif streak == 0 and topic_name in maint:
        maint.remove(topic_name)

    avoid_list = adaptive["avoidance_risk_topics"]
    if avoidance >= 3 and topic_name not in avoid_list:
        avoid_list.append(topic_name)

    # Recompute current_priority_topics (top 5 non-cooldown)
    ranked = [compute_score(e, adaptive, today) for e in data["matrix"]]
    ranked.sort(key=lambda r: (-int(r["false_confidence"]), -r["score"], r["topic"]))
    adaptive["current_priority_topics"] = [
        r["topic"] for r in ranked if not r["in_cooldown"] and r["score"] > 0
    ][:5]

    data["meta"]["last_updated"] = today.isoformat()
    atomic_write_json(matrix_path(workspace), data)

    summary = {
        "topic": topic_name,
        "outcome": outcome,
        "confidence": f"{old_conf} -> {new_conf}",
        "implementation_depth": f"{old_depth} -> {target_entry['implementation_depth']}",
        "frequency_multiplier": freq,
        "correct_streak": streak,
        "cooldown_until": cooldown,
        "avoidance_count": avoidance,
        "current_priority_topics": adaptive["current_priority_topics"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).resolve()
    data = load_matrix(workspace)
    today = today_iso(args.date)
    entries = data["matrix"]
    adaptive = data["adaptive_state"]

    depth_counts = {"surface": 0, "partial": 0, "deep": 0}
    risk_counts = {"🔴": 0, "🟡": 0, "🟢": 0}
    false_conf: List[str] = []

    for e in entries:
        d = str(e.get("implementation_depth", "partial"))
        if d in depth_counts:
            depth_counts[d] += 1
        r = str(e.get("risk_level", "🟡"))
        if r in risk_counts:
            risk_counts[r] += 1
        if is_false_confidence(e):
            false_conf.append(str(e.get("topic", "")))

    summary = {
        "date": today.isoformat(),
        "total_topics": len(entries),
        "domains": len({e.get("domain", "") for e in entries if e.get("domain")}),
        "depth_counts": depth_counts,
        "risk_counts": risk_counts,
        "false_confidence_topics": false_conf,
        "maintenance_mode_topics": adaptive.get("maintenance_mode_topics", []),
        "avoidance_risk_topics": adaptive.get("avoidance_risk_topics", []),
        "behavioral_stories": len(data.get("behavioral_stories", [])),
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"覆盖 {summary['domains']} 个领域 / {summary['total_topics']} 个技能点 | "
            f"高风险 {risk_counts['🔴']} | 纸面知识(surface) {depth_counts['surface']} | "
            f"深度实战(deep) {depth_counts['deep']} | 行为故事 {summary['behavioral_stories']}"
        )
        if false_conf:
            print(f"虚假自信警报 ({len(false_conf)}): {', '.join(false_conf)}")
    return 0


def cmd_next_session(args: argparse.Namespace) -> int:
    """Return a non-colliding session directory path for today (supports multiple sessions/day)."""
    workspace = Path(args.workspace).resolve()
    today_str = today_iso(args.date).isoformat()
    sessions_root = workspace / DATA_DIR_NAME / "sessions"
    candidate = sessions_root / today_str
    if not candidate.exists():
        print(candidate)
        return 0
    idx = 2
    while True:
        alt = sessions_root / f"{today_str}-{idx:02d}"
        if not alt.exists():
            print(alt)
            return 0
        idx += 1


def main() -> int:
    parser = argparse.ArgumentParser(description="InterviewPrepSkill 确定性技能矩阵引擎")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="初始化 .interviewprepskill/ 工作区")
    p_init.add_argument("workspace", help="工作区根目录")
    p_init.add_argument("--language", default="", help="首选编程语言（留空则由简历/JD 推断）")
    p_init.add_argument("--force", action="store_true", help="强制重置（自动备份旧状态到 archive/）")
    p_init.add_argument("--date", help="可选：覆盖基准日期 YYYY-MM-DD")
    p_init.set_defaults(func=cmd_init)

    p_score = sub.add_parser("score", help="按确定性公式计算今日训练优先级")
    p_score.add_argument("workspace", help="工作区根目录")
    p_score.add_argument("--top", type=int, default=5, help="输出前 N 项（0 表示全部）")
    p_score.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    p_score.add_argument("--date", help="可选：覆盖基准日期 YYYY-MM-DD")
    p_score.set_defaults(func=cmd_score)

    p_upd = sub.add_parser("update", help="按复盘结果原子更新 skill-matrix.json")
    p_upd.add_argument("workspace", help="工作区根目录")
    p_upd.add_argument("--topic", required=True, help="技能点名称")
    p_upd.add_argument("--outcome", required=True, choices=VALID_OUTCOMES, help="本题表现结果")
    p_upd.add_argument("--depth", choices=VALID_DEPTHS, help="可选：更新落地深度")
    p_upd.add_argument("--evidence", help="可选：追加落地证据备注")
    p_upd.add_argument("--add-if-missing", action="store_true", help="若为新盲区则自动加入矩阵")
    p_upd.add_argument("--domain", help="新增盲区时的领域分类")
    p_upd.add_argument("--date", help="可选：覆盖基准日期 YYYY-MM-DD")
    p_upd.set_defaults(func=cmd_update)

    p_stats = sub.add_parser("stats", help="查看当前技能矩阵概览统计")
    p_stats.add_argument("workspace", help="工作区根目录")
    p_stats.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    p_stats.add_argument("--date", help="可选：覆盖基准日期 YYYY-MM-DD")
    p_stats.set_defaults(func=cmd_stats)

    p_sess = sub.add_parser("next-session", help="获取不冲突的当日 session 目录路径")
    p_sess.add_argument("workspace", help="工作区根目录")
    p_sess.add_argument("--date", help="可选：覆盖基准日期 YYYY-MM-DD")
    p_sess.set_defaults(func=cmd_next_session)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
