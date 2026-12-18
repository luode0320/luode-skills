# 命名模板

本文件定义当前有效命名模板与历史只读模板。模板调整时，应先修改 `path-map.yaml`，这里负责补充说明。

## 当前有效模板

- 项目设计（唯一总架构与目录树文档）：`项目设计.md`
  - 兼容读取历史别名：`架构设计.md`、`项目大纲.md`、`系统设计.md`、`项目说明.md`
- 单文件测试：`<源码相对路径>/<名称>.<ext> -> test/<源码相对路径>/<名称>_test.<ext>`
- 源码关联模拟程序：`<源码相对路径>/<名称>.<ext> -> test/<源码相对路径>/<名称>_{mock|stub|fake}.<ext>`；必须与被测源码路径镜像
- 目录级测试：`test/<被测源码目录>/<主题>_test.<ext>`
- Python 发现模式：`*_test.py`；禁止新建 `test_*.py`
- Go：`test/<源码相对路径>/<主题>_test.go`，包名为外部 `<target>_test`，仅导入导出 API；源码目录禁止 `*_test.go`
- 上线接口测试机器产物根：`test/release-artifacts/YYYY-MM-DD_HHmmss_release-interface-test/`
- 临时测试数据：`test/<skill>/temp/`
- 项目本地 skill：`skills/<topic>/SKILL.md`，`<topic>` 使用 ASCII 主题名并统一 `-rules` 后缀
- 运行时 Mock 文件：`<源码相对路径>/<名称>.<ext> -> mock/<源码相对路径>/<名称>_{mock|stub|fake}.<ext>`；必须以 `//go:build mock` 开头，包名约定 `mock_<源包名>`

补充要求：

- 会被 Go 工具链扫描或编译的路径必须保持 ASCII。
- 过程记录（需求、实施、测试证据、风格回归结论）默认留在会话内，不落盘、不要求命名。
- 用户当轮明确要求落盘文档时，写入用户指定路径，按 `YYYY-MM-DD_HHmmss_<中文主题>.md` 命名，不默认写入 `doc/`。

## 历史只读模板

以下路径与命名仅用于识别历史 `doc/` 文档，只读兼容，不再新建、不再强制校验。

- 历史架构文档：`doc/1-架构/1-总架构.md`、`doc/1-架构/2-目录树.md`、`doc/1-架构/3-模块职责.md`、`doc/1-架构/4-主要业务链路.md`
- 历史需求文档：`doc/2-需求/YYYY-MM-DD_HHmmss_<需求中文简介标题>.md`
- 历史实施文档：`doc/3-实施/YYYY-MM-DD_HHmmss_<来源对象标识>_实施总览.md`、`doc/3-实施/YYYY-MM-DD_HHmmss_<来源对象标识>_实施周期NN_<周期中文主题>.md`
- 历史 Bug 主文档：`doc/4-bugs/YYYY-MM-DD_HHmmss_问题中文简介.md`
- 历史测试主文档：`doc/5-tests/YYYY-MM-DD_HHmmss_<测试任务中文主题>.md`
- 历史接口基线目录：`doc/5-tests/基线/`
- 历史风格回归文档：`doc/<阶段序号>-<英文阶段名>/YYYY-MM-DD_HHmmss_<来源对象标识>_<阶段序号>-<英文阶段名>.md`
- 历史验收文档：`doc/<阶段序号>-<中文阶段名>/`
- 历史图片资产：`doc/data/images/<文档同名主干>.<素材标识>-v<版本>.<扩展名>`

## skill 域

- 项目专属 skill 默认放在 `skills/` 下。
- 子 skill 建议目录：`skills/<topic>/SKILL.md`。
- `<topic>` 建议使用 ASCII 主题名并统一 `-rules` 后缀，便于跨平台和工具扫描。

## 根目录项目设计主入口

- 项目设计主入口：`项目设计.md`

补充要求：

- 允许兼容读取 `架构设计.md`、`项目大纲.md`、`系统设计.md`、`项目说明.md` 等历史同类文件。
- 如果当前仓库已经存在上述历史别名，后续分析和同步时应尽量收口到根目录 `项目设计.md`。
- `项目设计.md` 是唯一总架构与目录树组合文档；不再在 `doc/` 下拆多个架构主入口。
