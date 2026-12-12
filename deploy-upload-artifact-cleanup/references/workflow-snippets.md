# 部署产物清理示例

以 `../../docker-direct-deploy/assets/direct-deploy-workflow.template.yml` 为唯一可执行示例，上传前、部署和收尾步骤共同使用运行唯一的归档名并校验目录归属。不要按前缀批量删除、删除其他运行的产物或调用全局 `docker image prune`。

服务器根目录须由可信用户管理，项目目录不能是符号链接；并发部署同一容器还需服务器侧独立互斥。强制终止或远端不可达时清理可能失败，应保留可观测证据并安排人工处理。

桩测参数口径：**先把模板占位符全部替换**再提取脚本（`<PROJECT_SLUG>` / `<IMAGE_NAMESPACE>` 等），`STUB_ARCHIVE_BASE` 传不带 `.tar` 的基名，`STUB_PROJECT_SUBDIR` 与替换后的 `PROJECT_SLUG` 一致。详见 `SKILL.md`「验证方法」。
