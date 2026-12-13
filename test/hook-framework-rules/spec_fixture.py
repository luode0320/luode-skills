"""声明与档案校验用例的共享夹具。

夹具只负责定位仓库内的样例声明与运行环境档案，不含任何具体环境的标识。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "hook-framework-rules" / "scripts"
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

PROFILE_DIR = ROOT / "hook-framework-rules" / "environment-data"

EXAMPLE_PATH = ROOT / "hook-framework-rules" / "references" / "hook-spec.example.json"


def load_profile_path() -> Path:
    """定位运行环境档案。

    [参数] 无。
    [返回] Path：档案文件路径。
    最近修改时间：2026-12-13 21:38:00；自测试夹具抽出为共享模块。
    """
    # 1. 档案按名称排序取首个，目录为空时报错，避免测试空跑假绿。
    candidates = sorted(PROFILE_DIR.glob("*.profile.json"))
    if not candidates:
        raise FileNotFoundError(f"环境专属数据目录内没有可用档案：{PROFILE_DIR}")
    return candidates[0]


def load_spec_content(path: Path) -> dict:
    """读取声明文件内容。

    [参数] path: 声明文件路径。
    [返回] dict：声明内容。
    最近修改时间：2026-12-13 21:38:00；自测试夹具抽出为共享模块。
    """
    # 1. 样例声明按 UTF-8 读取，解析失败直接暴露文件损坏。
    return json.loads(path.read_text(encoding="utf-8"))
