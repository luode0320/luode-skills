"""验证 metersphere_http 凭据路径对双平台根目录与 KNOWLEDGE_ROOT 覆盖的解析。"""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "backend-rules" / "scripts" / "metersphere_http.py"
SCRIPTS_DIR = MODULE_PATH.parent
VAULT_ROOT_PATH = ROOT / "knowledge-flow" / "scripts" / "vault_root.py"


def load_module(path: Path, name: str) -> Any:
    """按文件路径加载被测模块。

    [参数] path: 目标 Python 文件路径；name: 注入 sys.modules 的模块名。
    [返回] Any：已加载的模块对象。
    最近修改时间：2026-12-30 12:30:00；新增 metersphere_http 路径解析测试加载辅助。
    """
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

VAULT_ROOT = load_module(VAULT_ROOT_PATH, "vault_root_for_metersphere_test")
METERSHERE_HTTP = load_module(MODULE_PATH, "metersphere_http_under_test")


@contextmanager
def patched_platform(platform_name: str) -> Iterator[None]:
    """临时切换 os.name，验证 Windows 与 Linux 原生解析分支。

    [参数] platform_name: 注入的 os.name 值，nt 或 posix。
    [返回] Iterator[None]：上下文管理器。
    最近修改时间：2026-12-30 12:30:00；新增平台切换测试辅助。
    """
    original_name = os.name
    original_override = os.environ.get("KNOWLEDGE_VAULT_ROOT")
    original_legacy_override = os.environ.get("KNOWLEDGE_ROOT")
    original_profile = os.environ.get("METERSPHERE_PROFILE")
    try:
        os.name = platform_name
        os.environ.pop("KNOWLEDGE_VAULT_ROOT", None)
        os.environ.pop("KNOWLEDGE_ROOT", None)
        os.environ.pop("METERSPHERE_PROFILE", None)
        yield
    finally:
        os.name = original_name
        restore_env("KNOWLEDGE_VAULT_ROOT", original_override)
        restore_env("KNOWLEDGE_ROOT", original_legacy_override)
        restore_env("METERSPHERE_PROFILE", original_profile)


def restore_env(name: str, value: str | None) -> None:
    """恢复测试开始时记录的环境变量状态。

    [参数] name: 环境变量名；value: 原值，None 表示原本未设置。
    [返回] None。
    最近修改时间：2026-12-30 12:30:00；新增环境变量恢复辅助。
    """
    if value is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = value


class MetersphereHttpKnowledgeRootTest(unittest.TestCase):
    """凭据路径解析组：校验双平台默认根目录与 KNOWLEDGE_ROOT 覆盖。"""

    def test_linux_default_uses_linux_vault(self) -> None:
        """Linux 原生环境应解析到 Linux 知识库根。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-30 12:30:00；新增 Linux 根目录解析测试。
        """
        with patched_platform("posix"):
            path = METERSHERE_HTTP.secrets_path()
        self.assertEqual(
            path,
            "/usr/local/src/谷歌云盘/知识库/60-Secrets/apitoken--metersphere--main.env",
        )

    def test_windows_default_uses_windows_vault(self) -> None:
        """Windows 原生环境应解析到 Windows 知识库根。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-30 12:30:00；新增 Windows 根目录解析测试。
        """
        with patched_platform("nt"):
            path = METERSHERE_HTTP.secrets_path()
        self.assertEqual(
            Path(path).as_posix(),
            "D:/谷歌云盘/知识库/60-Secrets/apitoken--metersphere--main.env",
        )

    def test_knowledge_root_env_overrides_default_on_both_platforms(self) -> None:
        """KNOWLEDGE_ROOT 应覆盖双平台默认知识库根。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-30 12:30:00；新增 KNOWLEDGE_ROOT 覆盖测试。
        """
        for platform_name in ("nt", "posix"):
            with patched_platform(platform_name):
                os.environ["KNOWLEDGE_ROOT"] = "/tmp/metersphere-root"
                path = METERSHERE_HTTP.secrets_path()
            self.assertEqual(
                path,
                "/tmp/metersphere-root/60-Secrets/apitoken--metersphere--main.env",
            )

    def test_profile_affects_only_secret_filename(self) -> None:
        """METERSPHERE_PROFILE 只应影响凭据文件名，不改变知识库根解析。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-30 12:30:00；新增 profile 解析测试。
        """
        with patched_platform("posix"):
            os.environ["METERSPHERE_PROFILE"] = "demo"
            path = METERSHERE_HTTP.secrets_path()
        self.assertEqual(
            path,
            "/usr/local/src/谷歌云盘/知识库/60-Secrets/apitoken--metersphere--demo.env",
        )

    def test_resolve_kb_root_itself_matches_platform_defaults(self) -> None:
        """metersphere_http 依赖的公共根目录解析结果应与平台默认值一致。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-30 12:30:00；新增公共解析契约校验。
        """
        self.assertEqual(VAULT_ROOT.resolve_kb_root("nt", {}).as_posix(), "D:/谷歌云盘/知识库")
        self.assertEqual(
            VAULT_ROOT.resolve_kb_root("posix", {}).as_posix(),
            "/usr/local/src/谷歌云盘/知识库",
        )
        self.assertEqual(
            VAULT_ROOT.resolve_kb_root("posix", {"KNOWLEDGE_VAULT_ROOT": "/tmp/vault-root"}),
            Path("/tmp/vault-root"),
        )


if __name__ == "__main__":
    unittest.main()
