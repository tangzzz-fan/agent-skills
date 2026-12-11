#!/usr/bin/env python3
"""Validate Agent Skills against WorkBuddy & multi-platform packaging standards.

Supports both single-skill repositories (`skills/<name>/SKILL.md`) and
multi-skill monorepos (`plugins/<pkg>/skills/<name>/SKILL.md`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REQUIRED_FRONTMATTER_FIELDS = (
    "name",
    "version",
    "author",
    "display_name",
    "display_name_en",
    "description",
    "description_zh",
    "description_en",
)

KEBAB_CASE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
ASCII_WORD_RE = re.compile(r"[A-Za-z]{2,}")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
PERSONAL_PATH_RE = re.compile(r"(/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|C:\\\\?Users\\\\?[A-Za-z0-9._-]+\\\\?)")
WIN_ILLEGAL_CHARS = set('<>:"|?*')
JUNK_NAMES = {".DS_Store", "Thumbs.db", "__pycache__"}


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, str]], str]:
    """Parse simple YAML frontmatter (single-line values and block scalars)."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n(.*))?$", text, re.DOTALL)
    if not match:
        return None, text

    fm_lines = match.group(1).splitlines()
    body = match.group(2) or ""
    meta: Dict[str, str] = {}

    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        if ":" not in line or line.startswith((" ", "\t")):
            i += 1
            continue

        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()

        if val in ("|", ">", "|-", ">-"):
            block_lines: List[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith((" ", "\t")) or not fm_lines[i].strip()):
                block_lines.append(fm_lines[i].strip())
                i += 1
            joiner = "\n" if val.startswith("|") else " "
            meta[key] = joiner.join(block_lines).strip()
            continue

        if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
            val = val[1:-1]
        meta[key] = val
        i += 1

    return meta, body


def find_package_root(skill_dir: Path) -> Path:
    """Resolve the owning package root (`<root>/skills/<name>` -> `<root>`)."""
    resolved = skill_dir.resolve()
    if resolved.parent.name == "skills":
        return resolved.parent.parent
    return resolved.parent


def discover_skill_dirs(repo_root: Path, targets: List[str]) -> List[Path]:
    """Discover skill directories from explicit targets or repository defaults."""
    found: List[Path] = []
    if targets:
        for raw in targets:
            candidate = Path(raw)
            if not candidate.is_absolute():
                candidate = repo_root / raw
            if candidate.is_file() and candidate.name == "SKILL.md":
                found.append(candidate.parent.resolve())
            elif (candidate / "SKILL.md").is_file():
                found.append(candidate.resolve())
            elif (candidate / "skills").is_dir():
                for skill_md in sorted((candidate / "skills").glob("*/SKILL.md")):
                    found.append(skill_md.parent.resolve())
            elif (repo_root / "skills" / raw / "SKILL.md").is_file():
                found.append((repo_root / "skills" / raw).resolve())
            elif (repo_root / "plugins" / raw / "skills").is_dir():
                for skill_md in sorted((repo_root / "plugins" / raw / "skills").glob("*/SKILL.md")):
                    found.append(skill_md.parent.resolve())
            else:
                nested = sorted(repo_root.glob(f"plugins/*/skills/{raw}/SKILL.md"))
                if nested:
                    for skill_md in nested:
                        found.append(skill_md.parent.resolve())
                else:
                    # Keep unresolved path so linter reports a clear missing error
                    found.append(candidate.resolve())
        return found

    for pattern in ("skills/*/SKILL.md", "plugins/*/skills/*/SKILL.md"):
        for skill_md in sorted(repo_root.glob(pattern)):
            found.append(skill_md.parent.resolve())
    return found


def strip_fenced_code_blocks(text: str) -> str:
    """Replace fenced code blocks with blank lines to preserve line numbers."""
    lines = text.splitlines()
    out: List[str] = []
    in_fence = False
    for line in lines:
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return "\n".join(out)


