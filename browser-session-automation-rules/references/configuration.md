# 配置文件

> 本文件从 browser-session-automation-rules/SKILL.md 下沉；内部路径均相对本文件所在的 references/ 目录，按需读取。

可以在项目根目录创建 `agent-browser.json` 保存持久配置。优先级从低到高：`~/.agent-browser/config.json` < `./agent-browser.json` < 环境变量 < CLI flags。可通过 `--config <path>` 或环境变量 `AGENT_BROWSER_CONFIG` 指定自定义配置文件。所有 CLI 选项都映射为 camelCase key。用户级配置和项目级配置里的 extensions 会合并，而不是互相覆盖。
