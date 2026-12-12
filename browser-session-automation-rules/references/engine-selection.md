# 浏览器引擎选择

> 本文件从 browser-session-automation-rules/SKILL.md 下沉；内部路径均相对本文件所在的 references/ 目录，按需读取。

通过 `--engine` 指定本地浏览器引擎，默认是 `chrome`。
```bash
agent-browser --engine lightpanda open example.com
export AGENT_BROWSER_ENGINE=lightpanda
agent-browser --engine lightpanda --executable-path /path/to/lightpanda open example.com
```
支持 `chrome`（默认）和 `lightpanda`（无头浏览器，内存更小速度更快，不支持 `--extension`/`--profile`/`--state`/`--allow-file-access`）。