def lint_skill(skill_dir: Path, repo_root: Path) -> Tuple[List[str], List[str], Dict[str, str]]:
    """Return (errors, warnings, metadata) for a single skill directory."""
    errors: List[str] = []
    warnings: List[str] = []
    meta: Dict[str, str] = {}

    if not skill_dir.is_dir():
        return [f"Skill 目录不存在: {skill_dir}"], warnings, meta

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"缺少入口文件: {skill_md}"], warnings, meta

    dir_name = skill_dir.name
    if not KEBAB_CASE_RE.match(dir_name):
        errors.append(f"目录名 '{dir_name}' 必须是 kebab-case（仅小写字母、数字和连字符）")

    raw_text = skill_md.read_text(encoding="utf-8")
    parsed_meta, body = parse_frontmatter(raw_text)
    if parsed_meta is None:
        errors.append("SKILL.md 缺少合法的 YAML frontmatter（需以 --- 包裹）")
        return errors, warnings, meta
    meta = parsed_meta

    # 1. WorkBuddy required frontmatter fields
    for field in REQUIRED_FRONTMATTER_FIELDS:
        if not meta.get(field, "").strip():
            errors.append(f"SKILL.md frontmatter 缺少必填字段或为空: `{field}`（WorkBuddy 必填）")

    if meta.get("name") and meta["name"] != dir_name:
        errors.append(f"frontmatter `name` ('{meta['name']}') 与目录名 ('{dir_name}') 不一致")

    if meta.get("version") and not SEMVER_RE.match(meta["version"]):
        errors.append(f"frontmatter `version` ('{meta['version']}') 不符合语义化版本格式（如 1.0.0）")

    if meta.get("description_zh") and not CJK_RE.search(meta["description_zh"]):
        warnings.append("`description_zh` 未包含中文字符")

    if meta.get("description_en") and not ASCII_WORD_RE.search(meta["description_en"]):
        warnings.append("`description_en` 未包含英文描述")

    if not body.strip():
        errors.append("SKILL.md 正文为空")

    # 2. Version consistency with .claude-plugin/plugin.json (only for single-skill plugins)
    pkg_root = find_package_root(skill_dir)
    plugin_json = pkg_root / ".claude-plugin" / "plugin.json"
    sibling_skills = list((pkg_root / "skills").glob("*/SKILL.md")) if (pkg_root / "skills").is_dir() else []
    if plugin_json.is_file():
        try:
            pdata = json.loads(plugin_json.read_text(encoding="utf-8"))
            pver = str(pdata.get("version", "")).strip()
            sver = meta.get("version", "").strip()
            if len(sibling_skills) <= 1 and sver and pver and pver != sver:
                errors.append(
                    f"版本号不一致: SKILL.md 为 '{sver}'，但 {plugin_json.relative_to(repo_root)} 为 '{pver}'"
                )
        except Exception as exc:
            errors.append(f"无法解析 {plugin_json}: {exc}")

    # 3. Walk skill directory for packaging hygiene & self-containment
    skill_root_resolved = skill_dir.resolve()
    for dirpath, dirnames, filenames in os.walk(skill_root_resolved):
        curr = Path(dirpath)
        for dname in list(dirnames):
            if dname in JUNK_NAMES:
                warnings.append(f"发现冗余目录（打包时会跳过，建议删除）: {curr / dname}")
            if any(ch in WIN_ILLEGAL_CHARS for ch in dname) or dname.endswith((" ", ".")):
                errors.append(f"目录名包含 Windows 非法字符或尾随空格/点号: {curr / dname}")

        for fname in filenames:
            fpath = curr / fname
            if fname in JUNK_NAMES:
                warnings.append(f"发现系统垃圾文件（打包时会跳过，建议清理）: {fpath}")
            if any(ch in WIN_ILLEGAL_CHARS for ch in fname) or fname.endswith((" ", ".")):
                errors.append(f"文件名包含 Windows 非法字符或尾随空格/点号: {fpath}")

            rel_parts = fpath.relative_to(skill_root_resolved).parts
            if len(rel_parts) > 2:
                errors.append(
                    f"WorkBuddy 目录层级超限 ({'/'.join(rel_parts)}): Skill 包仅支持两级目录结构"
                    "（<skill-name>/<二级目录>/<文件>），请扁平化移除嵌套子目录"
                )

            if fpath.suffix.lower() != ".md":
                continue

            content = fpath.read_text(encoding="utf-8")
            prose = strip_fenced_code_blocks(content)
            rel_file = fpath.relative_to(skill_root_resolved)

            for lineno, line in enumerate(prose.splitlines(), start=1):
                # Check markdown links do not escape skill directory
                for match in MD_LINK_RE.finditer(line):
                    raw_target = match.group(1).strip().split()[0]
                    if raw_target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                        continue
                    target_path_str = raw_target.split("#", 1)[0].strip()
                    if not target_path_str:
                        continue
                    resolved_target = (fpath.parent / target_path_str).resolve()
                    try:
                        resolved_target.relative_to(skill_root_resolved)
                    except ValueError:
                        errors.append(
                            f"自包含违规 ({rel_file}:{lineno}): 链接 `{raw_target}` 超出 skills/{dir_name}/ 目录，"
                            "WorkBuddy 纯 Skill ZIP 打包后将失效"
                        )
                        continue
                    if not resolved_target.exists():
                        warnings.append(
                            f"内部链接目标不存在 ({rel_file}:{lineno}): `{raw_target}`"
                        )

                # Check accidental hardcoded personal home paths in prose
                pm = PERSONAL_PATH_RE.search(line)
                if pm:
                    warnings.append(
                        f"疑似硬编码本机个人路径 ({rel_file}:{lineno}): `{pm.group(0)}`，建议使用 $HOME 或占位符"
                    )

                # Check obvious parent-dir traversal outside skill folder
                if "../" in line:
                    for rel_ref in re.findall(r"(?:\.\./)+[A-Za-z0-9_.\-/]+", line):
                        resolved_ref = (fpath.parent / rel_ref).resolve()
                        try:
                            resolved_ref.relative_to(skill_root_resolved)
                        except ValueError:
                            errors.append(
                                f"自包含违规 ({rel_file}:{lineno}): 相对路径 `{rel_ref}` 越出了 Skill 目录"
                            )

    return errors, warnings, meta


