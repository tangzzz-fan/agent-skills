# Growth — 模板如何增长与传播

这套机制的目标是：**改一处 → 全项目可升级**，且永不把某个项目的私有值污染回公共模板。

## 单一真值源

`skills/project-bootstrap/templates/` 是配置的唯一权威。项目里的是**渲染副本**，`docs/agents/_bootstrap.json` 记录来源版本、渲染时间和每个目标文件的 sha256。

## 一次增长的完整动作

1. **改模板**：在 `templates/` 改（或新增文件 + 登记 `render.py` 的 `MANIFEST` + 更新 `references/templates.md`）。
   - 新出现的重复模式要**参数化**成 `{{VAR}}`，不要硬编码某个项目的值。
2. **同步版本**（四处必须一致，lint 会校验 frontmatter ↔ plugin.json）：
   - `SKILL.md` frontmatter `version`
   - `plugin.json` `version`
   - 根目录 `.claude-plugin/marketplace.json` 对应条目 `version`（及 `metadata.version`）
   - `CHANGELOG.md` 追加一节
3. **校验**：从仓库根跑 `python3 scripts/lint-skill.py plugins/project-bootstrap --strict`。
4. **打包**：`./scripts/package.sh project-bootstrap`（产出 `dist/project-bootstrap-skill-v<ver>.zip` 与 cli bundle）。
5. **分发**：zip 上传 WorkBuddy，或走 `install.sh` 多平台安装。
6. **项目升级**：各项目 `/project-bootstrap refresh` —— 幂等对比，用户没动过的文件覆盖升级，动过的提示冲突。

## 什么时候该加模板 vs 加变量

| 情形 | 做法 |
|---|---|
| 所有项目都该有的新配置文件 | 加模板 + MANIFEST 登记 |
| 只有部分项目需要的层 | 加模板，用 `--only` / 层条件控制是否渲染 |
| 值因项目而异（scheme / UDID / 端口） | 加 `{{VAR}}`，写进 values.json，绝不进模板 |
| 某项目的特殊约定 | 留在那个项目本地，不进 skill（除非能干净参数化并普遍适用） |

## 与 setup-matt-pocock-skills 的关系

- `setup-matt-pocock-skills` 只配置三件事：issue tracker / triage labels / domain docs 的**约定指针**。
- 本 skill 是它的超集：除上述约定外，还落地 AGENTS.md 入口、完整工作流、测试 / 真机脚本、调试手册，并带版本戳与幂等升级。
- 两者不冲突：已跑过 setup 的项目，本 skill 会以 `_bootstrap.json` 独立管理自己拥有的文件；issue tracker 选择保持一致即可（推荐都是本地 markdown）。

## 版本兼容

- 渲染器对未知 `{{VAR}}` 报错而非留空 ⇒ 模板加了新变量时，老 values.json 会立即暴露缺项，不会静默产出坏配置。
- `_bootstrap.json` 的版本号仅供人读与 diff 判断；升级实际按目标文件 sha256 比对，不依赖版本字符串做覆盖决策。
