#!/usr/bin/env python3
"""Generate Gemini CLI .toml custom commands from canonical Claude Code commands/*.md.

Usage:
  build-gemini-commands.py [OUT_DIR]
  build-gemini-commands.py --src <COMMANDS_DIR> --out <OUT_DIR> [--pattern "*.md"]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def parse_frontmatter(text: str):
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if not match:
        return {}, text
    fm_block, body = match.group(1), match.group(2)
    meta = {}
    for line in fm_block.splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, body.strip()


def escape_toml_basic_string(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def convert_body_for_gemini(body: str) -> str:
    # Replace Claude Code's $ARGUMENTS with Gemini CLI's {{args}}
    body = body.replace("$ARGUMENTS", "{{args}}")
    # Escape backslashes and triple double-quotes for TOML multi-line basic strings
    body = body.replace("\\", "\\\\")
    body = body.replace('"""', '\\"\\"\\"')
    return body


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="将 Claude Code commands/*.md 编译为 Gemini CLI .toml 命令")
    parser.add_argument("positional_out", nargs="?", help="向后兼容位置参数：输出目录")
    parser.add_argument("--src", help="源 commands 目录（默认 <repo_root>/commands）")
    parser.add_argument("--out", help="输出目录（默认 <repo_root>/adapters/gemini/commands）")
    parser.add_argument("--pattern", default="*.md", help="匹配的命令文件 glob（默认 *.md）")
    args = parser.parse_args()

    src_dir = Path(args.src).resolve() if args.src else (repo_root / "commands")
    out_raw = args.out or args.positional_out
    out_dir = Path(out_raw).resolve() if out_raw else (repo_root / "adapters" / "gemini" / "commands")

    if not src_dir.is_dir():
        print(f"No commands directory found at {src_dir}; skipping.", file=sys.stderr)
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for md_file in sorted(src_dir.glob(args.pattern)):
        if md_file.name.lower() == "readme.md":
            continue
        raw = md_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        desc = meta.get("description", f"Custom command: /{md_file.stem}")
        gemini_body = convert_body_for_gemini(body)

        toml_content = (
            f'description = "{escape_toml_basic_string(desc)}"\n\n'
            f'prompt = """\n{gemini_body}\n"""\n'
        )
        out_path = out_dir / f"{md_file.stem}.toml"
        out_path.write_text(toml_content, encoding="utf-8")
        count += 1

    print(f"Generated {count} Gemini CLI command files in {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