def main() -> int:
    parser = argparse.ArgumentParser(
        description="校验 Skill 是否符合 WorkBuddy 与多平台自包含打包规范"
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="可选：指定 Skill 目录或名称（默认自动扫描 skills/* 与 plugins/*/skills/*）",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="严格模式：将告警（WARN）也视为失败",
    )
    parser.add_argument(
        "--print-meta",
        action="store_true",
        help="校验通过后以 JSON 输出发现的 Skill 元数据（供打包脚本复用）",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    skill_dirs = discover_skill_dirs(repo_root, args.targets)
    if not skill_dirs:
        print("❌ 未在仓库中发现任何 Skill（期望 skills/<name>/SKILL.md 或 plugins/<pkg>/skills/<name>/SKILL.md）", file=sys.stderr)
        return 1

    total_errors = 0
    total_warnings = 0
    results = []

    for skill_dir in skill_dirs:
        errors, warnings, meta = lint_skill(skill_dir, repo_root)
        total_errors += len(errors)
        total_warnings += len(warnings)

        pkg_root = find_package_root(skill_dir)
        results.append(
            {
                "name": meta.get("name", skill_dir.name),
                "version": meta.get("version", ""),
                "display_name": meta.get("display_name", ""),
                "skill_dir": str(skill_dir),
                "package_root": str(pkg_root),
            }
        )

        if not args.print_meta:
            rel_dir = (
                str(skill_dir.relative_to(repo_root))
                if skill_dir.is_relative_to(repo_root)
                else str(skill_dir)
            )
            status = "✅ PASS" if not errors and (not args.strict or not warnings) else "❌ FAIL"
            ver_tag = f" v{meta.get('version')}" if meta.get("version") else ""
            print(f"{status}  {rel_dir}{ver_tag}")
            for err in errors:
                print(f"   [ERROR] {err}")
            for warn in warnings:
                print(f"   [WARN]  {warn}")

    if total_errors > 0 or (args.strict and total_warnings > 0):
        if args.print_meta:
            print(f"Lint failed: {total_errors} error(s), {total_warnings} warning(s)", file=sys.stderr)
        return 1

    if args.print_meta:
        print(json.dumps(results, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
