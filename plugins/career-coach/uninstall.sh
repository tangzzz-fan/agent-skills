#!/usr/bin/env bash
set -euo pipefail

echo "正在检查并卸载全局安装的 Career Coach（不会删除你各求职文件夹内的 .career-coach/ 数据）..."

remove_if_exists() {
  local path="$1"
  if [[ -e "$path" ]]; then
    rm -rf "$path"
    echo "  🗑️ 已移除: $path"
  fi
}

remove_if_exists "$HOME/.claude/skills/career-coach"
rm -f "$HOME/.claude/commands"/career-*.md 2>/dev/null || true

remove_if_exists "$HOME/.gemini/skills/career-coach"
rm -f "$HOME/.gemini/commands"/career-*.toml 2>/dev/null || true

remove_if_exists "$HOME/.gemini/antigravity/skills/career-coach"
remove_if_exists "$HOME/.workbuddy/skills/career-coach"
remove_if_exists "$HOME/.codex/skills/career-coach"

echo "✅ 卸载完成。你的个人求职数据仍安全保留在各自工作区的 .career-coach/ 目录中。"
