"""验证 Go embed 资产在数据库 SQL 叶子目录的合法边界。"""

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "package-structure-rules" / "scripts" / "placement_catalog.py"
spec = importlib.util.spec_from_file_location("placement_catalog", SCRIPT)
placement = importlib.util.module_from_spec(spec)
spec.loader.exec_module(placement)


class SqlEmbedPlacementTest(unittest.TestCase):
    """覆盖 database/scripts/sql 下 embed.go 放行与其余文件拒绝的边界。"""

    def setUp(self):
        """加载位置清单供后续断言复用。

        [参数] self：当前测试实例。
        [返回] None：无返回值，断言失败时由 unittest 报告。
        最近修改时间：2026-12-29 11:00:00；迁移测试到根 test/ 镜像目录并补齐函数头。
        """
        self.catalog = placement.load_catalog()

    def check(self, path, is_file=True, language="go"):
        """调用位置清单检查单条路径并返回结果。

        [参数] path：项目相对路径；is_file：是否按文件判定；language：后端语言。
        [返回] list：检查结果列表，空列表表示路径合法。
        最近修改时间：2026-12-29 11:00:00；迁移测试到根 test/ 镜像目录并补齐函数头。
        """
        return placement.check_path(self.catalog, path, is_file, "backend", language)

    def test_only_named_go_embed_assets_allowed(self):
        """仅 Go 语言下的 embed.go 文件在 SQL 目录放行。

        [参数] self：当前测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间：2026-12-29 11:00:00；迁移测试到根 test/ 镜像目录并补齐函数头。
        """
        for name in ("embed.go",):
            with self.subTest(name=name):
                self.assertEqual([], self.check("database/scripts/sql/" + name))
                self.assertTrue(self.check("database/scripts/sql/" + name, language="java"))
                self.assertTrue(self.check("database/scripts/sql/" + name, is_file=False))
        for name in ("checksum_compatibility.json", "other.go", "other.json", "embed.sql", "embed.go/child", "unknown/file.sql"):
            with self.subTest(name=name):
                self.assertTrue(self.check("database/scripts/sql/" + name))

    def test_sql_leaf_and_subdirectory_boundaries_unchanged(self):
        """SQL 叶子目录合法，嵌套子目录与非文件路径拒绝。

        [参数] self：当前测试实例。
        [返回] None：断言失败时由 unittest 报告。
        最近修改时间：2026-12-29 11:00:00；迁移测试到根 test/ 镜像目录并补齐函数头。
        """
        self.assertEqual([], self.check("database/scripts/sql/ddl/create.sql"))
        for path, is_file in (("database/scripts/sql/ddl/embed.go", True),
                              ("database/scripts/sql/ddl/nested", False),
                              ("database/scripts/sql/field/other", False),
                              ("database/scripts/sql/other", False),
                              ("database/scripts/sql/field/create/nested/a.sql", True)):
            with self.subTest(path=path):
                self.assertTrue(self.check(path, is_file))


if __name__ == "__main__":
    unittest.main()
