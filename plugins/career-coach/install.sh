#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$SCRIPT_DIR/skills/career-coach"
CLAUDE_CMD_SRC="$SCRIPT_DIR/commands"
GEMINI_CMD_PREBUILT="$SCRIPT_DIR/adapters/gemini/commands"
SETTINGS_EXAMPLE="$SCRIPT_DIR/settings.example.json"

usage() {
  cat <<'EOF'
Career Coach 多平台一键安装脚本

用法:
  ./install.sh [选项]

选项:
  --claude        安装到 Claude Code (~/.claude/)
  --gemini        安装到 Gemini CLI (~/.gemini/)
  --workbuddy     安装到 腾讯云 WorkBuddy (~/.workbuddy/)
  --antigravity   安装到 Antigravity (~/.gemini/antigravity/)
  --codex         安装到 Codex (~/.codex/)
  --all           安装到本机已检测到的全部平台
  -h, --help      显示帮助

不带参数时，会自动检测本机已安装的客户端并安装。
EOF
}

copy_skill() {
  local target_skills_dir="$1"
  local dest="$target_skills_dir/career-coach"
  mkdir -p "$dest"
  rm -rf "$dest/templates" "$dest/references"
  cp -R "$SKILL_SRC/"* "$dest/"
}

install_claude() {
  echo "▶ 安装到 Claude Code (~/.claude)..."
  copy_skill "$HOME/.claude/skills"
  mkdir -p "$HOME/.claude/commands"
  cp "$CLAUDE_CMD_SRC"/career-*.md "$HOME/.claude/commands/"
  if [[ -f "$SETTINGS_EXAMPLE" ]]; then
    cp "$SETTINGS_EXAMPLE" "$HOME/.claude/settings.example.json"
  fi
  echo "  ✅ Skill:    ~/.claude/skills/career-coach/"
  echo "  ✅ Commands: ~/.claude/commands/career-*.md"
}

install_gemini() {
  echo "▶ 安装到 Gemini CLI (~/.gemini)..."
  copy_skill "$HOME/.gemini/skills"
  mkdir -p "$HOME/.gemini/commands"
  if [[ -d "$GEMINI_CMD_PREBUILT" ]] && compgen -G "$GEMINI_CMD_PREBUILT/career-*.toml" > /dev/null; then
    cp "$GEMINI_CMD_PREBUILT"/career-*.toml "$HOME/.gemini/commands/"
  elif command -v python3 >/dev/null 2>&1 && [[ -f "$SCRIPT_DIR/scripts/build-gemini-commands.py" ]]; then
    python3 "$SCRIPT_DIR/scripts/build-gemini-commands.py" "$HOME/.gemini/commands" >/dev/null
  else
    echo "  ⚠️ 未找到预构建的 .toml 命令且无 python3，仅安装了 Skill（仍可用自然语言触发）"
  fi
  echo "  ✅ Skill:    ~/.gemini/skills/career-coach/"
  echo "  ✅ Commands: ~/.gemini/commands/career-*.toml（进入 Gemini CLI 后运行 /commands reload 生效）"
}

install_workbuddy() {
  echo "▶ 安装到 WorkBuddy (~/.workbuddy)..."
  copy_skill "$HOME/.workbuddy/skills"
  echo "  ✅ Skill:    ~/.workbuddy/skills/career-coach/（重启或刷新 WorkBuddy 技能列表即可）"
}

install_antigravity() {
  echo "▶ 安装到 Antigravity (~/.gemini/antigravity)..."
  copy_skill "$HOME/.gemini/antigravity/skills"
  echo "  ✅ Skill:    ~/.gemini/antigravity/skills/career-coach/"
}

install_codex() {
  echo "▶ 安装到 Codex (~/.codex)..."
  copy_skill "$HOME/.codex/skills"
  echo "  ✅ Skill:    ~/.codex/skills/career-coach/"
}

if [[ ! -d "$SKILL_SRC" ]]; then
  echo "❌ 未找到 skills/career-coach 目录，请在项目或解压包根目录运行此脚本。"
  exit 1
fi

TARGETS=()
AUTO_DETECT=false

if [[ $# -eq 0 ]]; then
  AUTO_DETECT=true
else
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --claude) TARGETS+=("claude") ;;
      --gemini) TARGETS+=("gemini") ;;
      --workbuddy) TARGETS+=("workbuddy") ;;
      --antigravity) TARGETS+=("antigravity") ;;
      --codex) TARGETS+=("codex") ;;
      --all) AUTO_DETECT=true ;;
      -h|--help) usage; exit 0 ;;
      *) echo "❌ 未知参数: $1"; usage; exit 1 ;;
    esac
    shift
  done
fi

if [[ "$AUTO_DETECT" == true ]]; then
  [[ -d "$HOME/.claude" ]] && TARGETS+=("claude")
  [[ -d "$HOME/.gemini" ]] && TARGETS+=("gemini")
  [[ -d "$HOME/.gemini/antigravity" ]] && TARGETS+=("antigravity")
  [[ -d "$HOME/.workbuddy" ]] && TARGETS+=("workbuddy")
  [[ -d "$HOME/.codex" ]] && TARGETS+=("codex")

  if [[ ${#TARGETS[@]} -eq 0 ]]; then
    echo "⚠️ 未自动检测到已安装的客户端目录（~/.claude / ~/.gemini / ~/.workbuddy / ~/.codex）。"
    echo "请显式指定目标平台，例如："
    echo "  ./install.sh --claude"
    echo "  ./install.sh --gemini"
    echo "  ./install.sh --workbuddy"
    exit 1
  fi
fi

SKILL_VERSION="$(sed -n 's/^version:[[:space:]]*"\{0,1\}\([^"'"'"']*\)"\{0,1\}[[:space:]]*$/\1/p' "$SKILL_SRC/SKILL.md" | head -n 1)"
SKILL_VERSION="${SKILL_VERSION:-dev}"

echo "═════════════════════════════════════════════"
echo "  Career Coach v${SKILL_VERSION} 安装开始"
echo "═════════════════════════════════════════════"

for t in "${TARGETS[@]}"; do
  case "$t" in
    claude) install_claude ;;
    gemini) install_gemini ;;
    workbuddy) install_workbuddy ;;
    antigravity) install_antigravity ;;
    codex) install_codex ;;
  esac
done

echo ""
echo "🎉 安装完成！"
echo "👉 下一步：进入你的简历/求职资料文件夹，打开客户端后："
echo "   - Claude Code / Gemini CLI：运行 /career-init，再运行 /career-discover 挖掘核心优势"
echo "   - WorkBuddy / Antigravity / Codex：直接说“帮我初始化求职工作区”，再说“帮我挖掘我的优势长处”"
