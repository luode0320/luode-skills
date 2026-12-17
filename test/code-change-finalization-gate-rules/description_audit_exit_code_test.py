"""验证 description 审计的退出码语义与阻断缺口判定。"""

from __future__ import annotations

import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest


SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "code-change-finalization-gate-rules" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from description_audit import main  # noqa: E402


# 合格描述：既有触发线索也有边界表述，长度落在 ok 档。
GOOD_DESCRIPTION = "用于判断新增或修改业务代码时的注释与复用写法。触发于新增代码文件。不负责业务正确性判断。"

# 缺触发线索：描述里没有命中任何触发词表词条，长度落在非阻断档位。
# 文案刻意避开触发词表里的「当」「用于」「使用」「触发」等字样，避免夹具自身命中判据。
NO_TRIGGER_DESCRIPTION = (
    "本段说明只描述本目录文件的历史沿革与目录结构约定，不涉及任何业务判据。"
    "内容覆盖文件命名、存放位置、引用方式与维护责任四部分，每部分都给出可核对的事实依据。"
    "读者据此判断改动是否越界，审计结果只反映文本本身的可核对性，最终结论仍由人工给出。"
    "本段文字长度足以脱离过短档位，便于在摘要中稳定复现同一分档结论。"
)

# 缺边界表述：既无强边界也无约束词，边界判据落在 none 档。
NO_BOUNDARY_DESCRIPTION = "当新增或修改接口入口时触发，负责接口命名与参数顺序的约定说明，长度足够长以便落入 ok 长度分档。"

# 缺 description：front matter 里没有 description 键。
MISSING_DESCRIPTION_BODY = "---\nname: sample-rules\n---\n\n正文。\n"


def _write_skill(root: Path, name: str, body: str) -> None:
    """在夹具仓库内落一个 skill 目录。

    [参数] root: 夹具仓库根；name: skill 目录名；body: SKILL.md 全文。
    [返回] 无。
    最近修改时间：2026-12-17 00:50:00；新增夹具写入函数，供退出码用例复用。
    """

    # 1. 目录名避开排除口径，确保被审计收集层纳入本地口径。
    directory = root / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "SKILL.md").write_text(body, encoding="utf-8")


def _run_audit(root: Path) -> tuple[int, str]:
    """运行审计入口并收集标准输出。

    [参数] root: 夹具仓库根。
    [返回] 元组：第一项为退出码，第二项为标准输出文本。
    最近修改时间：2026-12-17 00:50:00；新增执行封装，避免用例重复处理输出重定向。
    """

    # 1. 重定向标准输出后调用生产入口，拿到真实退出码与摘要文本。
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(["--root", str(root)])
    return code, buffer.getvalue()


class DescriptionAuditExitCodeTests(unittest.TestCase):
    """验证审计结论能通过退出码被机器判定。"""

    def test_clean_repository_returns_zero(self) -> None:
        """验证全仓无缺口时退出码为 0。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 00:50:00；覆盖无缺口不得被误判为失败的基线。
        """

        # 1. 只放一个合格 skill，四类缺口都应为空。
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_skill(root, "alpha-rules", f"---\nname: alpha-rules\ndescription: {GOOD_DESCRIPTION}\n---\n\n正文。\n")
            code, output = _run_audit(root)

        # 2. 退出码为 0，摘要里四类缺口计数都是 0。
        self.assertEqual(code, 0)
        for label in ("no-description", "no-trigger", "no-boundary", "placeholder"):
            self.assertIn(f"[{label}] 0", output)

    def test_missing_description_returns_nonzero(self) -> None:
        """验证缺 description 时退出码非零。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 00:50:00；覆盖缺 description 的阻断路径。
        """

        # 1. front matter 没有 description 键，收集层按空正文计零分。
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_skill(root, "alpha-rules", MISSING_DESCRIPTION_BODY)
            code, output = _run_audit(root)

        # 2. 退出码非零且摘要点名该缺口类别。
        self.assertEqual(code, 1)
        self.assertIn("[no-description] 1", output)

    def test_no_trigger_returns_nonzero(self) -> None:
        """验证缺触发线索时退出码非零。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 00:50:00；覆盖缺触发的阻断路径。
        """

        # 1. 描述不含触发词表命中的词，触发线索判为未命中。
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_skill(root, "alpha-rules", f"---\nname: alpha-rules\ndescription: {NO_TRIGGER_DESCRIPTION}\n---\n\n正文。\n")
            code, output = _run_audit(root)

        # 2. 退出码非零且摘要点名该缺口类别。
        self.assertEqual(code, 1)
        self.assertIn("[no-trigger] 1", output)

    def test_no_boundary_returns_nonzero(self) -> None:
        """验证缺边界表述时退出码非零。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 00:50:00；覆盖缺边界的阻断路径。
        """

        # 1. 描述有触发词但无任何边界与约束表述，边界判据落在 none 档。
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_skill(root, "alpha-rules", f"---\nname: alpha-rules\ndescription: {NO_BOUNDARY_DESCRIPTION}\n---\n\n正文。\n")
            code, output = _run_audit(root)

        # 2. 退出码非零且摘要点名该缺口类别。
        self.assertEqual(code, 1)
        self.assertIn("[no-boundary] 1", output)

    def test_boundary_weak_does_not_block(self) -> None:
        """验证边界弱档不阻断。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 00:50:00；固化弱档不阻断的既有口径。
        """

        # 1. 描述只含约束词，边界判据落在 weak 档，不属于阻断键。
        weak = "当新增或修改业务代码时触发，负责注释写法与函数头格式校验。严禁遗漏参数说明，长度足够长以便落入 ok 分档。"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_skill(root, "alpha-rules", f"---\nname: alpha-rules\ndescription: {weak}\n---\n\n正文。\n")
            code, output = _run_audit(root)

        # 2. 退出码为 0，边界分布里 weak 为 1 而 none 为 0。
        self.assertEqual(code, 0)
        self.assertIn("'weak': 1", output)
        self.assertIn("[no-boundary] 0", output)

    def test_selftest_mode_still_returns_zero(self) -> None:
        """验证解析自检模式不受退出码改造影响。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 00:50:00；覆盖自检路径不被新语义误伤。
        """

        # 1. 自检模式只跑解析层，不进入仓库审计分支。
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["--selftest"])

        # 2. 退出码为 0 且失败数为 0。
        self.assertEqual(code, 0)
        self.assertIn("[selftest] failures=0", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
