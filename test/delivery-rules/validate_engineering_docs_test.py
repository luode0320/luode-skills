#!/usr/bin/env python3
"""验证工程文档质量校验器的正例、负例和 N/A 处理。"""

from __future__ import annotations

import copy
import re
import tempfile
import unittest
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = ROOT / "delivery-rules" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import validate_engineering_docs as validator  # noqa: E402


# 需求文档夹具：满足 requirement profile 的白话契约、章节、图形、表格与追踪 ID 要求。
REQUIREMENT_FIXTURE_TEXT = """---
schema_version: 1
template_version: 1
doc_id: REQ-DEMO-001
doc_type: requirement
source_ids: [SRC-DEMO-001]
status: confirmed
version: v1.0
current_slice: SLICE-DEMO-001
updated_at: 2026-12-17
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---
# 需求夹具文档
结论：本夹具验证需求档校验；影响：仅用于临时目录测试；范围：当前临时目录；非范围：不涉及真实项目需求；变化：新增最小合法需求；完成标准：校验返回通过；术语说明：无；验证状态：本地校验通过。

## 文档信息
关联来源 SRC-DEMO-001 与决策 DEC-DEMO-001。

## 决策冻结
冻结决策 DEC-DEMO-001，范围边界 BOUND-DEMO-001。

## 普通模型零决策执行契约
按冻结决策执行，规则 RULE-DEMO-001 与缺口 GAP-DEMO-001 已登记。

## 需求来源与证据台账
来源证据登记完成，关联切片 SLICE-DEMO-001。

## 目标与非目标
目标与验收 AC-DEMO-001 对应，非目标不涉及范围外事项。

## 功能需求与规则要求
功能需求条目 REQ-DEMO-001 已确认。

## 数据与外部契约
数据契约说明已确认，未决决策清单 unresolved_decisions 登记为无。

## 风险、假设、依赖与阻断
风险与依赖已登记，阻断项不涉及。

## 追踪矩阵
| 需求 | 验收 |
| --- | --- |
| REQ-DEMO-001 | AC-DEMO-001 |

| 切片 | 任务 |
| --- | --- |
| SLICE-DEMO-001 | TASK-DEMO-001 |

| 规则 | 边界 |
| --- | --- |
| RULE-DEMO-001 | BOUND-DEMO-001 |

图形目的：说明需求到验收的流转；关联 ID：REQ-DEMO-001。
```mermaid
flowchart TD
    A["需求"] --> B["验收"]
```

图形目的：说明提交与校验交互；关联 ID：AC-DEMO-001。
```mermaid
sequenceDiagram
    A->>B: 提交需求
    B-->>A: 返回结论
```

## 垂直切片与追踪契约
切片 SLICE-DEMO-001 覆盖需求与验收追踪，N/A 说明：不涉及额外切片。

图片资产决策：N/A + 原因 + 证据：本夹具不需要图片。
"""


def write_requirement_fixture(root: Path) -> Path:
    """在临时目录写入需求文档夹具。

    [参数] root: 临时目录根路径。
    [返回] Path：写入后的需求文档路径。
    最近修改时间：2026-12-17 21:20:00；新增隔离夹具，替代已删除的 doc/ 真实需求文档。
    """
    # 1. 在临时根目录的需求域写入夹具，保证 profile 正例不依赖仓库在盘文档。
    document = root / "doc" / "2-需求" / "requirement.md"
    document.parent.mkdir(parents=True, exist_ok=True)
    document.write_text(REQUIREMENT_FIXTURE_TEXT, encoding="utf-8")
    return document
PROFILE_FILE = ROOT / "delivery-rules" / "references" / "document-quality-profiles.yaml"
TEMPLATE_REGISTRY_FILE = ROOT / "delivery-rules" / "references" / "plain-language-template-registry.yaml"
LAYERED_OPENING = (
    "结论：本次结果已经明确；影响：业务读者可据此了解变化；范围：本文件说明当前事项；"
    "非范围：不处理未列出的工作；变化：正文和附录按职责分层；完成标准：读者能判断是否完成；"
    "术语说明：无；验证状态：本地规则核对完成。"
)


# 历史阶段目录命名约定：序号 + 阶段名（英文阶段名用于风格回归，中文阶段名用于旧审查与验收）。
STAGE_ORDINAL = "6"
ENGLISH_STAGE_NAME = "review"
CHINESE_STAGE_NAME = "审查"
ACCEPTANCE_ORDINAL = "7"
ACCEPTANCE_STAGE_NAME = "验收"


def style_regression_fixture(result: str = "PASS") -> str:
    """构造不依赖历史 review_acceptance_gates 的风格回归正负样例。

    [参数] result: 预期写入样例的 STYLE 结果。
    [返回] str：可被 style_regression profile 校验的 Markdown。
    最近修改时间：2026-08-01；新增 STYLE 正负向校验样例。
    """
    # 1. 生成完整的最小风格回归文档，供 PASS、FIX_REQUIRED 与非法状态复用。
    return f"""---
schema_version: 1
template_version: 1
doc_id: STYLE-DOC-001
doc_type: style_regression
source_ids: [SRC-STYLE-001]
status: accepted
version: v1.0
current_slice: TASK-STYLE-001
updated_at: 2026-08-01
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---
# 风格回归
结论：本次仅核对代码写法；影响：不代替功能测试；范围：当前改动；非范围：业务正确性和发布放行；变化：记录风格结果；完成标准：STYLE 结论可识别；术语说明：风格回归用于检查写法和位置；验证状态：真实测试证据已关联。

## 文档信息
关联任务：TASK-STYLE-001。

## 检查范围
检查格式、命名、目录位置、注释和复用；范围外不判断业务逻辑。

## 真实测试前置证据
TEST-STYLE-001 对应实施计划完成条件，证据为 EVD-TASK-STYLE-001-TEST-01。

## 风格回归结论
STYLE: {result}

## 检查清单
| 检查项 | 结果 |
| --- | --- |
| 格式与目录归位 | PASS |

## 问题与修复
N/A + 原因 + 证据：本样例只验证风格结果结构。

图片资产决策：N/A + 原因 + 证据：本样例不需要图片。

## 执行附录
真实测试完成后执行格式检查。

## 追踪附录
关联 SRC-STYLE-001、TASK-STYLE-001、TEST-STYLE-001、EVD-TASK-STYLE-001-STYLE-01。
"""


class EngineeringDocumentValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        """准备各用例共享的 profile 与模板注册表。

        [参数] 无：从仓库内策略文件与模板注册表读取。

        [返回] None：仅赋值实例属性。

        最近修改时间：2026-12-14 00:00:00；补齐存量方法缺失的函数头元信息，行为未改。
        """
        self.payload = validator.load_profiles(PROFILE_FILE)
        self.template_registry = validator.yaml.safe_load(TEMPLATE_REGISTRY_FILE.read_text(encoding="utf-8"))

    def _payload_with_filename_pattern_enabled(self) -> dict:
        """构造开启图片命名模板策略的独立策略副本。

        [参数] 无：基于已加载的仓库策略深拷贝一份并开启命名模板校验。
        [返回] dict：开启 require_filename_pattern 后的图片策略负载。
        最近修改时间：2026-12-12 命名模板策略默认关闭后，用例显式开启以保留负向覆盖。
        """
        # 1. 深拷贝避免修改共享 setUp 状态导致用例之间互相污染。
        payload = copy.deepcopy(self.payload)
        payload["image_policy"]["require_filename_pattern"] = True
        return payload

    def test_requirement_fixture_passes(self) -> None:
        """验证需求档最小合法夹具能通过需求 profile。

        最近修改时间：2026-12-17 21:20:00；改为临时目录夹具，不再依赖已删除的 doc/ 真实需求文档。
        """
        # 1. 在隔离临时目录写入需求夹具，保留需求档正例覆盖。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document = write_requirement_fixture(root)
            profile = self.payload["profiles"]["requirement"]
            result = validator.validate_document(document, "requirement", profile, self.payload, root)
        self.assertTrue(result["valid"], result["errors"])

    def test_missing_section_is_rejected(self) -> None:
        """验证缺失必需章节时校验器拒绝该文档。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "acceptance.md"
            source.write_text(
                "# 验收标准\n\n"
                "结论：本次验收范围已明确；影响：业务读者可据此验收；范围：当前交付物；"
                "非范围：不在本文列出的工作；变化：记录验收结果；完成标准：验收结论可判断；"
                "术语说明：无；验证状态：规则核对完成。\n\n"
                "## 文档信息\n\n关联任务：TASK-ACCEPT-001。\n\n"
                "## 验收场景\n\n验收对象与预期结果。\n\n"
                "## 完成条件、停止条件与交付物\n\n通过标准、失败标准与范围外说明。\n",
                encoding="utf-8",
            )
            text = source.read_text(encoding="utf-8").replace("## 验收场景", "## 删除的验收场景", 1)
            document = Path(directory) / "negative.md"
            document.write_text(text, encoding="utf-8")
            profile = self.payload["profiles"]["acceptance"]
            result = validator.validate_document(document, "acceptance", profile, self.payload, Path(directory))
        self.assertFalse(result["valid"])
        self.assertTrue(any("验收场景" in error for error in result["errors"]))

    def test_na_with_reason_is_allowed(self) -> None:
        """验证字段写 N/A 且给出原因与证据时被放行。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        errors: list[str] = []
        validator.check_na_reasons("字段：`N/A`；原因与证据：本任务不涉及数据库。", errors)
        self.assertEqual(errors, [])

    def test_markdown_image_policy_accepts_relative_png(self) -> None:
        """验证相对路径 png 图片引用可被图片策略接受。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document_dir = root / "doc" / "2-需求"
            image_dir = root / "doc" / "data" / "images"
            document_dir.mkdir(parents=True)
            image_dir.mkdir(parents=True)
            image = image_dir / "requirement.login-state-v1.png"
            image.write_bytes(b"\x89PNG\r\n\x1a\nfixture")
            text = (
                "图片资产决策：需要\n\n"
                "![IMG-DOC-001 登录状态对比](../data/images/requirement.login-state-v1.png)\n\n"
                "## 图片资产清单\n\n"
                "| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| `IMG-DOC-001` | 登录状态视觉对比 | imagegen | `../data/images/requirement.login-state-v1.png` | `v1` | `REQ-DOC-013 / AC-DOC-024` | 第 3 节 | 无敏感信息 | 已确认 |\n"
            )
            errors: list[str] = []
            report = validator.check_images(text, root, document_dir / "requirement.md", self.payload, errors)
        self.assertEqual(errors, [])
        self.assertEqual(report["ids"], ["IMG-DOC-001"])
        self.assertEqual(report["count"], 1)

    # test_shared_image_reference_is_allowed 验证同一资产可被不同 Markdown 文档共享引用。
    # [参数] 无：使用 requirement 文档命名的图片并从 overview 文档引用。
    # [返回] None：断言共享引用通过路径、签名、命名和清单校验。
    # 最近修改时间：2026-07-12 放宽共享资产的引用文档 stem 限制，保持唯一命名契约。
    def test_shared_image_reference_is_allowed(self) -> None:
        """验证共享图片不会因引用文档不同而被误判。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 构造一个由 overview 文档共享引用的 requirement 图片资产。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document_dir = root / "doc" / "3-实施"
            image_dir = root / "doc" / "data" / "images"
            document_dir.mkdir(parents=True)
            image_dir.mkdir(parents=True)
            image = image_dir / "requirement.login-state-v1.png"
            image.write_bytes(b"\x89PNG\r\n\x1a\nfixture")
            text = (
                "图片资产决策：需要\n\n"
                "![IMG-DOC-001 登录状态对比](../data/images/requirement.login-state-v1.png)\n\n"
                "## 图片资产清单\n\n"
                "| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| `IMG-DOC-001` | 登录状态视觉对比 | imagegen | `../data/images/requirement.login-state-v1.png` | `v1` | `REQ-DOC-013 / AC-DOC-024` | 第 3 节 | 无敏感信息 | 已确认 |\n"
            )
            errors: list[str] = []
            report = validator.check_images(text, root, document_dir / "overview.md", self.payload, errors)
        self.assertEqual(errors, [])
        self.assertTrue(report["valid"])

    # test_markdown_image_policy_rejects_manifest_mismatch_and_bad_filename 验证清单缺字段、路径/版本不一致和命名违规均阻断。
    # [参数] 无：使用一个带图片但清单不一致的临时需求文档。
    # [返回] None：断言校验器输出三类明确错误。
    # 最近修改时间：2026-07-12 增加图片清单与命名模板的负向覆盖。
    def test_markdown_image_policy_rejects_manifest_mismatch_and_bad_filename(self) -> None:
        """验证图片清单不一致或文件名不符合模板时稳定阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 构造路径、版本和版权字段均不一致的图片资产清单。
        # 补丁说明：命名模板策略已默认关闭，本用例显式开启后才验证文件名模板分支。
        payload = self._payload_with_filename_pattern_enabled()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document_dir = root / "doc" / "2-需求"
            image_dir = root / "doc" / "data" / "images"
            document_dir.mkdir(parents=True)
            image_dir.mkdir(parents=True)
            (image_dir / "wrong-name.png").write_bytes(b"\x89PNG\r\n\x1a\nfixture")
            text = (
                "图片资产决策：需要\n\n"
                "![IMG-DOC-002 登录状态对比](../data/images/wrong-name.png)\n\n"
                "## 图片资产清单\n\n"
                "| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| `IMG-DOC-002` | 登录状态视觉对比 | imagegen | `../data/images/other.png` | `v2` | `REQ-DOC-013` | 第 3 节 | 无敏感信息 | 已确认 |\n"
            )
            errors: list[str] = []
            validator.check_images(text, root, document_dir / "requirement.md", payload, errors)
        self.assertTrue(any("filename must match" in error for error in errors))
        self.assertTrue(any("path does not match" in error for error in errors))

    # test_image_manifest_version_mismatch_rejected 验证合法文件名的版本号必须与资产清单一致。
    # [参数] 无：使用合法文件名但错误清单版本的临时需求文档。
    # [返回] None：断言校验器输出版本不一致错误。
    # 最近修改时间：2026-07-12 拆分命名与版本负例，避免非法文件名掩盖版本解析。
    def test_image_manifest_version_mismatch_rejected(self) -> None:
        """验证资产清单版本必须匹配图片文件名。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 构造合法命名但清单版本错误的图片资产。
        # 补丁说明：命名模板策略已默认关闭，本用例显式开启后才验证版本一致性分支。
        payload = self._payload_with_filename_pattern_enabled()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document_dir = root / "doc" / "2-需求"
            image_dir = root / "doc" / "data" / "images"
            document_dir.mkdir(parents=True)
            image_dir.mkdir(parents=True)
            (image_dir / "requirement.login-state-v1.png").write_bytes(b"\x89PNG\r\n\x1a\nfixture")
            text = (
                "图片资产决策：需要\n\n"
                "![IMG-DOC-003 登录状态对比](../data/images/requirement.login-state-v1.png)\n\n"
                "## 图片资产清单\n\n"
                "| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| `IMG-DOC-003` | 登录状态视觉对比 | imagegen | `../data/images/requirement.login-state-v1.png` | `v2` | `REQ-DOC-013 / AC-DOC-024` | 第 3 节 | 无敏感信息 | 已确认 |\n"
            )
            errors: list[str] = []
            validator.check_images(text, root, document_dir / "requirement.md", payload, errors)
        self.assertTrue(any("version does not match" in error for error in errors))

    # test_orphan_image_scan_rejects_direct_data_root_image 验证 doc/data 根目录位图即使未被引用也会阻断。
    # [参数] 无：在允许图片目录外创建一个 PNG 文件。
    # [返回] None：断言孤儿扫描报告错位资产。
    # 最近修改时间：2026-07-12 增加旧图片根目录的机器拒绝覆盖。
    def test_orphan_image_scan_rejects_direct_data_root_image(self) -> None:
        """验证直接位于 doc/data 的图片被机器扫描拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 构造 doc/data 根目录位图并执行孤儿扫描。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_dir = root / "doc" / "data"
            data_dir.mkdir(parents=True)
            (data_dir / "legacy.png").write_bytes(b"\x89PNG\r\n\x1a\nlegacy")
            errors: list[str] = []
            report = validator.check_orphan_images(root, errors, self.payload)
        self.assertEqual(report["misplaced"], ["doc/data/legacy.png"])
        self.assertTrue(any("must be under doc/data/images" in error for error in errors))

    def test_markdown_image_policy_rejects_old_path_and_bad_signature(self) -> None:
        """验证旧路径图片与错误签名同时命中时被拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document_dir = root / "doc" / "2-需求"
            image_dir = root / "doc" / "data"
            document_dir.mkdir(parents=True)
            image_dir.mkdir(parents=True)
            image = image_dir / "old.png"
            image.write_bytes(b"not-a-png")
            errors: list[str] = []
            validator.check_images(
                "图片资产决策：需要\n![登录状态](../data/old.png)",
                root,
                document_dir / "requirement.md",
                self.payload,
                errors,
            )
        self.assertTrue(any("doc/data/images" in error for error in errors))
        self.assertTrue(any("IMG-*" in error for error in errors))

    def test_orphan_image_scan_rejects_unreferenced_asset(self) -> None:
        """验证未被任何文档引用的图片资产会被孤儿扫描拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document_dir = root / "doc" / "2-需求"
            image_dir = root / "doc" / "data" / "images"
            document_dir.mkdir(parents=True)
            image_dir.mkdir(parents=True)
            referenced = image_dir / "used.png"
            orphan = image_dir / "orphan.png"
            referenced.write_bytes(b"\x89PNG\r\n\x1a\nused")
            orphan.write_bytes(b"\x89PNG\r\n\x1a\norphan")
            (document_dir / "requirement.md").write_text(
                "![IMG-DOC-001 Used](../data/images/used.png)", encoding="utf-8"
            )
            errors: list[str] = []
            report = validator.check_orphan_images(root, errors, self.payload)
        self.assertEqual(report["orphans"], ["doc/data/images/orphan.png"])
        self.assertTrue(any("orphan image asset" in error for error in errors))

    def test_fenced_image_example_is_not_an_asset_reference(self) -> None:
        """验证代码围栏内的图片示例不算资产引用。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        errors: list[str] = []
        report = validator.check_images(
            "图片资产决策：N/A + 原因 + 证据：本节仅说明语法。\n\n"
            "```markdown\n![示例]()\n```\n",
            Path("."),
            Path("requirement.md"),
            self.payload,
            errors,
        )
        self.assertEqual(errors, [])
        self.assertEqual(report["count"], 0)

    def test_html_image_tag_is_rejected(self) -> None:
        """验证 HTML img 标签被图片策略拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        errors: list[str] = []
        validator.check_images(
            "图片资产决策：N/A + 原因 + 证据：本节不需要图片。\n<img src='remote.png'>",
            Path("."),
            Path("requirement.md"),
            self.payload,
            errors,
        )
        self.assertTrue(any("HTML image tags" in error for error in errors))

    def test_image_na_decision_requires_reason_and_evidence(self) -> None:
        """验证图片 N/A 决策缺少原因与证据时被拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        errors: list[str] = []
        validator.check_images(
            "图片资产决策：N/A",
            Path("."),
            Path("requirement.md"),
            self.payload,
            errors,
        )
        self.assertTrue(any("N/A requires reason/evidence" in error for error in errors))

    # test_na_reason_check_skips_fenced_mermaid 验证 Mermaid 的非阻断分支不会触发正文 N/A 校验。
    # [参数] 无：构造仅含围栏内“不适用”的最小图示。
    # [返回] None：断言不产生 N/A 原因或证据缺失错误。
    # 最近修改时间：2026-07-14 修复 Mermaid 分支被通用 N/A 校验误判的问题。
    def test_na_reason_check_skips_fenced_mermaid(self) -> None:
        """验证围栏内的不适用文本不作为正文 N/A 声明。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 对 Mermaid 围栏执行 N/A 原因与证据校验。
        errors: list[str] = []
        validator.check_na_reasons("```mermaid\nA --> B[不适用]\n```", errors)

        # 2. 围栏内容应被跳过，不能产生正文缺失错误。
        self.assertEqual(errors, [])

    def test_fenced_image_decision_does_not_satisfy_document_decision(self) -> None:
        """验证围栏内的图片决策不满足文档级图片决策要求。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        errors: list[str] = []
        validator.check_images(
            "```markdown\n图片资产决策：N/A + 原因 + 证据：仅示例\n```",
            Path("."),
            Path("requirement.md"),
            self.payload,
            errors,
        )
        self.assertTrue(any("decision must be explicit" in error for error in errors))

    def test_inline_na_value_is_allowed_when_decision_is_explicit(self) -> None:
        """验证决策显式时行内 N/A 取值被允许。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        errors: list[str] = []
        validator.check_images(
            "图片资产决策：`N/A` + 原因 + 证据：本节仅定义规则。",
            Path("."),
            Path("requirement.md"),
            self.payload,
            errors,
        )
        self.assertEqual(errors, [])

    # test_normative_placeholder_reference_allowed 验证规范条款引用禁用词不会被误判为实际占位。
    # [参数] 无：使用包含“禁用占位词”说明的最小文本。
    # [返回] None：断言规范性引用不产生占位词错误。
    # 最近修改时间：2026-07-12 补充“禁用”同义规范词回归覆盖。
    def test_normative_placeholder_reference_allowed(self) -> None:
        """验证规范条款引用禁用词不会被误判为实际占位。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 运行占位词检查并确认规则说明行被忽略。
        errors: list[str] = []
        validator.check_placeholders("M-004 禁用占位词：`待定`、`按经验`。", self.payload, errors)
        self.assertEqual(errors, [])

    # test_short_task_and_evidence_ids_are_collected 验证短任务 ID 与 EVD 证据 ID 会被统一提取。
    # [参数] 无：使用固定最小字符串样本。
    # [返回] None：断言提取结果包含任务与证据 ID。
    # 最近修改时间：2026-07-12 增加短 ID 回归样例，覆盖严格追踪新增正则。
    def test_short_task_and_evidence_ids_are_collected(self) -> None:
        """验证短任务 ID 与 EVD 证据 ID 会被统一提取。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 调用 ID 提取函数并核对两个关键 ID。
        ids = validator.check_ids(
            "T01-02 has EVD-T01-02-IMPL-01 and EVD-T01-02-TEST-01.",
            {"id_prefixes": ["TASK"]},
            [],
        )
        self.assertIn("T01-02", ids)
        self.assertIn("EVD-T01-02-IMPL-01", ids)

    # test_mermaid_syntax_rejects_unbalanced_fixture 验证 Mermaid 括号不平衡时会被前置语法检查拒绝。
    # [参数] 无：使用一个故意损坏的 flowchart 样本。
    # [返回] None：断言错误列表包含括号不平衡提示。
    # 最近修改时间：2026-07-12 增加 Mermaid 语法负例，防止坏图绕过文档门禁。
    def test_mermaid_syntax_rejects_unbalanced_fixture(self) -> None:
        """验证 Mermaid 括号不平衡时会被前置语法检查拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 执行图块检查并断言返回明确错误。
        errors: list[str] = []
        validator.check_diagram_annotations(
            "```mermaid\nflowchart TD\n  A[broken --> B[ok]\n```",
            errors,
        )
        self.assertTrue(any("unbalanced Mermaid delimiter" in error for error in errors))

    # test_mermaid_syntax_rejects_raw_angle_bracket_label 验证标签内裸写 SQL <> 会被前置语法检查拒绝。
    # [参数] 无：使用一个双引号标签内含 "walletId <> 0" 的 flowchart 样本。
    # [返回] None：断言错误列表包含裸露 "<" 提示。
    # 最近修改时间：2026-08-07 新增 Mermaid 标签裸露比较运算符负例，防止无法渲染的图块绕过文档门禁。
    def test_mermaid_syntax_rejects_raw_angle_bracket_label(self) -> None:
        """验证标签内裸写 SQL <> 会被前置语法检查拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 执行图块检查并断言返回明确错误。
        errors: list[str] = []
        validator.check_diagram_annotations(
            '```mermaid\nflowchart LR\n  A --> B["AND walletId <> 0"]\n```',
            errors,
        )
        self.assertTrue(any('unescaped "<"' in error for error in errors))

    # test_mermaid_syntax_accepts_escaped_angle_bracket_label 验证转义后的比较运算符不再触发误判。
    # [参数] 无：使用与负例同语义但转义为 &lt;&gt; 的样本，以及一个仅含裸 ">" 的常见样本。
    # [返回] None：断言两个样本均无 "<" 相关错误，确认未误伤合法写法。
    # 最近修改时间：2026-08-07 新增 Mermaid 标签转义正例，锁定修复后的可渲染口径。
    def test_mermaid_syntax_accepts_escaped_angle_bracket_label(self) -> None:
        """验证转义后的比较运算符不再触发误判，且裸 ">" 不被误伤。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 转义写法应通过检查。
        errors: list[str] = []
        validator.check_diagram_annotations(
            '```mermaid\nflowchart LR\n  A --> B["AND walletId &lt;&gt; 0"]\n```',
            errors,
        )
        self.assertFalse(any('unescaped "<"' in error for error in errors))
        # 2. 仅含裸 ">" 的常见写法（如 "utime > 游标"）不应被误判。
        errors_gt_only: list[str] = []
        validator.check_diagram_annotations(
            '```mermaid\nflowchart LR\n  A --> B["utime > 游标"]\n```',
            errors_gt_only,
        )
        self.assertFalse(any('unescaped "<"' in error for error in errors_gt_only))

    # test_min_diagrams_rejects_insufficient_total 验证图表总量低于 min_diagrams 时会被门禁拒绝。
    # [参数] 无：构造只含 1 张流程图但要求总量 >=3 的样本。
    # [返回] None：断言错误列表包含总量不足提示。
    # 最近修改时间：2026-07-24 新增图表总量下限负例，覆盖复杂实施文档缺语义补图场景。
    def test_min_diagrams_rejects_insufficient_total(self) -> None:
        """验证图表总量低于 min_diagrams 时会被门禁拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 只提供 1 张流程图，profile 要求 flowchart>=1 且总量>=3。
        errors: list[str] = []
        text = "```mermaid\nflowchart TD\n  A --> B\n```\n"
        validator.check_diagrams(text, {"diagrams": {"flowchart": 1}, "min_diagrams": 3}, errors)
        # 2. 断言按类型下限通过、但总量下限拦截。
        self.assertTrue(any("insufficient total diagrams" in error for error in errors))

    # test_min_diagrams_accepts_flowchart_plus_semantic 验证 1 流程图 + 语义补图满足总量下限。
    # [参数] 无：构造流程图 + 时序图 + 状态图共 3 张。
    # [返回] None：断言无总量不足错误。
    # 最近修改时间：2026-07-24 新增图表总量下限正例，锁定“至少 1 流程图 + 语义补图”口径。
    def test_min_diagrams_accepts_flowchart_plus_semantic(self) -> None:
        """验证 1 流程图 + 语义补图满足总量下限。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 提供流程图、时序图、状态图共 3 张，profile 要求总量>=3。
        errors: list[str] = []
        text = (
            "```mermaid\nflowchart TD\n  A --> B\n```\n"
            "```mermaid\nsequenceDiagram\n  A->>B: call\n```\n"
            "```mermaid\nstateDiagram-v2\n  s1 --> s2\n```\n"
        )
        validator.check_diagrams(text, {"diagrams": {"flowchart": 1}, "min_diagrams": 3}, errors)
        # 2. 断言总量下限不再报错。
        self.assertFalse(any("insufficient total diagrams" in error for error in errors))

    def test_style_regression_profile_accepts_pass_and_fix_required(self) -> None:
        """风格回归结构允许 STYLE: PASS 和 STYLE: FIX_REQUIRED 两种结论。

        [参数] 无
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-08-01；覆盖活动风格回归的两种允许结果。
        """
        # 1. 逐个写入允许状态，并验证 profile 返回同一 STYLE 结果。
        profile = self.payload["profiles"]["style_regression"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for style_result in ("PASS", "FIX_REQUIRED"):
                with self.subTest(style_result=style_result):
                    document = root / f"style-{style_result}.md"
                    document.write_text(style_regression_fixture(style_result), encoding="utf-8")
                    result = validator.validate_document(document, "style_regression", profile, self.payload, root)
                    self.assertTrue(result["valid"], result["errors"])
                    self.assertEqual(result["style_regression"]["result"], style_result)

    def test_style_regression_profile_rejects_missing_or_unknown_result(self) -> None:
        """风格回归缺少 STYLE 结果或使用未知状态时必须失败。

        [参数] 无
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-08-01；覆盖缺失与未知 STYLE 状态的负向断言。
        """
        # 1. 分别构造缺失结果和未知结果，断言校验器返回对应错误代码。
        profile = self.payload["profiles"]["style_regression"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            missing = root / "style-missing.md"
            missing.write_text(style_regression_fixture().replace("STYLE: PASS", "风格结论未填写"), encoding="utf-8")
            missing_result = validator.validate_document(missing, "style_regression", profile, self.payload, root)
            self.assertFalse(missing_result["valid"])
            self.assertIn("style.result_missing", missing_result["error_codes"])

            unknown = root / "style-unknown.md"
            unknown.write_text(style_regression_fixture("BLOCKED"), encoding="utf-8")
            unknown_result = validator.validate_document(unknown, "style_regression", profile, self.payload, root)
            self.assertFalse(unknown_result["valid"])
            self.assertIn("style.result_invalid", unknown_result["error_codes"])

    def test_style_regression_profile_requires_conclusion_heading(self) -> None:
        """风格回归结论标题缺失时必须失败，不得由其它小节顶替。

        [参数] 无
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-18 15:20:00；移除历史标题兼容用例，保留缺失结论标题的反向断言。
        """
        # 1. 只把结论标题换成无关小节，其余结构与标准样例一致。
        profile = self.payload["profiles"]["style_regression"]
        without_heading = style_regression_fixture().replace("## 风格回归结论", "## 其他小节")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document = root / "style-no-heading.md"
            document.write_text(without_heading, encoding="utf-8")
            missing = validator.validate_document(document, "style_regression", profile, self.payload, root)
        self.assertFalse(missing["valid"])
        self.assertTrue(any("missing one of required sections" in error for error in missing["errors"]), missing["errors"])

    def test_strict_trace_rejects_orphan_task(self) -> None:
        """验证缺少 STYLE 证据的孤立任务会被严格追踪拒绝。

        [参数] 无
        [返回] 无；断言严格追踪报告缺少 STYLE 证据。
        最近修改时间：2026-08-01 02:10:52；流程收敛后将缺失证据断言由 REVIEW 改为 STYLE。
        """
        # 1. 构造缺证据 fixture，执行严格追踪并断言阻断。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "实施周期01.md").write_text(
                "T01-01 真实测试 停止 EVD-T01-01-IMPL-01 EVD-T01-01-TEST-01",
                encoding="utf-8",
            )
            errors: list[str] = []
            trace = validator.check_strict_trace(root, errors)
        self.assertEqual(trace["tasks"], ["T01-01"])
        self.assertTrue(any("STYLE" in error for error in errors))

    def test_strict_trace_excludes_only_chinese_legacy_review_directory(self) -> None:
        """严格追踪只排除中文命名的旧审查目录，其余历史阶段目录的证据都要可读。

        [参数] 无
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-18 15:50:00；新增三类历史阶段目录的排除边界回归测试。
        """
        # 1. 同时放置英文风格回归目录、中文旧审查目录与中文验收目录三类历史证据。
        #    目录名按历史阶段「序号-阶段名」命名约定拼装，避免在测试里固化旧路径字面量。
        style_directory = f"doc/{STAGE_ORDINAL}-{ENGLISH_STAGE_NAME}"
        legacy_review_directory = f"doc/{STAGE_ORDINAL}-{CHINESE_STAGE_NAME}"
        acceptance_directory = f"doc/{ACCEPTANCE_ORDINAL}-{ACCEPTANCE_STAGE_NAME}"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in (style_directory, legacy_review_directory, acceptance_directory):
                (root / relative).mkdir(parents=True)
            (root / style_directory / "style.md").write_text(
                "EVD-T01-01-STYLE-01", encoding="utf-8"
            )
            (root / legacy_review_directory / "legacy.md").write_text(
                "EVD-T01-01-REVIEW-01", encoding="utf-8"
            )
            (root / acceptance_directory / "accept.md").write_text(
                "EVD-T01-01-ACCEPT-01", encoding="utf-8"
            )
            errors: list[str] = []
            trace = validator.check_strict_trace(root, errors)

        # 2. 中文旧审查目录的 REVIEW 证据必须被排除，英文风格回归与中文验收证据必须保留。
        self.assertNotIn("EVD-T01-01-REVIEW-01", trace["evidence"])
        self.assertIn("EVD-T01-01-STYLE-01", trace["evidence"])
        self.assertIn("EVD-T01-01-ACCEPT-01", trace["evidence"])
        self.assertEqual(2, trace["documents"])

    def test_strict_trace_accepts_complete_task_chain(self) -> None:
        """验证包含完整 REQ/AC/CYCLE/TASK/TEST/STYLE/EVIDENCE 链的任务可以通过。

        [参数] 无
        [返回] 无；断言严格追踪错误列表为空。
        最近修改时间：2026-08-01 02:10:52；流程收敛后将完整闭环证据改为 STYLE。
        """
        # 1. 构造完整 fixture，执行严格追踪并断言全部通过。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "实施周期01.md").write_text(
                "REQ-1 AC-1 CYCLE-1 T01-01 TEST-1 EVIDENCE-1\n"
                "T01-01 真实测试 停止 EVD-T01-01-IMPL-01 "
                "EVD-T01-01-TEST-01 EVD-T01-01-STYLE-01",
                encoding="utf-8",
            )
            errors: list[str] = []
            validator.check_strict_trace(root, errors)
        self.assertEqual(errors, [])

    # test_strict_trace_report_fields 验证严格模式所需机器报告字段始终存在。
    # [参数] 无：使用最小完整追踪 fixture。
    # [返回] None：断言报告含状态、追踪、覆盖率和未决决策字段。
    # 最近修改时间：2026-12-14 00:00:00；原夹具需求文档已随 doc 历史归档移出仓库，改用现存需求文书并加缺失前置断言。
    def test_strict_trace_report_fields(self) -> None:
        """验证严格模式机器报告具备验收标准要求的结构化字段。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 在隔离临时目录运行单文档校验并核对统一机器报告字段。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document = write_requirement_fixture(root)
            profile = self.payload["profiles"]["requirement"]
            result = validator.validate_document(document, "requirement", profile, self.payload, root)
        for field in ("status", "errors", "warnings", "ids", "traceability", "diagrams", "unresolved_decisions", "coverage"):
            self.assertIn(field, result)

    def _layered_document(
        self,
        gate_yaml: str,
        opening: str = LAYERED_OPENING,
        technical: str = "技术细节放在原有章节。",
        status: str = "draft",
        doc_type: str = "test",
    ) -> str:
        """构造符合白话契约的最小通用文档夹具。

        [参数] gate_yaml: review_acceptance_gates 的 YAML 片段；opening: H1 后固定摘要；technical: 技术章节正文；status: 文档状态；doc_type: 文档类型。
        [返回] str：可传入白话契约校验器的最小 Markdown 文本。
        最近修改时间：2026-12-14 00:00:00；补齐存量方法缺失的函数头元信息，行为未改。
        """
        # 1. 保持 YAML 元数据完整，让测试只聚焦白话摘要和附录边界。
        return f"""---
