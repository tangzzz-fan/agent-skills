# Changelog — project-bootstrap

## 1.0.0 (2026-12-16)

- 首个版本。沉淀自 JoveInsight 与 jove-view 两仓的工程化配置实践。
- core 层：`AGENTS.md` 入口 + `docs/agents/` 五件套（workflow / conventions / domain / issue-tracker / triage-labels）+ `.gitignore` 追加规则。
- stack: xcode 层：`run-tests.sh`（simctl 看门狗 + 结论先取，明确不加 `-disable-sandbox` 以避免破坏 swift-collections 的 `import Builtin`）、`install-device.sh`（自动探测 LAN IP 带日志上行参数）、`log-receiver.py`、截图裁切/像素探针工具、`BUILD-DEVICE.md`。
- 版本戳 `docs/agents/_bootstrap.json` + 纯 Python 渲染器，支持幂等 `diff` / `refresh`，用户改过的文件不覆盖。
- 模板全脱敏：scheme / bundle id / UDID / 团队 ID / 内网域名一律 `{{VAR}}` 占位，项目特定值只落目标仓库。
