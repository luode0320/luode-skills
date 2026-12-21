# Pre/Post Gate 与回退

现有脚本始终归 `git-collaboration-rules` 所有，不迁移、不复制。

### 查找优先级

1. 本 Skill 的 `scripts/pre_commit_gate.sh`、`scripts/post_commit_gate.sh`。
2. 仓库根目录的 `scripts/pre_commit_gate.sh`、`scripts/post_commit_gate.sh`。
3. 两处均不存在或不可执行时，执行完整等价回退并在证据中标注“回退”。

不得仅因仓库根目录缺少脚本判定阻断；本 Skill 自带脚本可用时直接使用。

### 规则资产与被检仓库的路径分离

门禁脚本随 Skill 分发，被检对象是任意业务仓库，两者目录结构互不相同。路径口径固定为：

- **规则资产根**：门禁脚本与子门禁脚本所在目录，由脚本自身位置推导（`git-collaboration-rules/scripts/` 上溯两级），不依赖调用方当前目录。
- **被检仓库根**：`--root` 指定的业务仓库根目录，增量改动枚举与项目形态判定都取自这里。

因此在业务仓库执行门禁时，业务仓库根目录**不需要**存在 `git-collaboration-rules/` 等规则目录；被检仓库内的同名脚本不得被加载。跨项目调用共享 Skill 只读脚本不构成跨项目写入，无需授权。

### Pre gate

优先运行 `scripts/pre_commit_gate.sh "<title>"`。脚本或等价回退至少检查：

- 标题匹配 `<type>: [中文简要说明] 标题说明`。
- 同一业务目标的实现、测试与文档可以同笔提交，不按提交域拆开，也不因跨域混提阻断。
- Go 项目（仓库根存在 `go.mod`）本次新增或修改的 Go 测试必须位于根 `test/` 下；非 Go 项目中的示例与夹具项目按自身项目习惯组织测试文件，不套用该落点约束；历史 `doc/5-tests/` 只读保留、不再新增，不作为活动测试代码根。
- staged 不命中 `internal/service/[^/]+.go`。
- `git diff --cached --check` 通过。
- 代码项目最基本编译通过：按 `references/baseline-compile-gate.md` 选择入口并取得退出码 0；失败、超时或工具链缺失退出码为 19。
- 代码规则子门禁通过：第 8 步调用 `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only`，按聚合器当前子门禁集合执行（阻断级：注释头、硬编码、目录落点；提示级：测试伴随提示），其中目录落点子门禁以 `--diff-only` 只检查当前改动路径；任一阻断级子门禁判定为违规时退出码为 20。子门禁脚本缺失时同样以退出码 20 阻断，不得静默放行；真正不适用的子门禁按 `SKIP` 处理并在输出中说明原因；提示级子门禁结论为 `HINT`，只提示不阻断。

机械 gate 不替代 staged 基础代码核查与基础验收。

### 退出码索引

| 退出码 | 含义 |
|---|---|
| 11 | 缺少提交标题 |
| 12 | 标题格式不匹配 |
| 15 | Go 项目 `*_test.go` 未落在根 `test/`（非 Go 项目不触发） |
| 16 | staged 命中 `internal/service/*.go` 根目录直落 |
| 18 | staged diff 存在空白错误 |
| 19 | 代码项目最基本编译失败、超时或工具链缺失 |
| 20 | 代码规则子门禁失败或门禁脚本缺失 |

### Git hook 强制点

`pre_commit_gate.sh` 本身不保证被调用，需通过 `git-collaboration-rules/scripts/install_precommit_hook.py` 挂到 git hook：

- 安装：`python -B git-collaboration-rules/scripts/install_precommit_hook.py --install`
- 状态：`python -B git-collaboration-rules/scripts/install_precommit_hook.py --status`
- 回退：`python -B git-collaboration-rules/scripts/install_precommit_hook.py --uninstall`

安装按 git 的实际语义拆成两个 hook：`pre-commit` 跑代码规则子门禁（git 不传参数），`commit-msg` 取出标题并执行完整提交门禁（git 传信息文件路径）。不提供「无条件跳过全部门禁」的永久开关。

### 编译闸门回退

脚本不可用时，按 `references/baseline-compile-gate.md` 的标记表手工执行对应编译命令，并保留真实命令、退出码与关键输出作为证据；不得以“看起来没问题”或历史构建结果替代当场执行。

### 收口门禁入口（合并检查）

仓库级 Stop 门禁把收口期只读检查合并为 `--check repo-closeout` 一个入口，按改动范围短路执行（代码规则、污染扫描、skill 语料、描述审计、pua 一致性、来源路由、标点、前端静态、Markdown 链接完整性）。收口时优先调用这一个入口，不逐条重复起进程；单项检查只在需要定位具体失败项时单独运行。

### Post gate

提交后优先运行 `scripts/post_commit_gate.sh`。脚本缺失时至少检查 `git log -1 --pretty=%B` 不包含字面量 `\n`。失败时修正当前提交并重新验证，不得忽略失败继续下一次提交。

### 回退完整性

缺少任一等价检查、未标注回退或结果不满足成功标准，均视为门禁未完成，不得宣称提交闭环通过。
