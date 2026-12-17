"""治理引擎共享文案常量。

harness-engine.py 与 sanitize-session.py 在不同文件里使用同一批错误文案，
按仓库「复用红线」必须抽成共享常量，禁止在正文里重复写字面量。
本模块只提供文案常量，不含业务逻辑。
"""

from __future__ import annotations

# JSON 解析失败提示：两个脚本共用同一句式，避免同一错误出现两种口径。
JSON_PARSE_FAILED = "JSON 解析失败: {error}"

# 合约文件缺失提示：harness-engine.py 多个命令共用。
CONTRACT_FILE_MISSING = "合约文件不存在: {path}"
