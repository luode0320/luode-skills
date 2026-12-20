---
name: artifact-storage-rules
description: '裁定研发产物放在哪里、叫什么：根目录唯一总架构与目录树文档 `项目设计.md`、根 test/ 单元测试代码、根 skills/ 项目本地 skill；历史 doc/ 只读保留，不再强制保存需求、实施、测试、review 等过程文档。触发于需要决定产物落点、命名，或发现多个 skill 对同一产物存放位置说法冲突时。只负责存放约定，不负责需求完整性、Bug 定位与测试结论，也不负责生产代码包结构（package-structure-rules）'
---

# 研发产物存储规则

只在“研发产物应该放到哪里、叫什么、是否复用旧文档”这类问题上使用这个 skill。
如果当前争议是需求内容、Bug 根因、测试策略、生产代码目录归属或流程分流，请转交对应主域 skill。

## 落点总览

- 根目录 `项目设计.md`：唯一的项目级总架构与目录树组合文档；架构总览、模块职责、主要业务链路、目录树都写在这一份里，不再拆 `doc/1-架构/` 多个入口。
- 根 `test/`：唯一活动测试代码根；单元测试、mock/stub/fake、fixture、helper 按被测源码目录镜像存放，跨源码复用才进 `test/shared/`。
- 根 `skills/`：项目本地 skill 资产。
- 过程记录（需求、实施、测试证据、风格回归结论）默认留在会话内，或由用户当轮指定落点；不要求写入项目 `doc/`。
- 历史 `doc/` 与其中的旧文档只读保留，不再新建、不再强制校验；只有用户当轮明确指定路径时才写入。

## 命名模板

- 项目设计：`项目设计.md`（兼容读取历史别名 `架构设计.md`、`项目大纲.md`、`系统设计.md`、`项目说明.md`）
- 单文件测试：`<源码相对路径>/<名称>.<ext> -> test/<源码相对路径>/<名称>_test.<ext>`；Python 用 `*_test.py`；模拟程序用 `_mock` / `_stub` / `_fake` 后缀
- 目录级测试：`test/<被测源码目录>/<主题>_test.<ext>`
- 上线接口测试机器产物：`test/release-artifacts/YYYY-MM-DD_HHmmss_release-interface-test/`
- 临时测试数据：`test/<skill>/temp/`，收口时清理
- 用户当轮明确要求落盘文档时，才按 `YYYY-MM-DD_HHmmss_<中文主题>.md` 命名，并写入用户指定路径

## 测试代码边界（强制）

- 根 `test/` 是唯一活动测试代码根：测试程序、mock、stub、fake、fixture、helper 与数据构造均属于可执行测试资产；源码关联资产必须按被测源码目录镜像存放，只有跨源码复用且不对应单一源码模块的资产才能进入 `test/shared/`。
- Go 测试只可位于根 `test/` 的 ASCII 路径中，使用外部 `<target>_test` 包并调用导出 API；源码目录禁止 `*_test.go`。
- 历史 `doc/5-tests/` 只读保留：不再新建测试主文档或证据目录，历史子目录形态不再扩展，其中可执行资产首次需要修改、改名或新增时迁至根 `test/`。
- 测试证据与结论默认留在会话回复；用户当轮明确要求落盘时，才写入用户指定路径。

## 历史 doc/ 兼容

- `doc/1-架构/`、`doc/2-需求/`、`doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/`、`doc/data/images/` 与 `doc/` 下按「序号-阶段名」命名的其余既有阶段目录均为历史目录：允许读取，不再新建、不再强制校验、不批量迁移或删除。
- 历史文档命名模板见 `references/naming-templates.md` 的“历史只读模板”一节。

## 文档存储前置检查
1. 先确认当前问题属于“研发产物存储约定”，而不是需求内容、Bug 根因或代码目录归属问题。
2. 识别当前产物类型：总架构/目录树文档、单元测试代码、项目本地 skill、用户指定落盘文档还是过程记录（默认留会话）。
3. 默认先读 `references/path-map.yaml`，确认当前有效的根目录、命名模板和入口文件。
4. 需要根目录职责边界时读 `references/root-directories.md`。
5. 需要命名模板时读 `references/naming-templates.md`。
6. 需要给其他 skill 建立引用方式时读 `references/skill-integration.md`。

## 文档存储执行流程
1. 默认先读 `references/path-map.yaml`。
2. 再读 `references/root-directories.md`，确认目录职责。
3. 如果当前争议在命名模板或入口文件，再读 `references/naming-templates.md`。
4. 过程记录默认留会话，不落盘；用户明确要求落盘时写入用户指定路径，不默认写入 `doc/`。
5. 若本轮涉及仓库级目录迁移，同步更新 `AGENTS.md`、`README.md`、根目录 `项目设计.md`、`PROJECT_MEMORY.md`、`PROJECT_STYLE.md`。
6. 输出统一的根目录、命名模板和入口结论。

## 文档存储职责边界
- 只负责研发产物的存放约定，不负责生产代码的包结构、模块归属和依赖方向，那属于 `package-structure-rules`。
- 不负责需求本身是否完整、Bug 是否定位、测试是否通过、交付是否可上线。
- 不代替流程分流或冲突裁决。
- 不允许其他 skill 再自行定义与这里冲突的根目录或命名模板。

## 文档存储通过标准
- 通过：能给出某类产物唯一清晰的根目录、命名模板和入口文件，且不强制过程文档落盘；历史 `doc/` 只读保留。
- 驳回：仍然让多个 skill 分别维护相同路径规则，或强制要求把过程记录写入 `doc/`。

## 文档存储参考文件
- 默认先读 `references/path-map.yaml`。
- 根目录职责：`references/root-directories.md`。
- 命名模板：`references/naming-templates.md`。
- 复用与更新：`references/update-policy.md`。
- 跨 skill 引用：`references/skill-integration.md`。
- 历史退场：`references/lifecycle-policy.md`；历史文档契约：`references/lifecycle-doc-contract.md`。
