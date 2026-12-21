"""验证三类项目研发文档目录与前端根静态数据边界。"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "package-structure-rules" / "scripts" / "placement_catalog.py"
CATALOG = ROOT / "package-structure-rules" / "references" / "placement-catalog.yaml"
LAYOUT = ROOT / "package-structure-rules" / "references" / "project-layout-v2.md"


def run_cli(*arguments: str) -> subprocess.CompletedProcess[str]:
    """调用本地目录规范命令行工具。

    [参数] arguments：传给命令行工具的子命令和选项。
    [返回] 子进程结果，包含退出码及 UTF-8 标准输出和标准错误。
    最近修改时间：2026-12-17 16:23:21 补齐命令行测试辅助函数的函数头。
    """
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(CLI), *arguments],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


class ProjectLayoutContractTests(unittest.TestCase):
    """覆盖 fullstack、backend、frontend 的根 test 骨架与根目录项目设计文档。"""

    def test_catalog_query_and_strict_require_root_dockerfile(self):
        """确认三类项目均查询到根 Dockerfile，strict 强制存在而 adoption 保持兼容。

        [参数] self：unittest 测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间: 2026-08-04 新增三类项目根 Dockerfile 契约。
        """
        # 1. Catalog 必须共同表达三类项目的根 Dockerfile 要求。
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        entries = [
            entry for entry in catalog["entries"]
            if entry.get("artifact_kind") == "project-governance" and entry.get("category") == "dockerfile"
        ]
        self.assertEqual(3, len(entries))
        self.assertEqual({"fullstack", "backend", "frontend"}, {entry["project_kind"] for entry in entries})
        self.assertTrue(all(entry["canonical_path"] == "Dockerfile" for entry in entries))
        self.assertTrue(all(entry["creation_policy"] == "required" for entry in entries))
        # 2. 逐类验证 query、strict 和 adoption 的策略分流。
        for project_kind in ("fullstack", "backend", "frontend"):
            with self.subTest(project_kind=project_kind), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                # 2.1 query 必须返回当前项目类型唯一的根 Dockerfile 条目。
                queried = run_cli(
                    "query", "--project-kind", project_kind,
                    "--artifact", "project-governance", "--category", "dockerfile",
                )
                self.assertEqual(0, queried.returncode, queried.stdout)
                self.assertEqual("Dockerfile", json.loads(queried.stdout)["entry"]["canonical_path"])
                # 2.2 strict 必须拒绝缺失根 Dockerfile 的新项目。
                arguments = [
                    "check", "--root", str(root), "--project-kind", project_kind,
                ]
                if project_kind in {"fullstack", "backend"}:
                    arguments.extend(("--language", "go"))
                arguments.extend(("--policy", "strict"))
                strict = run_cli(*arguments)
                self.assertEqual(2, strict.returncode, strict.stdout)
                self.assertIn("缺少必需根文件: Dockerfile", strict.stdout)

                # 2.3 adoption 必须保留旧项目缺失 Dockerfile 的渐进采纳兼容。
                manifest = root / "目录规则收敛清单.yaml"
                payload = {
                    "version": 1,
                    "project_kind": project_kind,
                    "adopted_paths": [],
                    "legacy_source_roots": [],
                }
                if project_kind == "backend":
                    payload["language"] = "go"
                manifest.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                arguments[-1] = "adoption"
                arguments.extend(("--adoption-manifest", "目录规则收敛清单.yaml"))
                adoption = run_cli(*arguments)
                self.assertEqual(0, adoption.returncode, adoption.stdout)

    def test_catalog_query_defines_one_root_test_entry_per_project_kind(self):
        """确认三类项目均只有一个由测试策略 Skill 负责的根 test 条目。

        [参数] self：unittest 测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间: 2026-08-02 补充三类项目根 test Catalog 查询契约。
        """
        # 1. 校验三类项目的唯一条目、Owner、规范路径和 query 输出。
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        entries = [entry for entry in catalog["entries"] if entry.get("artifact_kind") == "test"]
        self.assertEqual(3, len(entries))
        self.assertEqual({"fullstack", "backend", "frontend"}, {entry["project_kind"] for entry in entries})
        self.assertTrue(all(entry["canonical_path"] == "test" for entry in entries))
        self.assertTrue(all(entry["owner_skill"] == "test-strategy-rules" for entry in entries))
        for project_kind in ("fullstack", "backend", "frontend"):
            with self.subTest(project_kind=project_kind):
                result = run_cli("query", "--project-kind", project_kind, "--artifact", "test")
                self.assertEqual(0, result.returncode, result.stdout)
                self.assertEqual("test", json.loads(result.stdout)["entry"]["canonical_path"])

    def test_render_and_init_use_root_test_without_competing_subroots(self):
        """确认 render 与 init 均表达根 test，且不生成 backend/test 或 frontend/test。

        [参数] self：unittest 测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间: 2026-08-04 补充根 Dockerfile 的 render 与 init 契约。
        """
        # 1. 逐类确认目录渲染、初始化和竞争测试根边界。
        for project_kind in ("fullstack", "backend", "frontend"):
            with self.subTest(project_kind=project_kind), tempfile.TemporaryDirectory() as directory:
                rendered = run_cli("render", "--project-kind", project_kind)
                self.assertEqual(0, rendered.returncode, rendered.stderr)
                self.assertIn("test/", rendered.stdout)
                initialized = run_cli("init", "--project-kind", project_kind, "--root", directory)
                self.assertEqual(0, initialized.returncode, initialized.stdout)
                self.assertTrue((Path(directory) / "test").is_dir())
                self.assertTrue((Path(directory) / "Dockerfile").is_file())
                self.assertFalse((Path(directory) / "backend/test").exists())
                self.assertFalse((Path(directory) / "frontend/test").exists())

    def test_catalog_and_layout_keep_only_root_test_and_design_doc(self):
        """确认 Catalog skeleton 与人工目录树不再包含 doc 树，只保留根 test 与项目设计文档。

        [参数] self：unittest 测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间: 2026-12-17 取消 doc/ 过程文档强制，骨架只保留根 test。
        """
        # 1. 对账根 test、无 doc 骨架与根目录项目设计文档。
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        for project_kind in ("fullstack", "backend", "frontend"):
            skeleton = catalog["skeletons"][project_kind]
            self.assertIn("test", skeleton, (project_kind, "test"))
            self.assertFalse(any(path == "doc" or path.startswith("doc/") for path in skeleton), project_kind)
        layout = LAYOUT.read_text(encoding="utf-8")
        self.assertIn("├── 项目设计.md", layout)
        self.assertNotIn("├── doc/", layout)
        # 目录树不得出现任何「序号-阶段名」形式的阶段子目录条目。
        self.assertNotRegex(layout, r"[├└]──\s+\d+-")

    def test_scripts_preferred_children_allow_flat_files_and_other_subdirs(self):
        """确认 scripts/ 的 dev、build 只是优先子目录，平铺文件与其它子目录在 strict 下合法。

        [参数] self：unittest 测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间: 2026-12-18 新增 scripts 优先子目录契约，避免把优先落点误当封闭约束。
        """
        # 1. Catalog 必须把 scripts 声明为 preferred_children，而不是封闭的 allowed_children。
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertEqual(["dev", "build"], catalog["preferred_children"]["scripts"])
        self.assertNotIn("scripts", catalog["allowed_children"])
        # 2. strict 对平铺脚本、自定义子目录与既有 dev/build 均不得报非法子目录。
        samples = (
            "scripts/check-trim.ts",
            "scripts/release-prepare.ts",
            "scripts/tools/gen.ts",
            "scripts/dev/dev-session.ts",
            "scripts/build/gen-icons.ts",
        )
        for relative in samples:
            with self.subTest(path=relative), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "Dockerfile").touch()
                (root / "AGENTS.md").touch()
                (root / "PROJECT_MEMORY.md").touch()
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("// sample\n", encoding="utf-8")
                result = run_cli(
                    "check", "--root", str(root), "--project-kind", "frontend", "--policy", "strict",
                )
                self.assertEqual(0, result.returncode, result.stdout)
                self.assertNotIn("非法子目录", result.stdout)

    def test_init_creates_root_test_without_doc_tree(self):
        """确认三类初始化只创建根 test，不创建 doc 树或历史目录。

        [参数] self：unittest 测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间: 2026-12-17 取消 doc/ 过程文档强制，init 不再生成 doc 目录。
        """
        # 1. 验证三类 init 只创建根 test，不生成 doc 树。
        for project_kind in ("fullstack", "backend", "frontend"):
            with self.subTest(project_kind=project_kind), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                result = run_cli("init", "--project-kind", project_kind, "--root", str(root))
                self.assertEqual(0, result.returncode, result.stdout)
                self.assertTrue((root / "test").is_dir(), project_kind)
                self.assertFalse((root / "doc").exists(), project_kind)
                self.assertTrue((root / "Dockerfile").is_file(), project_kind)
                self.assertTrue((root / "PROJECT_MEMORY.md").is_file())
                self.assertFalse((root / "PROJECT_CURRENT.md").exists())
                self.assertFalse((root / "PROJECT_HISTORY.md").exists())
                if project_kind == "frontend":
                    self.assertFalse((root / "data/business").exists())
                    self.assertFalse((root / "data/project").exists())


if __name__ == "__main__":
    unittest.main()
