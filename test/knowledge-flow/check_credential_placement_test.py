"""凭据落点门禁的本地契约测试。

覆盖六条判定路径：疑似真实凭据落点检出、输出不含原值、占位符放行、
非凭据键名放行、已登记回退理由放行、无关留痕不得抑制本条告警、私钥本体检出。

红线：测试用例本身不写入任何真实凭据，样本一律是构造的高熵假串。
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "knowledge-flow" / "scripts" / "check_credential_placement.py"

# 构造的高熵假串，仅用于触发形态判定，不是真实凭据。
FAKE_SECRET = "RealSecretValue123456"

# 凭据键名 + 高熵值，应判为疑似落点。
SECRET_CASE = f'DB_PASSWORD = "{FAKE_SECRET}"\n'

# 知识库指代占位符，不是真实凭据。
PLACEHOLDER_CASE = 'DB_PASSWORD = "<见 60-Secrets/db.yaml>"\n'

# 普通配置键名，不属于凭据。
PLAIN_CASE = 'DB_HOST = "127.0.0.1"\n'

# 已按该凭据登记回退理由的留痕内容，只提到 db_password。
FALLBACK_EVIDENCE = (
    "# 状态\n\n凭据回退：db_password 知识库不可读，本轮按用户明确要求写入代码。\n"
)

# 与上述留痕无关的另一条凭据，留痕中未提及该键名。
OTHER_SECRET_CASE = 'GIT_TOKEN = "AnotherSecretValue654321"\n'

# 私钥文件头，属于凭据本体。
PRIVATE_KEY_CASE = "-----BEGIN RSA PRIVATE KEY-----\n"

# 「检测私钥的正则定义」形态：私钥字面串出现在源码行内，不是私钥本体。
PRIVATE_KEY_REGEX_CASE = (
    'PATTERN = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")' + "\n"
)

# 单行内联私钥：私钥本体写在赋值右侧的同一行里。
INLINE_PRIVATE_KEY_CASE = (
    'PRIVATE_KEY = "-----BEGIN RSA PRIVATE KEY-----MIIEowIBAAKCAQEA"' + "\n"
)


class CheckCredentialPlacementTests(unittest.TestCase):
    """凭据落点门禁的契约用例集合。

    [参数] 无。
    [返回] 无：本类为用例容器。
    最近修改时间：2026-12-14 10:20:00；新增凭据落点门禁本地契约测试。
    """

    def _run(self, files: dict[str, str], target: str) -> subprocess.CompletedProcess:
        """在临时仓库写入样例并执行凭据落点门禁。

        [参数] files: 相对路径到文本内容的映射；target: 本次要送检的相对路径。
        [返回] subprocess.CompletedProcess: 门禁脚本的完整执行结果。
        最近修改时间：2026-12-14 10:30:00；修正送检路径误用循环残留变量导致的假通过。
        """
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for relative, source in files.items():
                item = base / relative
                item.parent.mkdir(parents=True, exist_ok=True)
                item.write_text(source, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--root", str(base), "--path", target],
                capture_output=True,
                text=True,
                encoding="utf-8",
                cwd=ROOT,
            )

    def test_secret_placement_blocks(self) -> None:
        """验证疑似真实凭据落点被检出且退出码为 1。

        [参数] 无：使用模块级 SECRET_CASE 样例。
        [返回] None: 断言违例明细与失败退出码。
        最近修改时间：2026-12-14 10:20:00；新增疑似落点检出用例。
        """
        result = self._run({"config.py": SECRET_CASE}, "config.py")
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("[疑似凭据原值落点]", result.stdout)
        self.assertIn("CREDENTIAL: FAIL", result.stdout)

    def test_output_never_echoes_secret(self) -> None:
        """验证门禁输出不包含凭据原值。

        [参数] 无：使用模块级 SECRET_CASE 样例。
        [返回] None: 断言输出中不含原值。
        最近修改时间：2026-12-14 10:20:00；新增原值不回显用例。
        """
        result = self._run({"config.py": SECRET_CASE}, "config.py")
        self.assertNotIn(FAKE_SECRET, result.stdout)
        self.assertNotIn(FAKE_SECRET, result.stderr)

    def test_placeholder_passes(self) -> None:
        """验证知识库指代占位符不被判为凭据落点。

        [参数] 无：使用模块级 PLACEHOLDER_CASE 样例。
        [返回] None: 断言通过结论。
        最近修改时间：2026-12-14 10:20:00；新增占位符放行用例。
        """
        result = self._run({"config.py": PLACEHOLDER_CASE}, "config.py")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("CREDENTIAL: PASS", result.stdout)

    def test_plain_config_passes(self) -> None:
        """验证非凭据键名的普通配置不被误判。

        [参数] 无：使用模块级 PLAIN_CASE 样例。
        [返回] None: 断言通过结论。
        最近修改时间：2026-12-14 10:20:00；新增普通配置放行用例。
        """
        result = self._run({"config.py": PLAIN_CASE}, "config.py")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("CREDENTIAL: PASS", result.stdout)

    def test_registered_fallback_passes(self) -> None:
        """验证已按该凭据登记回退理由后不再判为落点问题。

        [参数] 无：使用模块级 SECRET_CASE 与 FALLBACK_EVIDENCE 样例。
        [返回] None: 断言通过结论。
        最近修改时间：2026-12-14 10:20:00；新增回退留痕放行用例。
        """
        result = self._run(
            {"config.py": SECRET_CASE, "PROJECT_CURRENT.md": FALLBACK_EVIDENCE},
            "config.py",
        )
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("CREDENTIAL: PASS", result.stdout)

    def test_unrelated_fallback_does_not_suppress(self) -> None:
        """验证提到其他凭据的留痕不会抑制本条告警。

        [参数] 无：使用模块级 OTHER_SECRET_CASE 与只提 db_password 的留痕。
        [返回] None: 断言仍判为落点问题。
        最近修改时间：2026-12-14 10:25:00；修正为键名真正不匹配的负向用例。
        """
        result = self._run(
            {"config.py": OTHER_SECRET_CASE, "PROJECT_CURRENT.md": FALLBACK_EVIDENCE},
            "config.py",
        )
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("CREDENTIAL: FAIL", result.stdout)

    def test_inline_private_key_blocks(self) -> None:
        """验证单行内联私钥被判为落点问题。

        [参数] 无：使用模块级 INLINE_PRIVATE_KEY_CASE 样例。
        [返回] None: 断言违例明细与失败退出码。
        最近修改时间：2026-12-14 12:10:00；新增单行内联私钥检出用例。
        """
        result = self._run({"inline.py": INLINE_PRIVATE_KEY_CASE}, "inline.py")
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("[私钥本体落点]", result.stdout)

    def test_private_key_pattern_definition_not_flagged(self) -> None:
        """验证「检测私钥的正则定义」不被误判为私钥本体。

        [参数] 无：使用模块级 PRIVATE_KEY_REGEX_CASE 样例。
        [返回] None: 断言通过结论。
        最近修改时间：2026-12-14 11:45:00；新增正则定义不误报用例。
        """
        result = self._run({"checker.py": PRIVATE_KEY_REGEX_CASE}, "checker.py")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("CREDENTIAL: PASS", result.stdout)

    def test_private_key_blocks(self) -> None:
        """验证私钥本体被判为落点问题。

        [参数] 无：使用模块级 PRIVATE_KEY_CASE 样例。
        [返回] None: 断言违例明细与失败退出码。
        最近修改时间：2026-12-14 10:20:00；新增私钥本体检出用例。
        """
        result = self._run({"id_rsa.pem": PRIVATE_KEY_CASE}, "id_rsa.pem")
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("[私钥本体落点]", result.stdout)


if __name__ == "__main__":
    unittest.main()
