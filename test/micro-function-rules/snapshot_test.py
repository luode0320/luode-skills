import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"))
from micro_git_snapshot import extract_archive, snapshot_baseline


class SnapshotTest(unittest.TestCase):
    def test_git_tree_keeps_old_dependency(self):
        """验证真实 Git 树导出旧依赖并释放临时目录。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证历史源码快照。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", directory], check=True)
            (root / "go.mod").write_text("module example.local/demo\n", encoding="utf-8")
            (root / "dep.go").write_text("package demo\nconst Value = 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            (root / "dep.go").write_text("package demo\nconst Value = 2\n", encoding="utf-8")
            with snapshot_baseline(SimpleNamespace(root=root, base=base)) as snapshot:
                path = Path(snapshot)
                self.assertIn("Value = 1", (path / "dep.go").read_text(encoding="utf-8"))
                self.assertFalse(path.is_relative_to(root))
                self.assertEqual({p.name for p in path.iterdir()}, {"go.mod", "dep.go"})
            self.assertFalse(path.exists())

    def test_path_traversal_and_links_are_rejected(self):
        """验证路径穿越及符号链接无法解包。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证不安全归档拒绝。
        """
        for name, kind in (("../escape", tarfile.REGTYPE), ("link", tarfile.SYMTYPE),
                           ("link", tarfile.LNKTYPE), ("/escape", tarfile.REGTYPE),
                           ("C:/escape", tarfile.REGTYPE)):
            with self.subTest(name=name, kind=kind), tempfile.TemporaryDirectory() as directory:
                buffer = io.BytesIO()
                with tarfile.open(fileobj=buffer, mode="w") as archive:
                    member = tarfile.TarInfo(name)
                    member.type = kind
                    if kind in (tarfile.SYMTYPE, tarfile.LNKTYPE):
                        member.linkname = "target"
                    archive.addfile(member)
                with self.assertRaises(ValueError):
                    extract_archive(buffer.getvalue(), Path(directory))

    def test_invalid_archive_releases_snapshot(self):
        """验证非法条目使快照失败并清除临时目录。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证异常清理。
        """
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as archive:
            member = tarfile.TarInfo("link")
            member.type = tarfile.SYMTYPE
            member.linkname = "target"
            archive.addfile(member)
        def fake_command(command, **kwargs):
            """构造隔离归档命令输出。

            [参数] command: 命令参数; kwargs: 子进程选项
            [返回] 模拟命令结果
            最近修改时间: 2026-11-30 验证流式归档清理。
            """
            if command[1] == "ls-tree":
                return SimpleNamespace(returncode=0, stdout=b"100644 blob abc\tgo.mod\0")
            kwargs["stdout"].write(buffer.getvalue())
            return SimpleNamespace(returncode=0)

        with tempfile.TemporaryDirectory() as directory:
            with patch("micro_git_snapshot.subprocess.run", side_effect=fake_command), patch("micro_git_snapshot.tempfile.tempdir", directory):
                with self.assertRaises(ValueError):
                    snapshot_baseline(SimpleNamespace(root=Path(directory) / "project", base="a" * 40))
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_failed_archive_cleans_both_directories(self):
        """验证 Git 归档失败时归档目录和快照目录都被清理。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证失败资源释放。
        """
        def fake_command(command, **kwargs):
            """返回清单成功和归档失败。

            [参数] command: 命令参数; kwargs: 子进程选项
            [返回] 模拟命令结果
            最近修改时间: 2026-11-30 构造失败场景。
            """
            if command[1] == "ls-tree":
                return SimpleNamespace(returncode=0, stdout=b"100644 blob abc\tgo.mod\0")
            kwargs["stdout"].write(b"partial")
            return SimpleNamespace(returncode=1)

        with tempfile.TemporaryDirectory() as directory:
            with patch("micro_git_snapshot.subprocess.run", side_effect=fake_command), patch("micro_git_snapshot.tempfile.tempdir", directory):
                with self.assertRaisesRegex(ValueError, "无法导出"):
                    snapshot_baseline(SimpleNamespace(root=Path(directory) / "project", base="a" * 40))
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
