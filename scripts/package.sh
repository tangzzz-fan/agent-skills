#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DIST_DIR="$REPO_ROOT/dist"
LINT_SCRIPT="$SCRIPT_DIR/lint-skill.py"
GEMINI_BUILD_SCRIPT="$SCRIPT_DIR/build-gemini-commands.py"

SKILL_ONLY=false
SKIP_LINT=false
VERSION_OVERRIDE=""
TARGETS=()

usage() {
  cat <<'EOF'
通用多平台 Agent Skill 校验与打包脚本
兼容单 Skill 仓库 (skills/<name>/) 与多 Skill 合集仓 (plugins/<pkg>/skills/<name>/)

用法:
  ./scripts/package.sh [SKILL...] [选项]

示例:
  ./scripts/package.sh                       # 自动校验并打包仓库内全部 Skill（版本从 SKILL.md 自动读取）
  ./scripts/package.sh career-coach          # 仅打包指定 Skill
  ./scripts/package.sh career-coach --skill-only  # 仅产出 WorkBuddy 上传用的纯 Skill ZIP
  ./scripts/package.sh --version 2.0.2       # 手动覆盖产出版本号

选项:
  --skill-only       仅打包纯 Skill ZIP（跳过 CLI Bundle）
  --skip-lint        跳过打包前的 WorkBuddy/自包含规范校验（不推荐）
  --version <ver>    覆盖 SKILL.md 中的版本号
  -h, --help         显示帮助
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skill-only) SKILL_ONLY=true ;;
    --skip-lint) SKIP_LINT=true ;;
    --version)
      shift
      if [[ $# -eq 0 ]]; then
        echo "❌ --version 缺少参数值" >&2
        exit 1
      fi
      VERSION_OVERRIDE="$1"
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      # 向后兼容旧用法：`./scripts/package.sh 2.0.1`
      if [[ -z "$VERSION_OVERRIDE" && "$1" =~ ^[0-9]+\.[0-9]+\.[0-9]+([-.][0-9A-Za-z.]+)?$ ]]; then
        VERSION_OVERRIDE="$1"
      else
        TARGETS+=("$1")
      fi
      ;;
  esac
  shift
done

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

mkdir -p "$DIST_DIR"

zip_utf8() {
  local base_dir="$1"
  local target_dir="$2"
  local out_zip="$3"
  python3 - "$base_dir" "$target_dir" "$out_zip" <<'PY'
import os, stat, sys, zipfile

base_dir, target_dir, out_zip = sys.argv[1], sys.argv[2], sys.argv[3]
root = os.path.join(base_dir, target_dir)
skip_names = {".DS_Store", "Thumbs.db", "__pycache__"}

with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in skip_names)
        filenames.sort()
        for fname in filenames:
            if fname in skip_names:
                continue
            full_path = os.path.join(dirpath, fname)
            arcname = os.path.relpath(full_path, base_dir)
            st = os.stat(full_path)
            zi = zipfile.ZipInfo(arcname)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.flag_bits |= 0x800  # UTF-8 filename flag for Windows/macOS/Linux compatibility
            zi.external_attr = (stat.S_IFREG | (st.st_mode & 0o777)) << 16
            with open(full_path, "rb") as f:
                zf.writestr(zi, f.read())
PY
}

# 1. 运行规范校验并提取 Skill 元数据
if [[ "$SKIP_LINT" == false ]]; then
  echo "🔍 运行发布前规范校验 (lint-skill.py)..."
  if [[ ${#TARGETS[@]} -gt 0 ]]; then
    python3 "$LINT_SCRIPT" "${TARGETS[@]}"
  else
    python3 "$LINT_SCRIPT"
  fi
  echo ""
fi

if [[ ${#TARGETS[@]} -gt 0 ]]; then
  META_JSON="$(python3 "$LINT_SCRIPT" --print-meta "${TARGETS[@]}")"
else
  META_JSON="$(python3 "$LINT_SCRIPT" --print-meta)"
fi

BUILT_FILES=()

while IFS=$'\t' read -r SKILL_NAME SKILL_VERSION SKILL_DIR PKG_ROOT; do
  [[ -z "$SKILL_NAME" ]] && continue
  VER="${VERSION_OVERRIDE:-$SKILL_VERSION}"
  if [[ -z "$VER" ]]; then
    echo "❌ Skill '$SKILL_NAME' 缺少版本号，请在 SKILL.md frontmatter 中设置 version" >&2
    exit 1
  fi

  echo "📦 开始打包 ${SKILL_NAME} v${VER}..."

  # A. Pure self-contained Skill ZIP (WorkBuddy GUI upload / Gemini / Antigravity / Codex)
  SKILL_STAGE="$TMP_DIR/skill-stage-${SKILL_NAME}"
  rm -rf "$SKILL_STAGE"
  mkdir -p "$SKILL_STAGE/$SKILL_NAME"
  cp -R "$SKILL_DIR/"* "$SKILL_STAGE/$SKILL_NAME/"

  SKILL_ZIP="$DIST_DIR/${SKILL_NAME}-skill-v${VER}.zip"
  rm -f "$SKILL_ZIP"
  zip_utf8 "$SKILL_STAGE" "$SKILL_NAME" "$SKILL_ZIP"
  BUILT_FILES+=("$SKILL_ZIP")
  echo "  ✅ 通用纯 Skill 包（WorkBuddy 界面直接上传 / 各平台导入）:"
  echo "     $SKILL_ZIP"

  # B. Full Multi-Platform CLI Bundle ZIP (if package has install.sh or commands/)
  if [[ "$SKILL_ONLY" == false ]] && { [[ -f "$PKG_ROOT/install.sh" ]] || [[ -d "$PKG_ROOT/commands" ]]; }; then
    BUNDLE_NAME="${SKILL_NAME}-v${VER}"
    BUNDLE_STAGE="$TMP_DIR/bundle-stage-${SKILL_NAME}/$BUNDLE_NAME"
    rm -rf "$TMP_DIR/bundle-stage-${SKILL_NAME}"
    mkdir -p "$BUNDLE_STAGE/skills/$SKILL_NAME"
    cp -R "$SKILL_DIR/"* "$BUNDLE_STAGE/skills/$SKILL_NAME/"

    for f in install.sh uninstall.sh README.md LICENSE settings.example.json; do
      if [[ -f "$PKG_ROOT/$f" ]]; then
        cp "$PKG_ROOT/$f" "$BUNDLE_STAGE/"
      fi
    done
    [[ -f "$BUNDLE_STAGE/install.sh" ]] && chmod +x "$BUNDLE_STAGE/install.sh"
    [[ -f "$BUNDLE_STAGE/uninstall.sh" ]] && chmod +x "$BUNDLE_STAGE/uninstall.sh"

    if [[ -f "$PKG_ROOT/.claude-plugin/plugin.json" ]]; then
      mkdir -p "$BUNDLE_STAGE/.claude-plugin"
      cp "$PKG_ROOT/.claude-plugin/plugin.json" "$BUNDLE_STAGE/.claude-plugin/"
    fi

    if [[ -d "$PKG_ROOT/docs" ]]; then
      mkdir -p "$BUNDLE_STAGE/docs"
      cp -R "$PKG_ROOT/docs/"* "$BUNDLE_STAGE/docs/"
    fi

    if [[ -d "$PKG_ROOT/commands" ]]; then
      mkdir -p "$BUNDLE_STAGE/commands" "$BUNDLE_STAGE/adapters/gemini/commands"
      cp "$PKG_ROOT/commands/"*.md "$BUNDLE_STAGE/commands/" 2>/dev/null || true
      if [[ -f "$GEMINI_BUILD_SCRIPT" ]]; then
        python3 "$GEMINI_BUILD_SCRIPT" \
          --src "$PKG_ROOT/commands" \
          --out "$BUNDLE_STAGE/adapters/gemini/commands" >/dev/null
      fi
    fi

    BUNDLE_ZIP="$DIST_DIR/${SKILL_NAME}-cli-bundle-v${VER}.zip"
    rm -f "$BUNDLE_ZIP"
    zip_utf8 "$TMP_DIR/bundle-stage-${SKILL_NAME}" "$BUNDLE_NAME" "$BUNDLE_ZIP"
    BUILT_FILES+=("$BUNDLE_ZIP")
    echo "  ✅ 多平台全功能 CLI 安装包:"
    echo "     $BUNDLE_ZIP"
  fi
  echo ""
done < <(python3 - "$META_JSON" <<'PY'
import json, sys
for item in json.loads(sys.argv[1]):
    print(f"{item['name']}\t{item['version']}\t{item['skill_dir']}\t{item['package_root']}")
PY
)

echo "🎉 打包完成！"
if [[ ${#BUILT_FILES[@]} -gt 0 ]]; then
  ls -lh "${BUILT_FILES[@]}"
fi