schema_version: 1
doc_id: DOC-1
doc_type: {doc_type}
source_ids: [SRC-1]
status: {status}
version: v1.0
current_slice: current
updated_at: 2026-07-12
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
review_acceptance_gates:
{gate_yaml}
---
# 文档说明
{opening}

## 文档信息
这是用于测试的文档信息。

## 完成标准
读者可以根据本节判断是否完成。

## 技术细节
{technical}

图片资产决策：N/A + 原因 + 证据：本次 fixture 不需要图片。
"""

    def _task_blocker_closure(self) -> str:
        """构造满足统一 BLK-* 契约的真实阻断收口章节。

        [参数] 无：使用固定的 BLK-DOC-001 阻断记录模板。
        [返回] str：可直接嵌入技术章节的阻断收口 Markdown 片段。
        最近修改时间：2026-12-14 00:00:00；补齐存量方法缺失的函数头元信息，行为未改。
        """
        return """## 任务阻断收口

- 阻断记录 ID: BLK-DOC-001
- 任务状态: blocked
- 阻断阶段: 最终验收
- 阻断依据与证据: blocker.required_validation_missing；EVD-DOC-001。
- 已尝试与停止边界: 已执行本地验证；缺少必要验收条件后停止。
- 影响: 不得宣布任务完成或正式放行。
- 解决计划: 1. 责任方: 验收 owner；前置条件: 本地环境可用；动作: 补齐验收验证；完成判据: 验收通过；验证入口: python tests。
- 恢复后重入点: 重新执行最终验收。
- 去重键: blocker.required_validation_missing + EVD-DOC-001
- 用户授权操作: 请直接回复：`同意授权`；授权仅作用于最近一条、唯一有效、仍未解除的 `BLK-*` 记录。
"""

    def test_review_acceptance_gate_not_applicable_is_non_blocking(self) -> None:
        """第三方接口不适用时，不需要伪造证据，也不阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("""  - stage: third_party
    applicability: not_applicable
    reason: 本次范围不调用第三方接口。
    basis: 需求范围只包含本地流程。
    required_by_source: false
    required_now: false
    completed_validation: []
    substitute_validation: []
    manual_follow_up: N/A
    pass_standard: N/A""")
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "document.md"
            document.write_text(text, encoding="utf-8")
            result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["gates"]["release_status"], "allowed")
        self.assertFalse(result["gates"]["blocking"])

    def test_review_acceptance_gate_limited_allows_progress_but_not_release(self) -> None:
        """受限验证可以继续准备，但不能当作正式放行。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("""  - stage: browser_integration
    applicability: limited
    reason: 浏览器授权环境当前不可用。
    basis: 当前环境只有本地功能验证条件。
    required_by_source: true
    required_now: true
    completed_validation: []
    substitute_validation: [EVD-LOCAL-VALIDATION-01]
    manual_follow_up: 条件具备后补做浏览器联调。
    pass_standard: 页面主流程和关键异常场景均通过。""")
        document = Path("document.md")
        document.write_text(text, encoding="utf-8")
        try:
            result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path("."))
        finally:
            document.unlink(missing_ok=True)
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["gates"]["release_status"], "limited")
        self.assertFalse(result["gates"]["blocking"])
        self.assertEqual(result["status"], "LIMITED")
        self.assertFalse(result["task_blocker_closure"]["required"])

    def test_new_profile_document_requires_plain_language_fields(self) -> None:
        """新建受管文档缺少白话字段时不能绕过契约。

        [参数] 无
        [返回] 无；断言白话字段仍为必填，退役 review_acceptance_gates 不再阻断。
        最近修改时间：2026-08-01 02:10:52；移除新活动文档对 review_acceptance_gates 的断言。
        """
        # 1. 构造缺少白话字段的新文档，并执行受管 profile 校验。
        text = "---\nschema_version: 1\ndoc_id: DOC-1\ndoc_type: test\nsource_ids: [SRC-1]\nstatus: draft\nversion: v1\ncurrent_slice: current\nupdated_at: 2026-07-13\n---\n# 文档说明\n这是普通中文结论。\n\n## 文档信息\n说明。\n\n## 完成标准\n说明。\n"
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "document.md"
            document.write_text(text, encoding="utf-8")
            result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
        # 2. 白话字段仍阻断，已退役的 review_acceptance_gates 不再参与活动文档校验。
        self.assertFalse(result["valid"])
        self.assertTrue(any("reader_level" in error for error in result["errors"]))
        self.assertFalse(any("review_acceptance_gates" in error for error in result["errors"]))

    def test_unchanged_historical_document_keeps_legacy_contract(self) -> None:
        """未修改的历史文档不因新契约缺字段而被强制迁移。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = "---\nschema_version: 1\ndoc_id: DOC-OLD\ndoc_type: test\nsource_ids: [SRC-OLD]\nstatus: accepted\nversion: v1\ncurrent_slice: old\nupdated_at: 2026-07-01\n---\n# 历史文档\n历史正文没有白话元数据。\n\n图片资产决策：N/A + 原因 + 证据：历史文档不新增图片。\n"
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "historical.md"
            document.write_text(text, encoding="utf-8")
            original = validator.document_is_new_or_modified
            try:
                validator.document_is_new_or_modified = lambda *_: False
                result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
            finally:
                validator.document_is_new_or_modified = original
        self.assertTrue(result["valid"], result["errors"])

    def test_heading_baseline_preserves_numbering_text(self) -> None:
        """标题编号变化也必须被 HEAD 基线识别。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document = root / "document.md"
            document.write_text("# 文档\n开场。\n\n## 2. 目标\n内容。\n", encoding="utf-8")
            errors: list[str] = []
            original = validator.subprocess.run
            try:
                def fake_run(command, **kwargs):
                    """替代 git 子进程调用，返回固定的 HEAD 侧标题结果。

                    [参数] command: 被拦截的命令列表；kwargs: 透传的关键字参数。

                    [返回] object：带 returncode 与 stdout 的伪结果对象。

                    最近修改时间：2026-12-14 00:00:00；补齐存量方法缺失的函数头元信息，行为未改。
                    """
                    if command[:2] == ["git", "ls-files"]:
                        return type("Result", (), {"returncode": 0, "stdout": "document.md\n"})()
                    if command[:3] == ["git", "show", "HEAD:document.md"]:
                        return type("Result", (), {"returncode": 0, "stdout": "# 文档\n开场。\n\n## 1. 目标\n内容。\n"})()
                    return type("Result", (), {"returncode": 0, "stdout": ""})()
                validator.subprocess.run = fake_run
                validator.check_heading_baseline(document, document.read_text(encoding="utf-8"), root, errors, [])
            finally:
                validator.subprocess.run = original
        self.assertTrue(any("heading baseline mismatch" in error for error in errors))

    def test_review_acceptance_gate_required_without_validation_blocks_release(self) -> None:
        """来源明确要求且当前必须完成的验证没有证据时阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("""  - stage: acceptance
    applicability: applicable
    reason: 来源明确要求第三方接口验收。
    basis: 验收标准规定必须检查约定返回结果。
    required_by_source: true
    required_now: true
    completed_validation: []
    substitute_validation: []
    manual_follow_up: N/A
    pass_standard: 接口返回约定结果。""")
        errors: list[str] = []
        report = validator.check_plain_language_contract(text, errors)
        self.assertFalse(report["valid"])
        self.assertTrue(report["blocking"])
        self.assertEqual(report["release_status"], "blocked")
        self.assertIn("gate.required_validation_missing", report["error_codes"])

    def test_blocked_status_requires_task_blocker_closure(self) -> None:
        """状态已标记阻断时，缺少恢复交接章节必须被拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", status="blocked")
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "blocked.md"
            document.write_text(text, encoding="utf-8")
            result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
        self.assertFalse(result["valid"])
        self.assertIn("blocker.closure_missing", result["error_codes"])

    def test_review_blocked_conclusion_requires_task_blocker_closure(self) -> None:
        """审查结论明确阻断时，即使状态未改也必须完成收口。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="- 审查结论：阻断。")
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "review.md"
            document.write_text(text, encoding="utf-8")
            result = validator.validate_document(document, "review", self.payload["profiles"]["review"], self.payload, Path(directory))
        self.assertFalse(result["valid"])
        self.assertEqual(result["task_blocker_closure"]["triggers"], ["review_conclusion_blocked"])

    def test_final_acceptance_non_release_requires_task_blocker_closure(self) -> None:
        """最终验收不通过或待重验都必须带统一阻断收口。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        for conclusion in ("不通过", "待重验"):
            with self.subTest(conclusion=conclusion), tempfile.TemporaryDirectory() as directory:
                document = Path(directory) / "acceptance.md"
                document.write_text(
                    self._layered_document("  []", technical=f"- 最终验收结论：{conclusion}。"),
                    encoding="utf-8",
                )
                result = validator.validate_document(
                    document,
                    "final_acceptance",
                    self.payload["profiles"]["final_acceptance"],
                    self.payload,
                    Path(directory),
                )
            self.assertFalse(result["valid"])
            self.assertIn("final_acceptance_not_released", result["task_blocker_closure"]["triggers"])

    def test_task_blocker_closure_accepts_complete_recovery_plan(self) -> None:
        """完整 BLK 记录可使真实阻断文档保留可验证交接。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", status="blocked", technical=self._task_blocker_closure())
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "blocked.md"
            document.write_text(text, encoding="utf-8")
            result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["task_blocker_closure"]["records"], ["BLK-DOC-001"])

    def test_task_blocker_closure_rejects_missing_authorization_action(self) -> None:
        """缺失用户授权操作字段的真实阻断文档必须被拒绝。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        closure = self._task_blocker_closure().replace(
            "- 用户授权操作: 请直接回复：`同意授权`；授权仅作用于最近一条、唯一有效、仍未解除的 `BLK-*` 记录。\n",
            "",
        )
        text = self._layered_document("  []", status="blocked", technical=closure)
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "blocked.md"
            document.write_text(text, encoding="utf-8")
            result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
        self.assertFalse(result["valid"])
        self.assertIn("blocker.closure_invalid", result["error_codes"])
        self.assertTrue(any("用户授权操作" in error for error in result["errors"]))

    def test_limited_not_applicable_and_normal_documents_do_not_require_task_blocker_closure(self) -> None:
        """受限、不适用和正常通过不应被误报为任务阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        for gate_yaml in (
            "  []",
            """  - stage: third_party
    applicability: not_applicable
    reason: 本次范围不调用第三方接口。
    basis: 需求范围只包含本地流程。
    required_by_source: false
    required_now: false
    completed_validation: []
    substitute_validation: []
    manual_follow_up: N/A
    pass_standard: N/A""",
        ):
            with self.subTest(gate_yaml=gate_yaml), tempfile.TemporaryDirectory() as directory:
                document = Path(directory) / "normal.md"
                document.write_text(self._layered_document(gate_yaml), encoding="utf-8")
                result = validator.validate_document(document, "test", self.payload["profiles"]["test"], self.payload, Path(directory))
            self.assertTrue(result["valid"], result["errors"])
            self.assertFalse(result["task_blocker_closure"]["required"])

    def test_review_acceptance_gate_applicable_with_completed_validation_passes(self) -> None:
        """适用验证有完成证据时允许正式放行。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("""  - stage: functional_validation
    applicability: applicable
    reason: 本地功能验证属于当前范围。
    basis: 当前需求要求验证本地流程。
    required_by_source: true
    required_now: true
    completed_validation: [EVD-LOCAL-FUNCTIONAL-01]
    substitute_validation: []
    manual_follow_up: N/A
    pass_standard: 本地功能测试全部通过。""")
        errors: list[str] = []
        report = validator.check_plain_language_contract(text, errors)
        self.assertEqual(errors, [])
        self.assertEqual(report["release_status"], "allowed")

    def test_plain_language_opening_rejects_machine_details(self) -> None:
        """机器字段只能出现在技术章节，不能泄漏到 H1 后开场。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", opening=f"{LAYERED_OPENING} REQ-1 已完成，详见 F:/work/test.py:12。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertTrue(any("stable IDs" in error for error in errors))
        self.assertTrue(any("paths or line numbers" in error for error in errors))

    def test_plain_language_opening_requires_all_fixed_summary_labels(self) -> None:
        """固定摘要缺少任一标签时必须被机器识别。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", opening=LAYERED_OPENING.replace("范围：本文件说明当前事项；", "涉及内容：本文件说明当前事项；"))
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertIn("plain-language opening must contain summary field: 范围", errors)

    def test_plain_language_opening_allows_chinese_periods_and_no_terminology_declaration(self) -> None:
        """固定摘要允许中文句号分隔，并接受契约规定的无术语声明。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        opening = LAYERED_OPENING.replace("；", "。").replace("术语说明：无", "术语说明：无技术术语需要解释")
        text = self._layered_document("  []", opening=opening)
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertEqual(errors, [])

    def test_strict_trace_scopes_documents_by_target_source(self) -> None:
        """验证严格追踪只读取与目标文档共享根来源 ID 的文档。

        [参数] 无
        [返回] 无；断言无关来源对象不会污染目标严格追踪结果。
        最近修改时间：2026-08-01 02:10:52；补充历史 REVIEW/ACCEPT 链的兼容模式断言。
        """
        # 1. 构造目标完整周期和无关缺证据周期，确保两者 source_ids 不相交。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "目标_实施周期01.md"
            target.write_text(
                "---\ndoc_id: CYCLEDOC-A\nsource_ids: [SRC-A]\n---\n"
                "REQ-A AC-A CYCLE-A T01-01 TEST-A EVIDENCE-A\n"
                "T01-01 真实测试 停止 EVD-T01-01-IMPL-01 EVD-T01-01-TEST-01 "
                "EVD-T01-01-REVIEW-01 EVD-T01-01-ACCEPT-01",
                encoding="utf-8",
            )
            (root / "无关_实施周期02.md").write_text(
                "---\ndoc_id: CYCLEDOC-B\nsource_ids: [SRC-B]\n---\n"
                "REQ-B AC-B CYCLE-B T02-01 TEST-B EVIDENCE-B\n"
                "T02-01 真实测试 停止 EVD-T02-01-IMPL-01",
                encoding="utf-8",
            )
            errors: list[str] = []
            trace = validator.check_strict_trace(root, errors, target)

        # 2. 目标来源必须独立通过，报告不得包含无关任务。
        self.assertEqual(errors, [])
        self.assertEqual(trace["documents"], 1)
        self.assertEqual(trace["tasks"], ["T01-01"])
        self.assertEqual(trace["evidence_modes"]["T01-01"], "historical_compatibility")

    def test_plain_language_opening_rejects_unexplained_terminology(self) -> None:
        """术语说明不能只列技术词，必须声明无术语或给出中文解释。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", opening=LAYERED_OPENING.replace("术语说明：无", "术语说明：本次使用 API"))
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertIn("plain-language opening terminology must be 无 or a readable Chinese explanation", errors)

    def test_plain_language_opening_requires_h1_and_content(self) -> None:
        """白话契约必须有 H1，且 H1 后第一段不能为空。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        missing_h1 = self._layered_document("  []").replace("# 文档说明", "## 文档说明", 1)
        errors: list[str] = []
        validator.check_plain_language_contract(missing_h1, errors)
        self.assertTrue(any("must contain an H1" in error for error in errors))

        empty_opening = self._layered_document("  []", opening="")
        errors = []
        validator.check_plain_language_contract(empty_opening, errors)
        self.assertTrue(any("must not be empty" in error for error in errors))

    def test_plain_language_document_allows_generic_or_named_terminal_appendix(self) -> None:
        """旧通用附录和新命名双附录组都可作为末尾技术承载区。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="技术章节包含 REQ-1 和 `python test.py`。\n\n## 执行附录\n命令与样本。\n\n## 追踪附录\n稳定 ID 与证据。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertEqual(errors, [])

    def test_plain_language_document_allows_numbered_named_terminal_appendix_group(self) -> None:
        """带数字前缀的命名附录也属于有效的末尾附录组。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="## 5. 执行附录\n命令与样本。\n\n## 6. 追踪附录\n稳定 ID 与证据。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertEqual(errors, [])

    def test_plain_language_document_rejects_reversed_numbered_named_appendix_group(self) -> None:
        """编号存在时，命名附录仍必须先执行后追踪。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="## 5. 追踪附录\n稳定 ID 与证据。\n\n## 6. 执行附录\n命令与样本。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertIn("plain-language appendix group must order 执行附录 before 追踪附录 at the same heading level", errors)

    def test_plain_language_document_rejects_multiple_or_non_terminal_appendix(self) -> None:
        """重复附录或附录后又出现同级章节时阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="## 附录\n第一个附录。\n\n## 其他章节\n不应出现在附录后。\n\n## 附录：第二个\n重复。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertTrue(any("at most one" in error for error in errors))

    def test_plain_language_document_rejects_non_terminal_appendix_alone(self) -> None:
        """唯一附录后仍有同级章节时必须单独阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="## 执行附录\n补充说明。\n\n## 后续章节\n不应出现在附录后。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertIn("plain-language appendix group must be terminal", errors)

    def test_plain_language_document_rejects_non_contiguous_named_appendix_group(self) -> None:
        """执行附录和追踪附录之间夹入业务章节时必须阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document(
            "  []",
            technical="## 执行附录\n命令与样本。\n\n## 补充业务说明\n不属于附录组。\n\n## 追踪附录\n稳定 ID 与证据。",
        )
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertIn("plain-language appendix group must be contiguous", errors)

    def test_plain_language_document_allows_named_group_under_generic_parent_appendix(self) -> None:
        """通用父附录下的执行与追踪子附录属于兼容的单个末尾附录组。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document(
            "  []",
            technical="## 附录\n\n### 执行附录\n命令与样本。\n\n### 追踪附录\n稳定 ID 与证据。",
        )
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertEqual(errors, [])

    def test_plain_language_document_rejects_parallel_generic_and_named_appendices(self) -> None:
        """并列通用附录和命名附录不是兼容父子结构，必须阻断。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  []", technical="## 附录\n旧说明。\n\n## 执行附录\n命令与样本。")
        errors: list[str] = []
        validator.check_plain_language_contract(text, errors)
        self.assertIn("plain-language document must not mix generic and named appendix groups", errors)

    # test_template_registry_covers_all_managed_templates 验证 registry 声明与每个模板的三层结构同步。
    # [参数] 无：读取仓库内模板注册表与实际模板文件。
    # [返回] None：逐项断言模板存在、固定摘要完整且末尾双附录组实际存在并有效。
    # 最近修改时间：2026-07-14 00:00:00 + 强制 registry 中每个模板落实双附录而非仅允许其缺失。
    def test_template_registry_covers_all_managed_templates(self) -> None:
        """所有受管模板都必须声明并落实白话摘要和双附录结构。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        # 1. 注册表是受管模板的唯一枚举来源，数量、层次和路径必须一致。
        templates = self.template_registry["templates"]
        self.assertEqual(self.template_registry["template_count"], len(templates))
        self.assertEqual(
            self.template_registry["summary_opening"]["required_labels"],
            list(validator.PLAIN_LANGUAGE_SUMMARY_LABELS),
        )
        self.assertEqual(
            self.template_registry["terminal_appendix_group"]["required_order"],
            list(validator.PLAIN_LANGUAGE_NAMED_APPENDICES),
        )

        # 2. 每个注册模板必须实际存在，并具备 H1 固定摘要、执行附录和追踪附录。
        for entry in templates:
            with self.subTest(template_id=entry["template_id"]):
                template_path = ROOT / entry["path"]
                self.assertTrue(template_path.is_file(), entry["path"])
                self.assertEqual(entry["layers"], ["h1_summary", "execution_appendix", "tracking_appendix"])
                template_text = template_path.read_text(encoding="utf-8")
                opening = validator.h1_opening(template_text)
                for label in validator.PLAIN_LANGUAGE_SUMMARY_LABELS:
                    self.assertRegex(opening, rf"{label}\s*[：:]")
                appendix_records = validator.markdown_heading_records(template_text, normalize_numbering=False)
                appendix_matches = {
                    name: [
                        record
                        for record in appendix_records
                        if re.match(
                            rf"{validator.APPENDIX_NUMBER_PREFIX_PATTERN}{name}{validator.APPENDIX_HEADING_SUFFIX_PATTERN}",
                            record[1],
                        )
                    ]
                    for name in validator.PLAIN_LANGUAGE_NAMED_APPENDICES
                }
                self.assertEqual(len(appendix_matches["执行附录"]), 1, entry["path"])
                self.assertEqual(len(appendix_matches["追踪附录"]), 1, entry["path"])
                self.assertLess(
                    appendix_matches["执行附录"][0][2],
                    appendix_matches["追踪附录"][0][2],
                    entry["path"],
                )
                errors: list[str] = []
                validator.check_appendix_policy(template_text, errors)
                self.assertEqual(errors, [], entry["path"])

    def test_review_acceptance_gate_missing_fields_is_rejected(self) -> None:
        """门禁记录缺少固定字段时不能被当作空门禁放行。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = self._layered_document("  - stage: review\n    applicability: applicable")
        errors: list[str] = []
        report = validator.check_plain_language_contract(text, errors)
        self.assertFalse(report["valid"])
        self.assertTrue(any("gate.schema_invalid" in error for error in errors))

    def test_headings_ignore_code_fence_titles(self) -> None:
        """代码块中的伪标题不应参与章节解析。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = "# 正式标题\n开场说明。\n\n```markdown\n## 代码示例标题\n```\n\n## 正式章节\n"
        self.assertEqual(validator.headings(text), ["正式标题", "正式章节"])

    def test_tilde_fence_titles_do_not_change_heading_baseline(self) -> None:
        """波浪线代码围栏中的伪标题也不参与标题解析。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        text = "# 正式标题\n开场说明。\n\n~~~markdown\n## 代码示例标题\n~~~\n\n## 正式章节\n"
        self.assertEqual(validator.headings(text), ["正式标题", "正式章节"])

    def test_generic_document_profiles_accept_layered_document(self) -> None:
        """所有新增文档类型 profile 都接受同一份分层文档。

        [参数] 无
        [返回] 无；断言每个 profile 接受与其契约匹配的分层样例。
        最近修改时间：2026-08-01 02:10:52；将 style_regression 纳入通用 profile 回归。
        """
        # 1. 构造通用分层文档，并为 style_regression 切换为其专用样例。
        text = self._layered_document("  []", technical="图片资产决策：N/A + 原因 + 证据：本次不需要视觉材料。")
        profile_names = ("bug", "test", "review", "final_acceptance", "style_regression", "architecture", "delivery", "project_design", "work_report")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document = root / "layered.md"
            document.write_text(text, encoding="utf-8")
            for profile_name in profile_names:
                with self.subTest(profile=profile_name):
                    profile = self.payload["profiles"][profile_name]
                    document.write_text(
                        style_regression_fixture() if profile_name == "style_regression" else text,
                        encoding="utf-8",
                    )
                    result = validator.validate_document(document, profile_name, profile, self.payload, root)
                    # 2. 每个 profile 都必须接受符合自身契约的分层样例。
                    self.assertTrue(result["valid"], result["errors"])

    # 验证 Bug profile 摘要字段兼容只命中对应章节组且保留失败边界。
    # [参数] self: 测试上下文。
    # [返回] None：断言精确摘要字段映射和失败边界。
    # 最近修改时间：2026-10-22 14:34:54 增加 Bug profile 摘要字段兼容回归。
    def test_bug_summary_fields_satisfy_only_exact_legacy_sections(self) -> None:
        """精确摘要字段只兼容指定章节组，不绕过标题或空章节校验。

        最近修改时间：2026-12-14 00:00:00；补齐存量测试方法缺失的元信息字段。
        """
        profile = self.payload["profiles"]["bug"]
        # 1. 两个摘要字段都有效且必需标题均缺失时应兼容通过。
        text = "# 问题\n结论：已修复；完成标准：验证通过。\n\n## 证据\n已有真实证据。\n"
        errors: list[str] = []
        validator.check_sections(text, profile, errors)
        self.assertEqual(errors, [])

        # 2. 已存在但为空的必需标题仍应失败，不能触发摘要回退。
        text = "# 问题\n结论：已修复；完成标准：验证通过。\n\n## 结论\n\n## 证据\n已有真实证据。\n"
        errors = []
        validator.check_sections(text, profile, errors)
        self.assertEqual(len(errors), 1)
        self.assertIn("missing one of required sections", errors[0])

        # 3. 缺少任一对应摘要字段时仍应失败。
        text = "# 问题\n结论：已修复。\n\n## 证据\n已有真实证据。\n"
        errors = []
        validator.check_sections(text, profile, errors)
        self.assertEqual(len(errors), 1)
        self.assertIn("missing one of required sections", errors[0])

        # 4. 未配置映射时保留原有必需标题行为。
        profile_without_aliases = {
            key: value for key, value in profile.items() if key != "section_summary_field_aliases"
        }
        errors = []
        validator.check_sections(
            "# 问题\n结论：已修复；完成标准：验证通过。\n\n## 证据\n已有真实证据。\n",
            profile_without_aliases,
            errors,
        )
        self.assertEqual(len(errors), 2)

        # 5. 映射格式损坏时失败关闭并报告配置错误。
        profile_with_invalid_aliases = {**profile, "section_summary_field_aliases": "结论"}
        errors = []
        validator.check_sections(
            "# 问题\n结论：已修复；完成标准：验证通过。\n",
            profile_with_invalid_aliases,
            errors,
        )
        self.assertIn("invalid section_summary_field_aliases profile mapping", errors)
        self.assertEqual(len(errors), 3)

if __name__ == "__main__":
    unittest.main()
