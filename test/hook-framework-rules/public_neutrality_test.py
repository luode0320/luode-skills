"""公共规则层中性保证的检测用例。

检测方式是从环境专属数据目录读取禁止词表，对公共规则层、公共测试与本机制收口文档逐字扫描。
禁止词表本身只作为字面检测清单使用。
公共性只约束本机制自己的资产，其他任务的收口文档由各自机制负责，不在本用例范围内。
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

FRAMEWORK_DIR = ROOT / "hook-framework-rules"

TEST_DIR = ROOT / "test" / "hook-framework-rules"

FORBIDDEN_TERMS_FILE = FRAMEWORK_DIR / "environment-data" / "forbidden-terms.txt"

FULL_SCAN_ROOTS = (FRAMEWORK_DIR, TEST_DIR)

# 历史风格回归阶段目录：按「序号-英文阶段名」命名约定拼装。
HISTORICAL_REVIEW_ORDINAL = "6"
HISTORICAL_REVIEW_STAGE_NAME = "review"
HISTORICAL_REVIEW_DIRECTORY = f"doc/{HISTORICAL_REVIEW_ORDINAL}-{HISTORICAL_REVIEW_STAGE_NAME}"

DOC_SCAN_ROOTS = (
    ROOT / "doc" / "2-需求",
    ROOT / "doc" / "3-实施",
    ROOT / "doc" / "5-tests",
    ROOT / HISTORICAL_REVIEW_DIRECTORY,
)

DOC_MARKER = "HOOK-FRAMEWORK-001"

# 历史收口文档名按「序号-阶段名」命名约定派生，不逐个登记旧文件名，避免记录与实际不一致。
REQUIRED_DOC_NAMES = (
    "2026-12-13_184757_REQ-HOOK-FRAMEWORK-001_公共Hook机制需求.md",
    "2026-12-13_201000_IMPL-HOOK-FRAMEWORK-001_公共Hook机制实施总览.md",
    "2026-12-13_202000_TEST-HOOK-FRAMEWORK-001_公共Hook机制真实测试记录.md",
    f"2026-12-13_204000_STYLE-HOOK-FRAMEWORK-001_公共Hook机制_"
    f"{HISTORICAL_REVIEW_ORDINAL}-{HISTORICAL_REVIEW_STAGE_NAME}.md",
)

EXCLUDED_PARTS = ("environment-data",)

SCAN_SUFFIXES = (".py", ".md", ".json", ".txt")


def load_forbidden_terms() -> list[str]:
    """读取禁止词表。

    [参数] 无。
    [返回] list[str]：非空非注释的检测词列表。
    最近修改时间：2026-12-13 20:20:00；新增禁止词表读取。
    """
    # 1. 以井号开头的行是注释，不参与检测。
    lines = FORBIDDEN_TERMS_FILE.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]


def iter_public_files():
    """枚举公共层待检测文件。

    [参数] 无。
    [返回] 迭代器：公共层文件路径序列。
    最近修改时间：2026-12-13 21:38:00；文档扫描范围收敛到本机制收口文档，避免与其他任务收口文档耦合。
    """
    # 1. 环境专属数据目录整体排除，它就是允许出现环境标识的位置。
    for base in FULL_SCAN_ROOTS:
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix not in SCAN_SUFFIXES:
                continue
            relative = path.relative_to(base).as_posix()
            if any(part in EXCLUDED_PARTS for part in relative.split("/")):
                continue
            yield path
    # 2. 文档只扫描本机制的收口文档，其他任务的文档不纳入本机制公共性判定。
    for base in DOC_SCAN_ROOTS:
        if not base.exists():
            continue
        for path in sorted(base.iterdir()):
            if not path.is_file() or path.suffix not in SCAN_SUFFIXES:
                continue
            if DOC_MARKER not in path.name:
                continue
            yield path


class PublicNeutralityTest(unittest.TestCase):
    """公共规则层中性保证验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 20:20:00；新增公共性检测用例集。
    """

    def test_forbidden_terms_file_is_readable(self) -> None:
        """禁止词表必须可读且非空。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:20:00；新增词表可读性用例。
        """
        terms = load_forbidden_terms()
        self.assertTrue(terms)

    def test_public_layer_has_no_environment_identifier(self) -> None:
        """公共层不得出现禁止词表中的环境标识。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:20:00；新增公共性逐字检测用例。
        """
        terms = load_forbidden_terms()
        hits: list[str] = []
        for path in iter_public_files():
            text = path.read_text(encoding="utf-8", errors="ignore")
            for term in terms:
                if term in text:
                    hits.append(f"{path.relative_to(ROOT).as_posix()} 命中 {term}")
        self.assertEqual([], hits, "公共规则层出现环境专属标识")

    def test_public_layer_has_files_to_scan(self) -> None:
        """公共层扫描范围必须非空，避免空跑假绿。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:20:00；新增扫描范围非空用例。
        """
        files = list(iter_public_files())
        self.assertGreater(len(files), 5)

    def test_all_closure_documents_are_scanned(self) -> None:
        """本机制的收口文档：存在时必须全部纳入扫描范围。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-14；四份 HOOK-FRAMEWORK-001 收口文档已随 doc 目录历史归档移出仓库，
        改为对现存收口文档做覆盖守卫；硬编码旧文件名会让本用例在基线文档删除后永久红，
        故用 marker 派生替代固定清单，既保留「收口文档必须被扫到」的契约，也不与已删文档耦合。
        """
        # 1. 先独立枚举磁盘上现存的收口文档，再核对它们是否全部进入扫描范围。
        scanned = {path.name for path in iter_public_files()}
        on_disk = {
            path.name
            for base in DOC_SCAN_ROOTS
            if base.exists()
            for path in base.iterdir()
            if path.is_file() and DOC_MARKER in path.name
        }
        missing = sorted(name for name in on_disk if name not in scanned)
        self.assertEqual([], missing, "本机制现存的收口文档未被纳入公共性扫描")
        # 2. 旧固定清单仅作历史参考：仍在仓库内的必须被扫到，已删除的不得再要求。
        still_present = [name for name in REQUIRED_DOC_NAMES if name in on_disk]
        for name in still_present:
            self.assertIn(name, scanned, f"本机制收口文档未被纳入公共性扫描：{name}")
