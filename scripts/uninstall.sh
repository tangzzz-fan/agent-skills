#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LINT_SCRIPT="$SCRIPT_DIR/lint-skill.py"
SKILLS=("$@")

if [[ ${#SKILLS[@]} -gt 0 ]]; then
  META_JSON="$(python3 "$LINT_SCRIPT" --print-meta "${SKILLS[@]}")"
else
  META_JSON="$(python3 "$LINT_SCRIPT" --print-meta)"
fi

remove_if_exists() {
  local path="$1"
  if [[ -e "$path" ]]; then
    rm -rf "$path"
    echo "  🗑️ 已移除: $path"
  fi
}

while IFS=$'\t' read -r SKILL_NAME PKG_ROOT; do
  [[ -z "$SKILL_NAME" ]] && continue
  echo "▶ 卸载全局 Skill: ${SKILL_NAME}（不会删除各工作区内的本地数据）..."

  remove_if_exists "$HOME/.claude/skills/$SKILL_NAME"
  remove_if_exists "$HOME/.gemini/skills/$SKILL_NAME"
  remove_if_exists "$HOME/.gemini/antigravity/skills/$SKILL_NAME"
  remove_if_exists "$HOME/.workbuddy/skills/$SKILL_NAME"
  remove_if_exists "$HOME/.codex/skills/$SKILL_NAME"

  if [[ -d "$PKG_ROOT/commands" ]]; then
    for cmd_file in "$PKG_ROOT/commands/"*.md; do
      [[ -f "$cmd_file" ]] || continue
      base="$(basename "$cmd_file" .md)"
      remove_if_exists "$HOME/.claude/commands/${base}.md"
      remove_if_exists "$HOME/.gemini/commands/${base}.toml"
    done
  fi
done < <(python3 - "$META_JSON" <<'PY'
import json, sys
for item in json.loads(sys.argv[1]):
    print(f"{item['name']}\t{item['package_root']}")
PY
)

echo "✅ 卸载完成。"
