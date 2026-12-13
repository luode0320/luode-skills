#!/usr/bin/env python3
"""验证 skill 语料扫描清单的交付契约、标点与数据保真。"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = ROOT / "skill-absorption-rules" / "scripts"
GATE_DIR = ROOT / "artifact-delivery-gate-rules" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(GATE_DIR))

import validate_engineering_docs as validator  # noqa: E402


def load_scan_module():
    """按文件路径加载扫描脚本，避免依赖包目录结构。

    [参数] 无。
    [返回] 无；异常时由 unittest 抛出异常。
    最近修改时间：2026-12-14 02:00:00；新增按文件路径加载扫描脚本的辅助函数。
    """
    spec = importlib.util.spec_from_file_location(
        "scan_skill_corpus", SCRIPT_DIR / "scan_skill_corpus.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("unable to load scan_skill_corpus module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


scanner = load_scan_module()
PROFILE_FILE = ROOT / "artifact-delivery-gate-rules" / "references" / "document-quality-profiles.yaml"


class ScanSkillCorpusOutputTest(unittest.TestCase):
    """校验扫描清单的 YAML 头、白话摘要与表格数据。"""

    def setUp(self) -> None:
        """在临时目录生成一份真实清单，供各用例复用。

        [参数] 无。
        [返回] 无；异常时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充临时清单准备阶段的元信息说明。
        """
        self._tmp = tempfile.TemporaryDirectory()
        self.output = Path(self._tmp.name) / "skill-corpus-scan.md"
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT_DIR / "scan_skill_corpus.py"),
                "--root",
                str(ROOT),
                "--output",
                str(self.output),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(ROOT),
            check=False,
        )
        self.exit_code = result.returncode
        self.stdout = result.stdout
        self.text = self.output.read_text(encoding="utf-8") if self.output.exists() else ""

    def tearDown(self) -> None:
        """清理临时目录。

        [参数] 无。
        [返回] 无；异常时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充临时目录清理阶段的元信息说明。
        """
        self._tmp.cleanup()

    def test_cli_exit_code_and_scan_line(self) -> None:
        """退出码为 0，末行保持下游依赖的扫描摘要格式。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充扫描摘要格式用例的元信息说明。
        """
        self.assertEqual(self.exit_code, 0, self.stdout)
        lines = [line for line in self.stdout.splitlines() if line.strip()]
        self.assertTrue(lines)
        # skill 目录数随下线与新增变动，摘要行只校验格式，不锁死绝对数量。
        self.assertRegex(lines[-1], r"^SCAN OK skills=\d+ total_desc_chars=\d+$")

    def test_frontmatter_carries_required_fields(self) -> None:
        """YAML 头包含契约要求的全部字段且取值正确。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充 YAML 头字段用例的元信息说明。
        """
        metadata = validator.frontmatter_metadata(self.text)
        for field in (
            "schema_version",
            "doc_id",
            "doc_type",
            "status",
            "version",
            "current_slice",
            "source_ids",
            "updated_at",
            "reader_level",
            "writing_style",
            "appendix_policy",
        ):
            self.assertTrue(metadata.get(field), f"missing front matter field: {field}")
        self.assertEqual(metadata["doc_type"], "test")
        self.assertEqual(metadata["reader_level"], "business_general")
        self.assertEqual(metadata["writing_style"], "plain_chinese")
        self.assertEqual(
            metadata["appendix_policy"], "preserve_existing_or_one_terminal_appendix"
        )
        self.assertIsInstance(metadata["source_ids"], list)
        self.assertRegex(str(metadata["updated_at"]), r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

    def test_doc_id_follows_output_file_name(self) -> None:
        """文档标识随输出文件名变化，便于同一任务复用。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充文档编号用例的元信息说明。
        """
        metadata = validator.frontmatter_metadata(self.text)
        self.assertIn("skill-corpus-scan", str(metadata["doc_id"]))

    def test_opening_has_eight_plain_language_fields(self) -> None:
        """H1 后的一段白话摘要包含八项固定字段且不含稳定 ID 与路径。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充开篇八字段用例的元信息说明。
        """
        opening = validator.h1_opening(self.text)
        for label in validator.PLAIN_LANGUAGE_SUMMARY_LABELS:
            self.assertIn(label, opening, f"missing summary field: {label}")
        self.assertIsNone(
            validator.ID_PATTERN.search(opening), "opening must not contain stable IDs"
        )
        self.assertIsNone(
            re.search(r"(?:[A-Za-z]:\\|(?:^|\s)(?:\.\.?/|/)[\w./-]+|:\d+\b)", opening),
            "opening must not contain paths or line numbers",
        )

    def test_document_passes_test_profile_contract(self) -> None:
        """按 test profile 校验时状态为 PASS 且错误为空。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充测试档位契约用例的元信息说明。
        """
        payload = validator.load_profiles(PROFILE_FILE)
        profile = payload["profiles"]["test"]
        report = validator.validate_document(self.output, "test", profile, payload, ROOT)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["status"], "PASS")

    def test_table_lists_all_skills_with_stable_numbers(self) -> None:
        """表格列出全部技能，描述字符数与扫描结果一致。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充表格稳定编号用例的元信息说明。
        """
        rows = scanner.scan(ROOT)
        expected_total = sum(int(row["description_chars"]) for row in rows)
        data_rows = [
            line
            for line in self.text.splitlines()
            if line.startswith("| `") and line.rstrip().endswith("|")
        ]
        self.assertEqual(len(data_rows), len(rows))
        # 行数与磁盘上真实存在的 skill 目录对账，不硬编码历史快照数量。
        self.assertEqual(len(rows), len(list(ROOT.glob("*/SKILL.md"))))
        # 表格每行的描述字符数与磁盘上的 SKILL.md 逐行对账，防止文档与源码脱节。
        for row in rows:
            table_line = next(
                (line for line in data_rows if line.startswith(f"| `{row['directory']}` |")),
                "",
            )
            self.assertTrue(table_line, f"表格缺少 skill 行：{row['directory']}")
            self.assertIn(f"| {row['description_chars']} |", table_line)
        # 摘要行由 stdout 承载，其描述总字符数必须等于表格逐行累加值。
        summary = next(line for line in self.stdout.splitlines() if line.startswith("SCAN OK skills="))
        self.assertIn(f"skills={len(rows)}", summary)
        self.assertIn(f"total_desc_chars={expected_total}", summary)

    def test_no_placeholder_terms_leak_into_output(self) -> None:
        """产物不残留交付契约列为模糊词的字样。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充占位词泄漏用例的元信息说明。
        """
        payload = validator.load_profiles(PROFILE_FILE)
        for term in payload.get("placeholder_terms", []):
            self.assertNotIn(str(term), self.text, f"placeholder term leaked: {term}")

    def test_output_uses_utf8_and_lf_line_endings(self) -> None:
        """产物为 UTF-8 且使用 LF 换行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 02:00:00；补充 UTF-8 与 LF 换行用例的元信息说明。
        """
        raw = self.output.read_bytes()
        self.assertNotIn(b"\r\n", raw)
        raw.decode("utf-8")


if __name__ == "__main__":
    unittest.main()
