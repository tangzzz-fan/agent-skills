# project-bootstrap — 项目工程化引导

给任意仓库一键装上**可复用、可增长**的工程化配置。核心是「一份模板真值源 + 幂等渲染」，项目侧只保留渲染副本与本机取值。

## 它解决什么

团队/个人跨多个项目时，AGENTS.md、工作流配置、测试脚本、真机调试陷阱往往每个项目手抄一遍，久了互相漂移。本 skill 把这些沉淀成**版本化模板**：

- **复用**：新项目跑一遍 `/project-bootstrap`，探查→确认→渲染即落地。
- **增长**：模板改一处、升版本、重新分发；老项目 `/project-bootstrap refresh` 幂等升级，用户改过的文件会先冲突提示、绝不覆盖。
- **不泄密**：scheme、bundle id、设备 UDID、团队 ID、内网域名等**项目特定值永不进模板**，只在目标仓库本地。

## 能力

| 层 | 内容 |
|---|---|
| core（语言无关） | `AGENTS.md` 入口 + `docs/agents/` 五件套（workflow / conventions / domain / issue-tracker / triage-labels）+ `.gitignore` 追加 |
| stack: xcode | `Scripts/run-tests.sh`、`install-device.sh`、`log-receiver.py`，`.scratch/tools/` 截图工具，`.workbuddy/memory/BUILD-DEVICE.md` |
| meta | `docs/agents/_bootstrap.json` 版本戳（含每个目标文件 sha256，供 diff/refresh 用） |

配置内声明的纪律：Matt Pocock 规格驱动主流程（`ask-matt` 路由、`tdd`、`code-review`、`diagnosing-bugs`）、ponytail 质量门禁、本地 markdown issue tracker、**不写注释**、测试只证明行为、代码默认不提交。

## 用法

```
/project-bootstrap              # 完整初始化（探查 → 逐项确认 → 渲染 → 验证）
/project-bootstrap refresh      # 用新版模板幂等升级
/project-bootstrap scripts      # 只补某一层
/project-bootstrap diff         # 只读查看项目配置与模板的差异
```

自然语言同样触发：「初始化项目配置」「给新项目装上工程化配置」「套用 AGENTS.md 模板」「bootstrap this repo」「配置有没有落后」。

## 前置

- 目标仓库根目录需可写；skill 只写配置/文档/脚本，不碰业务代码。
- 若期望项目内真能调用这些 skills，需全局另装 Matt Pocock 全套与 ponytail（本 skill 只写「声明」，不负责安装技能本体）。
- 渲染器 `scripts/render.py` 仅用 Python 3 标准库，无外部依赖。

## 增长

改模板 →  bump `SKILL.md` / `plugin.json` / `marketplace.json` / `CHANGELOG.md` 四处版本 → `lint-skill.py --strict` → `package.sh project-bootstrap` → 重新分发。详见 `skills/project-bootstrap/references/growth.md`。

## License

MIT — tangzzz-fan
