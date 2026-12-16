#!/usr/bin/env python3
"""Render project-bootstrap templates into a target repository.

Pure stdlib. Reads templates/*.tmpl, substitutes {{VAR}} from values.json,
maps flattened template names to target paths via the manifest, and writes a
_bootstrap.json version stamp with per-target sha256 for drift detection.

Usage:
  render.py --templates <dir> --values <json> --out <repo-root> [--mode write|diff]
            [--confirm <path>] ...

Unknown placeholders are an error (never rendered blank). Targets whose sha256
diverges from the existing stamp are skipped unless --confirm <path> is given.
.gitignore is always append-only.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

MANIFEST = {
    "AGENTS.md.tmpl": "AGENTS.md",
    "workflow.md.tmpl": "docs/agents/workflow.md",
    "conventions.md.tmpl": "docs/agents/conventions.md",
    "domain.md.tmpl": "docs/agents/domain.md",
    "issue-tracker.md.tmpl": "docs/agents/issue-tracker.md",
    "triage-labels.md.tmpl": "docs/agents/triage-labels.md",
    "gitignore.append.tmpl": ".gitignore",
    "run-tests.sh.tmpl": "Scripts/run-tests.sh",
    "install-device.sh.tmpl": "Scripts/install-device.sh",
    "log-receiver.py.tmpl": "Scripts/log-receiver.py",
    "crop_mock.py.tmpl": ".scratch/tools/crop_mock.py",
    "probe.py.tmpl": ".scratch/tools/probe.py",
    "BUILD-DEVICE.md.tmpl": ".workbuddy/memory/BUILD-DEVICE.md",
}

APPEND_ONLY = {".gitignore"}


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def render_template(raw: str, values: dict) -> str:
    names = set(PLACEHOLDER.findall(raw))
    missing = sorted(n for n in names if n not in values)
    if missing:
        raise ValueError("未提供占位符取值: " + ", ".join(missing))
    return PLACEHOLDER.sub(lambda m: str(values[m.group(1)]), raw)


def load_stamp(out_root: Path) -> dict:
    p = out_root / "docs/agents/_bootstrap.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            return {}
    return {}


def main() -> int:
    ap = argparse.ArgumentParser(description="Render project-bootstrap templates")
    ap.add_argument("--templates", required=True)
    ap.add_argument("--values", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["write", "diff"], default="write")
    ap.add_argument("--confirm", action="append", default=[], help="target path allowed to overwrite on drift")
    ap.add_argument("--only", action="append", default=[], help="render only these template filenames")
    args = ap.parse_args()

    tpl_dir = Path(args.templates).expanduser().resolve()
    out_root = Path(args.out).expanduser().resolve()
    values = json.loads(Path(args.values).expanduser().read_text(encoding="utf-8"))
    version = values.get("_VERSION", "0.0.0")
    stamp = load_stamp(out_root)
    old_hashes = (stamp.get("targets") or {})

    selected = set(args.only) if args.only else set(MANIFEST)
    new_hashes = {}
    report = []

    for tpl_name in sorted(selected):
        if tpl_name not in MANIFEST:
            print("未知模板: " + tpl_name, file=sys.stderr)
            return 2
        tpl_path = tpl_dir / tpl_name
        if not tpl_path.exists():
            print("模板缺失: " + str(tpl_path), file=sys.stderr)
            return 2
        target_rel = MANIFEST[tpl_name]
        try:
            rendered = render_template(tpl_path.read_text(encoding="utf-8"), values)
        except ValueError as exc:
            print("渲染失败 " + tpl_name + ": " + str(exc), file=sys.stderr)
            return 3

        target_abs = out_root / target_rel
        existing = target_abs.read_text(encoding="utf-8") if target_abs.exists() else None
        digest = sha256(rendered)

        if target_rel in APPEND_ONLY:
            if existing is None:
                action = "create"
            elif rendered.strip() in existing:
                action = "skip(already present)"
            else:
                action = "append"
        else:
            if existing is None:
                action = "create"
            elif existing == rendered:
                action = "unchanged"
            elif target_rel in args.confirm:
                action = "overwrite(confirmed)"
            elif old_hashes.get(target_rel) == sha256(existing):
                action = "update(clean)"
            else:
                action = "CONFLICT(user edited)"

        report.append((target_rel, action))
        new_hashes[target_rel] = digest

        if args.mode == "write" and action in {
            "create", "append", "overwrite(confirmed)", "update(clean)"
        }:
            target_abs.parent.mkdir(parents=True, exist_ok=True)
            if action == "append":
                with target_abs.open("a", encoding="utf-8") as fh:
                    fh.write("\n" + rendered)
            else:
                target_abs.write_text(rendered, encoding="utf-8")

    if args.mode == "diff":
        for rel, action in report:
            print(action + "\t" + rel)
        return 0

    stamp_path = out_root / "docs/agents/_bootstrap.json"
    stamp_path.parent.mkdir(parents=True, exist_ok=True)
    stamp_out = {
        "version": version,
        "rendered_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "targets": new_hashes,
        "values": {k: v for k, v in values.items() if not k.startswith("_")},
    }
    stamp_path.write_text(
        json.dumps(stamp_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    for rel, action in report:
        print(action + "\t" + rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
