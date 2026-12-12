---
name: deploy-upload-artifact-cleanup
description: >-
  部署上传产物（镜像 tar、二进制、静态包）在常驻服务器上的安全清理规则与实现模板。
  当 CI 或部署 workflow 上传构建产物到服务器，需要清理本次产物并保护其他数据时触发。
  典型信号包括上传包残留、清理只在成功时执行、需要审查 trap 与收尾步骤的删除范围。
  生成镜像直传 workflow 本体走 docker-direct-deploy，本 skill 负责产物清理与验证。
---

# 部署上传产物安全清理

## 适用范围

用于上传产物到常驻服务器的部署工作流；镜像直传的完整实现以 `docker-direct-deploy/assets/direct-deploy-workflow.template.yml` 为准。

## 安全边界

- 每次运行用仓库 ID、运行 ID 和尝试次数组成唯一产物名；只删除本次文件及明确命名的 `.part`、`.tmp` 文件，其他运行、同前缀文件和历史备份一律保留。
- 上传前与部署、收尾前校验项目目录不是符号链接，解析后的项目目录必须位于配置根目录的直接子路径；项目名仅允许字母、数字、下划线和短横线。
- 远端根目录及项目目录必须由可信部署用户管理，其他用户不得并发替换目录或文件。普通 shell 检查不是原子操作，不能抵御有写权限的攻击者；无法保证此条件时不得使用模板。
- 部署脚本在检查路径后注册 `trap`，收尾步骤使用 `if: always()` 再检查并删除本次文件；残留目录或符号链接必须报错。任务被强制终止、runner 故障或 SSH 不可用时，清理可能无法运行，应记录残留并人工处理，不承诺零残留。
- 禁止运行无项目范围的 `docker image prune`；镜像归属与回滚需求无法证明时保留镜像，由服务器管理员另行盘点处理。
- GitHub Actions 的同仓库并发组不保护其他仓库；唯一产物名防止交叉删除，若多个仓库部署同一容器，还必须在服务器侧建立独立的部署互斥机制。

## 实现与验证

- 完整可执行模板：`../docker-direct-deploy/assets/direct-deploy-workflow.template.yml`。示例引用见 `references/workflow-snippets.md`，不要复制旧版全局清理片段。
- 通过 `references/extract-workflow-scripts.py` 提取实际模板的远端脚本，用 `references/stub-test.sh` 在隔离临时目录运行；核验正常、失败、残留判红和非本次文件保留。
- 补测两个不同运行的归档同时存在时各自独立清理；在支持符号链接或目录联接的环境验证项目目录链接被拒绝且链接目标保留。
- 本地桩测不证明真实 SCP 中断、runner 强制终止、远端权限或其他仓库的部署互斥；这些情况需要有授权的目标环境验证。

## 验证方法

将模板替换占位符后提取远端脚本。传入 `STUB_PREFIX`、`STUB_ARCHIVE_BASE`、`STUB_OTHER_ARCHIVE_BASE`、`STUB_PROJECT_SUBDIR`，以及部署和收尾脚本路径，运行 `references/stub-test.sh`；测试目录由脚本创建并清理。GitHub 运行标识可用 `STUB_GITHUB_REPOSITORY_ID`、`STUB_GITHUB_RUN_ID`、`STUB_GITHUB_RUN_ATTEMPT` 渲染为不同数值，比较不同运行的隔离效果。

**参数口径（踩坑点，照抄即可跑绿）**：

- **先把模板占位符全部替换掉再提取脚本**。模板里 `<PROJECT_SLUG>` / `<IMAGE_NAMESPACE>` / `<BRANCH>` / `<DOCKER_RUN_CMD>` / `<BUILD_CONTEXT>` 都要替换：`<PROJECT_SLUG>` 决定归档名前缀，留着会让脚本去找 `<PROJECT_SLUG>-1-1-1.tar`；`<IMAGE_NAMESPACE>` 留在 `eval` 的 `docker run` 行里会直接报 `syntax error near unexpected token newline`，全绿路径恒失败（退出码 2）。
- `STUB_ARCHIVE_BASE` 传**不带 `.tar` 的基名**（脚本内部会补 `.tar`）。传 `xxx.tar` 会让脚本去找 `xxx.tar.tar`。
- `STUB_PROJECT_SUBDIR` 必须等于替换后的 `PROJECT_SLUG`（如 `tg-video`），`STUB_APP_DIR` 指向该子目录的父目录。
- 提取脚本用 `references/extract-workflow-scripts.py <workflow> <job> <outdir>`，产出 `stepN.sh`；部署脚本与收尾脚本（success / failure 两份）分别对应。
- 判读：只有「全绿路径退出码 = 0」「残留数 = 0」「非本次文件保留」三类同时成立才算通过；桩测全绿只证明本地脚本逻辑成立，**不证明**真实 SCP 中断、runner 强制终止、远端权限或多仓库部署互斥。

## 与相邻 skill 的边界

- `docker-direct-deploy` 负责生成镜像直传 workflow，本 skill 负责产物清理的边界和验证。
- `ssh-server-ops-rules` 负责远端状态写入的备份和回滚；本 skill 不授权连接或清理服务器。
- `runtime-process-cleanup-rules` 负责本机进程与临时目录收口。

## 历史案例边界

早期案例中使用过全局镜像 prune 和按前缀删除历史包；这些写法不再作为可复用方案，历史记录不能覆盖本技能的安全边界。
