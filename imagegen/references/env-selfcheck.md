# 环境自检（CLI fallback）

> 本文件从 imagegen/SKILL.md 下沉；原二级节降为一级，内容逐字保留。

## 环境自检（CLI fallback）

AI Hive CLI 通道环境依赖：

| 依赖 | 说明 |
|---|---|
| Python 3 + `requests` | 脚本唯一运行时依赖；缺 `requests` 时 `pip3 install requests` |
| API Key | 格式 `sk-api-*`。由 `init` 子命令引导写入统一配置 `~/.imagegen/config.json`（权限 0600）、`AI_HIVE_API_KEY` 环境变量与 `--api-key` 参数自行控制，同时在知识库 `60-Secrets/` 备份一份 |
| 外网 | 需可达 AI Hive API（默认 base URL） |
| Pillow | 仅透明底去底 `remove_chroma_key.py` 需要 |

凭据口径：API Key 由统一配置 `~/.imagegen/config.json`（由 `init` 子命令引导写入，权限 0600）、`AI_HIVE_API_KEY`、`IMAGEGEN_API_KEY` 等环境变量与 `--api-key` 参数自行控制，同时备份一份到知识库 `60-Secrets/`（按 `knowledge-flow` 凭据路由经索引表取备份）；agent 不得代填，禁止在过程性输出中回显凭据原值。

自检三步：① `python3 scripts/imagegen.py init` 配置 Key；② `models` 能力不存在时跑一次带 `--no-download` 的最简 `generate`，返回 `taskId` 即配置成功；③ 去底场景先确认 `import PIL` 可用。换机器/干净环境后按上表逐项恢复。
