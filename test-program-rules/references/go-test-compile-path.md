# Go 测试编译路径

> 本文件从 test-program-rules/SKILL.md 下沉；原二级节标题层级整体上移一级，内容逐字保留。

## Go 测试编译路径（强制）

> 本节收编原 `go-test-compile-path-rules` 的强制约束（该独立 skill 已 merge_retire 并入本 skill）；只在“Go 测试路径会影响编译和扫描链路”这个问题上适用。

- Go 源码目录绝对不允许出现 `*_test.go`。
- 会被 Go 编译链路扫描的测试目录路径必须保持 ASCII，禁止中文进入 `go test ./...` 或 import path。
- 白盒同包诉求不是例外通道，也不得靠改生产代码换取可测性：按 `../test-strategy-rules/references/production-test-pollution.md` 的三级替代出路降级（黑盒验证 → 端到端行为断言 → 记为待补测风险），再把测试资产放回根 `test/` 的 ASCII 真实代码路径镜像。
- 若测试文件既违规落在源码目录，又属于散落资产，同时转交 `test-strategy-rules 的 test-asset-governance 条件路由` 处理迁移。
- 通过：源码目录无 `*_test.go`、Go 可编译测试路径为 ASCII、白盒诉求已按三级替代出路降级且未改动生产代码、测试资产回到中央测试根目录正确镜像路径；驳回：源码目录保留 `*_test.go`、中文进入 Go 可编译路径、为白盒可测性在生产代码开测试专用入口，或把白盒同包落地当长期特例。
