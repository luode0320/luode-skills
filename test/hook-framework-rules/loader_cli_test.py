"""装载器命令行入口的行为验证。

用例覆盖单文件入口、目录入口、来源互斥与来源不可用时的退出码，
全部通过临时工作区执行，不触碰真实用户配置。
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "hook-framework-rules" / "scripts"
for _module_dir in (SCRIPTS_DIR, SCRIPTS_DIR / "adapters"):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

import hook_loader  # noqa: E402
from host_document import count_handlers  # noqa: E402
from loader_fixture import LoaderFixture  # noqa: E402


class LoaderCliTest(unittest.TestCase):
    """装载器命令行入口行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；新增命令行入口用例集。
    """

    def setUp(self) -> None:
        """准备夹具与临时声明目录。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例前置准备。
        """
        self.fixture = LoaderFixture()
        self.addCleanup(self.fixture.cleanup)
        self.target = self.fixture.target
        self.specs_dir = self.fixture.workdir / "specs"
        self.specs_dir.mkdir()

    def write_spec(self, name: str, identifier: str) -> Path:
        """在临时声明目录内写入一份单条声明文件。

        [参数] name: 文件名；identifier: 声明标识。
        [返回] Path：写入的文件路径。
        最近修改时间：2026-12-13 21:38:00；新增声明样本写入辅助。
        """
        path = self.specs_dir / name
        entry = {"id": identifier, "event": "session_start", "handler": {"command": f"echo {identifier}"}}
        payload = {"spec_version": "1.0", "hooks": [entry]}
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def run_cli(self, arguments: list) -> int:
        """在临时工作区执行一次命令行入口。

        [参数] arguments: 除程序名之外的参数序列。
        [返回] int：入口返回码。
        最近修改时间：2026-12-13 21:38:00；新增入口执行辅助。
        """
        # 1. 作用域固定为项目级并指向临时工作区，目标路径不会落到真实配置。
        prefix = ["hook_loader", "--profile", str(self.fixture.profile_path), "--scope", "project"]
        suffix = ["--workspace", str(self.fixture.workdir), "--apply"]
        argv = prefix + arguments + suffix
        with mock.patch.object(sys, "argv", argv):
            with contextlib.redirect_stdout(io.StringIO()):
                return hook_loader.main()

    def read_target(self) -> dict:
        """读取临时目标配置文档。

        [参数] 无。
        [返回] dict：目标配置内容。
        最近修改时间：2026-12-13 21:38:00；新增目标读取辅助。
        """
        return json.loads(self.target.read_text(encoding="utf-8"))

    def test_spec_dir_entry_merges_every_spec(self) -> None:
        """目录入口必须把目录内全部合法声明合并写入。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增目录入口用例。
        """
        self.write_spec("a.hook.json", "one")
        self.write_spec("b.hook.json", "two")
        self.assertEqual(0, self.run_cli(["--spec-dir", str(self.specs_dir)]))
        self.assertEqual(2, count_handlers(self.read_target(), self.fixture.profile))

    def test_spec_entry_merges_single_spec(self) -> None:
        """单文件入口必须只装载指定的那一份声明。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增单文件入口用例。
        """
        chosen = self.write_spec("a.hook.json", "one")
        self.write_spec("b.hook.json", "two")
        self.assertEqual(0, self.run_cli(["--spec", str(chosen)]))
        self.assertEqual(1, count_handlers(self.read_target(), self.fixture.profile))

    def test_missing_directory_exits_nonzero_without_write(self) -> None:
        """声明目录不存在必须非 0 退出且不产生目标文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增来源不可用用例。
        """
        missing = self.specs_dir / "absent"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = self.run_cli(["--spec-dir", str(missing)])
        self.assertEqual(1, code)
        self.assertFalse(self.target.exists())
        self.assertIn("声明来源不可用", stderr.getvalue())

    def test_two_sources_rejected_by_parser(self) -> None:
        """同时给出两种来源必须被参数解析拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增来源互斥用例。
        """
        chosen = self.write_spec("a.hook.json", "one")
        with self.assertRaises(SystemExit) as raised:
            with contextlib.redirect_stderr(io.StringIO()):
                self.run_cli(["--spec", str(chosen), "--spec-dir", str(self.specs_dir)])
        self.assertEqual(2, raised.exception.code)
