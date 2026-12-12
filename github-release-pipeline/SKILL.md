---
name: github-release-pipeline
description: '适用于需要通用 GitHub Actions 手动发布流水线（`workflow_dispatch` 驱动）、发版或发布资产时。边界：只负责版本发布链路本身；仓库级 Actions Secret 四要素与环境对齐归 `github-repo-env-config`，commit/push 规范与冲突处理归 `git-collaboration-rules`。'
---

# GitHub Actions 手动发布流水线（通用）

> 用于 `workflow_dispatch` 驱动的 GitHub Release 发版。**本 skill 只含 GitHub/CI 层通用知识**；项目特定事实（仓库名、版本文件位置、provider/模块 id 映射、脚本路径、registry 结构）由各项目级技能提供，引用本 skill 的通用步骤。

## 通用步骤（不可跳步）
> 触发条件：执行 GitHub Actions 驱动的正式发布全链路时读这一节。
- 9 步顺序固定：前置检查、bump 版本、提交推送、dispatch、轮询 run、下载资产、更新清单、远端验证、实锤。
- 多处版本声明必须同步；dispatch 的 `inputs` 不在枚举内会返回 422 且无响应体。
- 轮询传完整 40 位 `head_sha` 判重，不用恒为工作流名的 `name`。
- 先校验 checksums 再 add 并 push 资产，最后才跑改清单脚本。
- 编译产物与内嵌资源必须做二进制级实锤。

细则（完整命令与重试策略）见 references/mandatory-release-steps.md，按需读取。

## 收尾
- 追加项目工作记忆：提交链、run id、本次踩坑。
- 告知用户：发布完成 ≠ 线上已更新，需部署侧拉取新产物并重启生效。

## 通用陷阱速查表
| 现象 | 根因 | 对策 |
|---|---|---|
| 422 空 body | choice input 值不在 options | 读工作流 inputs 定义，用枚举值 |
| curl 403 中文「无权访问 vip 分组」 | 代理层误报 | 换 PowerShell 通道 |
| TLS UNEXPECTED_EOF | schannel 间歇性失败 | PowerShell + `SecurityProtocol=3072` + `-TimeoutSec 30` |
| 下载 10060 连接超时 | release 下载 URL 重定向通道挂 | PowerShell `Invoke-WebRequest -OutFile` 备用 + sha256 比对 |
| 部分平台下载 FAIL | release 资产传播非原子 | 重试 + 等待（间隔 5-10s），勿判 release 缺失 |
| commit 报 nothing added | 并行会话已提交同内容 | fetch + log origin/main 对齐，复用已有提交 |
| runs 查不到 | head_sha 截断 / 用 name 判重 | 完整 40 位 sha；head_sha+created_at+数量 |
| raw URL 短暂 404 | CDN 缓存延迟 | 5s 重试，自愈 |
| 产物无修复内容 | 漏 bump 或 CI 旧产物 | 解压二进制查关键字符串（注意 blob 假阳性） |
