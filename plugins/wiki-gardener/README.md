# Wiki Gardener Suite（自生长知识库套件）

> 用 AI 帮你养一个会自己整理的纯 Markdown 笔记库（兼容 **WorkBuddy / Claude Code / Gemini CLI / Antigravity / Codex / Cursor**）。
> 零第三方 Python 依赖，不绑定单一行业，不覆盖你的原有笔记。

---

## 套件包含的 6 个原创 Skill

| Skill | 版本 | 角色定位 | 典型触发语 |
|---|---|---|---|
| **wiki-gardener**（知识库园丁） | `v1.3.1` | 建库、收纳吸附、零依赖去重扫描、健康体检 | 「帮我初始化一个知识库」「整理一下 inbox」「给知识库做个体检」 |
| **domain-expert**（领域专家） | `v1.2.2` | 按任意自定义领域执笔成文或做事实性审稿 | 「以 XX 专家身份写一篇笔记」「帮我审查这篇草稿」 |
| **setup-knowledge-skills**（安装后引导） | `v1.4.0` | 探测已装技能、确认 vault 路径、指路交接 | 「运行 setup-knowledge-skills」「刚装完知识库技能，带我开始」 |
| **review-reviser**（审查修订助手） | `v1.0.1` | 按领域专家审查报告逐条修订草稿并产出账本 | 「按审查报告修订」「逐条应用 findings」 |
| **knowledge-quiz**（知识库测验复习） | `v1.0.1` | 基于已入库知识逐题测验与间隔复习 | 「用已入库知识考我」「错题复习」 |
| **knowledge-map**（知识结构与掌握地图） | `v1.0.1` | 只读生成可追溯 Mermaid 结构图与个人掌握图 | 「生成知识地图」「把已入库知识做成掌握地图」 |

协作主链路：

```text
零散思路 → domain-expert 执笔/审稿 → review-reviser 逐条修订 → 10_inbox/
  → wiki-gardener 吸附挂载 → 20_领域/
  → knowledge-quiz 逐题测验 → 00_系统/学习记录/
  → knowledge-map 导出掌握地图 → 90_export/
```

---

## 安装与打包

### 方式 1：腾讯云 WorkBuddy（界面直接上传 `.zip`）

在合集仓库根目录运行：

```bash
./scripts/package.sh wiki-gardener --skill-only
```

会在 `dist/` 为本套件中的 6 个 Skill 分别生成独立 `.zip` 包（已通过 WorkBuddy 元数据与自包含校验，并启用 UTF-8 标志位防止 Windows 中文文件名乱码）：

- `dist/wiki-gardener-skill-v1.3.1.zip`
- `dist/domain-expert-skill-v1.2.2.zip`
- `dist/setup-knowledge-skills-skill-v1.4.0.zip`
- `dist/review-reviser-skill-v1.0.1.zip`
- `dist/knowledge-quiz-skill-v1.0.1.zip`
- `dist/knowledge-map-skill-v1.0.1.zip`

按需上传单个或多个 `.zip` 至 WorkBuddy →「技能」→「添加技能 / 上传技能包」（切勿解压）。

### 方式 2：多平台一键脚本安装

在合集仓库根目录运行：

```bash
# 安装整套 6 个知识库 Skill
./scripts/install.sh wiki-gardener --workbuddy
./scripts/install.sh wiki-gardener --claude
./scripts/install.sh wiki-gardener --gemini
./scripts/install.sh wiki-gardener --antigravity

# 或按需仅安装其中单个 Skill
./scripts/install.sh knowledge-quiz --workbuddy
```

### 方式 3：Claude Code 插件加载

```bash
claude --plugin-dir ./plugins/wiki-gardener
```

---

## v1.3.0 / v1.4.0 针对 WorkBuddy 的专项优化

1. **去重脚本完全零依赖**：`wiki-gardener/scripts/dup_scan.py` 重写为纯 Python 3 标准库实现字符级 2–3 gram TF-IDF 余弦相似度，不再需要 `pip install scikit-learn`，并修复扫描范围排除 `90_export/`。
2. **多平台自动探测补全**：`setup-knowledge-skills` 新增 WorkBuddy（macOS/Linux 与 Windows 路径）、Gemini CLI、Antigravity 技能目录探测，并移除仓外文档死链。
3. **完整双语元数据与严格自包含**：6 个 Skill 均补齐 WorkBuddy 必填双语 frontmatter，全部通过 `python3 scripts/lint-skill.py --strict`。

---

## 许可证

MIT License
