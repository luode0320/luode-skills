"""绑定核对的路径形态口径契约测试。

最近修改时间：2026-12-14 17:05:00，新增绑定核对两层口径与案例 JSON 语法的契约断言。
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path


TEST_DIR = Path(__file__).resolve().parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

SKILL_ROOT = Path(__file__).resolve().parents[2] / "git-worktree-rules"
BINDING = (SKILL_ROOT / "references" / "independent-session-binding.md").read_text(
    encoding="utf-8"
)
CASE = (SKILL_ROOT / "references" / "case-independent-session-worktree.md").read_text(
    encoding="utf-8"
)


class BindingPathFormContractTests(unittest.TestCase):
    """验证绑定核对对路径形态差异的处理口径。"""

    def test_binding_check_splits_git_layer_and_workspace_layer(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:05:00，锁定绑定核对分两层。"""
        # 实测：同一目录有 MSYS 逻辑路径、映射盘符、Git 物理解析三种形态，字符串互不相等。
        # 绑定核对必须分两层：Git 层用两边都由 Git 输出的同名结果比较，
        # 会话工作目录层先统一形态再比较。
        self.assertIn("第一层：Git 层", BINDING)
        self.assertIn("第二层：会话工作目录层", BINDING)
        self.assertIn("pwd -W", BINDING)
        self.assertIn("同址不同串", BINDING)
        # 旧写法要求直接核对 pwd，且没有形态统一的说明。
        self.assertNotIn("pwd                                    # 应为 worktree 绝对路径", BINDING)

    def test_binding_check_documents_path_form_divergence(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:05:00，锁定三种路径形态已登记。"""
        forms = (
            "/g/home/luode/luode-skills",
            "G:/home/luode/luode-skills",
            "D:/谷歌云盘/luode-skills",
        )
        for form in forms:
            self.assertIn(form, BINDING)

    def test_binding_check_uses_git_dir_as_isolation_credential(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:05:00，锁定 --git-dir 作为隔离身份凭据。"""
        # 实测：链接 worktree 内 --git-dir 指向 <主仓库>/.git/worktrees/<名>，
        # 主工作区里指向 <主仓库>/.git，两者不可能相同，可直接当隔离凭据。
        self.assertIn(
            "会话的 `--git-dir` 必须与目标 worktree 的 `--git-dir` 完全一致", BINDING
        )

    def test_binding_check_has_host_binding_layer(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，锁定宿主绑定层单独核验。"""
        # shell 的工作目录可随命令改变，宿主的会话工作目录是会话属性，两者不是一回事。
        self.assertIn("第三层：宿主绑定层", BINDING)
        self.assertIn("不得把 shell 位置当成宿主绑定的证据", BINDING)

    def test_host_binding_layer_cannot_default_to_pass(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，锁定无法核验不算通过。"""
        # 规则 7 是强制规则，宿主元数据缺失时不能默认放行。
        self.assertIn("本层无法核验，不算通过", BINDING)
        self.assertIn("无法核验」不等于「默认通过", BINDING)

    def test_binding_check_requires_all_three_layers(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，锁定三层全过才开工。"""
        self.assertIn("三层全部通过才开工", BINDING)

    def test_case_reference_json_example_is_valid(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:05:00，锁定案例 JSON 示例语法合法。"""
        fence = chr(96) * 3
        blocks = re.findall(fence + r"json\r?\n(.*?)" + fence, CASE, re.S)
        self.assertTrue(blocks, "案例文件应含 JSON 示例")
        for block in blocks:
            json.loads(block)


if __name__ == "__main__":
    unittest.main()
