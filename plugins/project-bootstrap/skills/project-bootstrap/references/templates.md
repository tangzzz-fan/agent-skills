# Templates — 文件映射与变量清单

## 扁平命名规则

WorkBuddy 硬限制：`skills/<name>/` 内**最多一层子目录**。因此模板文件在 `templates/` 下用扁平名，由 `scripts/render.py` 的 `MANIFEST` 映射到目标路径：

| 模板文件 | 目标路径 | 层 | 条件 |
|---|---|---|---|
| `AGENTS.md.tmpl` | `AGENTS.md` | core | always |
| `workflow.md.tmpl` | `docs/agents/workflow.md` | core | always |
| `conventions.md.tmpl` | `docs/agents/conventions.md` | core | always |
| `domain.md.tmpl` | `docs/agents/domain.md` | core | always |
| `issue-tracker.md.tmpl` | `docs/agents/issue-tracker.md` | core | always |
| `triage-labels.md.tmpl` | `docs/agents/triage-labels.md` | core | always |
| `gitignore.append.tmpl` | `.gitignore`（追加） | core | always |
| `run-tests.sh.tmpl` | `Scripts/run-tests.sh` | xcode | 检测到 Xcode |
| `install-device.sh.tmpl` | `Scripts/install-device.sh` | xcode | 检测到 Xcode |
| `log-receiver.py.tmpl` | `Scripts/log-receiver.py` | xcode | 检测到 Xcode |
| `crop_mock.py.tmpl` | `.scratch/tools/crop_mock.py` | xcode | 可选 |
| `probe.py.tmpl` | `.scratch/tools/probe.py` | xcode | 可选 |
| `BUILD-DEVICE.md.tmpl` | `.workbuddy/memory/BUILD-DEVICE.md` | xcode | 检测到 Xcode |

新增模板：加文件 + 在 `render.py` 的 `MANIFEST` 登记 + 本表补行。

## 变量清单（values.json）

渲染器对**所有** `{{VAR}}` 要求提供取值，缺失即报错（绝不渲染成空）。以 `_` 开头的键（如 `_VERSION`）是元信息，不写进 `values` 快照。

### 通用（core）

| 变量 | 含义 | 来源 |
|---|---|---|
| `PROJECT_NAME` | 项目名（用于标题 / 工程名） | 工程配置或目录名 |
| `ISSUE_TRACKER_LINE` | AGENTS.md 里的 tracker 一句话 | 由 tracker 选择生成，如「本地 markdown `.scratch/` 模式」 |
| `STACK_CONVENTIONS_LINE` | AGENTS.md 里的技术栈约定补充 | 非 Xcode 项目写自己的栈约定；Xcode 可写设备抽象等 |

### iOS / macOS（stack: xcode）

| 变量 | 含义 | 示例 |
|---|---|---|
| `PROJECT_SLUG` | 小写短名，用于日志 / 产物前缀 | `myapp` |
| `SCHEME` | Xcode scheme 名 | `MyApp` |
| `TEST_TARGET` | 测试 target 名（脚本用法注释） | `MyAppTests` |
| `BUNDLE_ID` | 主 target bundle id | `com.example.myapp` |
| `SIM_UDID` | 默认模拟器 UDID | `00000000-0000-0000-0000-000000000000` |
| `DEVICE_UDID` | 唯一验收真机 UDID | 设备实际 UDID |
| `DEVICE_NAME` | 该真机备注名 | `验收机` |
| `LOG_PORT` | 日志接收端口 | `8099` |
| `LOG_FLAG` | App 日志上行启动参数名 | `-myappLogUpload` |
| `LOG_PATH` | 接收端 URL path | `myapp-log` |
| `SESSION_HEADER` | session 请求头名 | `X-MyApp-Session` |
| `SEQ_HEADER` | 序列请求头名 | `X-MyApp-Sequence` |
| `BORDER_RGB` | crop 锚点色元组 | `(205, 114, 34)` |
| `BORDER_TOL` | 锚点色容差 | `42` |
| `PHONE_SCALE` | 截图缩放比 | `3.0` |
| `CROP_MARGIN` | 默认外扩 pt | `10` |

### 元信息

| 变量 | 含义 |
|---|---|
| `_VERSION` | 本 skill 版本（写进 `_bootstrap.json`）；从 SKILL.md frontmatter 读 |

## 脱敏红线

- 模板里**不得**出现真实 UDID、团队 ID、内网域名、个人绝对路径 —— 一律 `{{VAR}}` 或占位。
- `values.json` 是**目标仓库本地文件**，用完即弃（或存目标仓库忽略区），不要提交进公开 skill 仓库。
- lint 会把 `/Users/<name>/`、`C:\Users\` 判为 error；模板里用 `$HOME` / `<WORKSPACE_ROOT>`。
