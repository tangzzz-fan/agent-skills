#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
LINT_SCRIPT="$SCRIPT_DIR/lint-skill.py"
GEMINI_BUILD_SCRIPT="$SCRIPT_DIR/build-gemini-commands.py"

PLATFORMS=()
SKILLS=()
AUTO_DETECT=true

usage() {
  cat <<'EOF'
Agent Skills 合集仓多平台一键安装脚本

用法:
  ./scripts/install.sh [SKILL...] [平台选项]

示例:
  ./scripts/install.sh                           # 安装全部 Skill 到本机自动检测的客户端
  ./scripts/install.sh career-coach              # 仅安装 career-coach
  ./scripts/install.sh career-coach --workbuddy  # 仅安装 career-coach 到 WorkBuddy
  ./scripts/install.sh --claude --gemini         # 安装全部 Skill 到 Claude Code 和 Gemini CLI

平台选项:
  --claude        安装到 Claude Code (~/.claude/)
  --gemini        安装到 Gemini CLI (~/.gemini/)
  --workbuddy     安装到 腾讯云 WorkBuddy (~/.workbuddy/)
  --antigravity   安装到 Antigravity (~/.gemini/antigravity/)
  --codex         安装到 Codex (~/.codex/)
  --all           自动检测本机已安装的全部平台
  -h, --help      显示帮助
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude) PLATFORMS+=("claude"); AUTO_DETECT=false ;;
    --gemini) PLATFORMS+=("gemini"); AUTO_DETECT=false ;;
    --workbuddy) PLATFORMS+=("workbuddy"); AUTO_DETECT=false ;;
    --antigravity) PLATFORMS+=("antigravity"); AUTO_DETECT=false ;;
    --codex) PLATFORMS+=("codex"); AUTO_DETECT=false ;;
    --all) AUTO_DETECT=true ;;
    -h|--help) usage; exit 0 ;;
    --*) echo "❌ 未知选项: $1" >&2; usage; exit 1 ;;
    *) SKILLS+=("$1") ;;
  esac
  shift
done

if [[ "$AUTO_DETECT" == true ]]; then
  [[ -d "$HOME/.claude" ]] && PLATFORMS+=("claude")
  [[ -d "$HOME/.gemini" ]] && PLATFORMS+=("gemini")
  [[ -d "$HOME/.gemini/antigravity" ]] && PLATFORMS+=("antigravity")
  [[ -d "$HOME/.workbuddy" ]] && PLATFORMS+=("workbuddy")
  [[ -d "$HOME/.codex" ]] && PLATFORMS+=("codex")

  if [[ ${#PLATFORMS[@]} -eq 0 ]]; then
    echo "⚠️ 未自动检测到已安装的客户端目录（~/.claude / ~/.gemini / ~/.workbuddy / ~/.codex）。"
    echo "请显式指定目标平台，例如：./scripts/install.sh career-coach --workbuddy"
    exit 1
  fi
fi

if [[ ${#SKILLS[@]} -gt 0 ]]; then
  META_JSON="$(python3 "$LINT_SCRIPT" --print-meta "${SKILLS[@]}")"
else
  META_JSON="$(python3 "$LINT_SCRIPT" --print-meta)"
fi

copy_skill_dir() {
  local src_dir="$1"
  local skill_name="$2"
  local target_skills_dir="$3"
  local dest="$target_skills_dir/$skill_name"
  mkdir -p "$dest"
  rm -rf "$dest/templates" "$dest/references"
  cp -R "$src_dir/"* "$dest/"
}

while IFS=$'\t' read -r SKILL_NAME SKILL_VER SKILL_DIR PKG_ROOT; do
  [[ -z "$SKILL_NAME" ]] && continue
  echo "═════════════════════════════════════════════"
  echo "  安装 Skill: ${SKILL_NAME} v${SKILL_VER}"
  echo "═════════════════════════════════════════════"

  for p in "${PLATFORMS[@]}"; do
    case "$p" in
      claude)
        copy_skill_dir "$SKILL_DIR" "$SKILL_NAME" "$HOME/.claude/skills"
        echo "  ✅ Claude Code Skill: ~/.claude/skills/${SKILL_NAME}/"
        if [[ -d "$PKG_ROOT/commands" ]]; then
          mkdir -p "$HOME/.claude/commands"
          cp "$PKG_ROOT/commands/"*.md "$HOME/.claude/commands/" 2>/dev/null || true
          echo "  ✅ Claude Code Commands: ~/.claude/commands/（已复制）"
        fi
        ;;
      gemini)
        copy_skill_dir "$SKILL_DIR" "$SKILL_NAME" "$HOME/.gemini/skills"
        echo "  ✅ Gemini CLI Skill: ~/.gemini/skills/${SKILL_NAME}/"
        if [[ -d "$PKG_ROOT/commands" ]] && command -v python3 >/dev/null 2>&1; then
          mkdir -p "$HOME/.gemini/commands"
          python3 "$GEMINI_BUILD_SCRIPT" --src "$PKG_ROOT/commands" --out "$HOME/.gemini/commands" >/dev/null
          echo "  ✅ Gemini CLI Commands: ~/.gemini/commands/*.toml（进入 Gemini CLI 后运行 /commands reload 生效）"
        fi
        ;;
      workbuddy)
        copy_skill_dir "$SKILL_DIR" "$SKILL_NAME" "$HOME/.workbuddy/skills"
        echo "  ✅ WorkBuddy Skill: ~/.workbuddy/skills/${SKILL_NAME}/"
        ;;
      antigravity)
        copy_skill_dir "$SKILL_DIR" "$SKILL_NAME" "$HOME/.gemini/antigravity/skills"
        echo "  ✅ Antigravity Skill: ~/.gemini/antigravity/skills/${SKILL_NAME}/"
        ;;
      codex)
        copy_skill_dir "$SKILL_DIR" "$SKILL_NAME" "$HOME/.codex/skills"
        echo "  ✅ Codex Skill: ~/.codex/skills/${SKILL_NAME}/"
        ;;
    esac
  done
  echo ""
done < <(python3 - "$META_JSON" <<'PY'
import json, sys
for item in json.loads(sys.argv[1]):
    print(f"{item['name']}\t{item['version']}\t{item['skill_dir']}\t{item['package_root']}")
PY
)

echo "🎉 安装完成！"
