"""凭据落点违例判定主流程。

把「疑似凭据原值落点」与「私钥本体落点」两类判定从命令行入口中拆出，
保持入口文件只承担参数解析与输出。

判定口径（对齐 `AGENTS.md` 受管章节「凭据与服务器信息默认存知识库」）：
- 原值写入代码 / 配置本身**允许**，本模块不把「写了真凭据」判为违规。
- 判为落点问题的是「该走知识库却没走、且没有登记回退理由」的情况。
- 回退留痕按凭据逐条匹配：一条历史留痕只豁免它提到的那个凭据。

红线：本模块产出的违例明细只含 path、line、kind，**不含任何凭据原值**。
"""
from __future__ import annotations

from pathlib import Path

from credential_patterns import (
    ASSIGNMENT_PATTERN,
    CREDENTIAL_KEY_PATTERN,
    PRIVATE_KEY_PATTERN,
    PRIVATE_KEY_REGEX_DEFINITION_PATTERN,
    credential_hints,
    has_fallback_evidence,
    is_placeholder,
    is_sentinel,
    looks_like_secret,
)


def check_files(paths: list[Path], root: Path) -> list[dict]:
    """对给定文件集合执行凭据落点判定。

    [参数] paths: 待检查文件列表；root: 仓库根目录。
    [返回] list[dict]：违例明细，每项含 path、line、kind。
    最近修改时间：2026-12-13 23:30:00；回退留痕改为按凭据逐条匹配。
    """

    findings: list[dict] = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for index, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue
            # 1. 私钥文件头属于凭据本体，直接记为落点问题；
            #    「检测私钥的正则定义」不是私钥本体，排除。
            if PRIVATE_KEY_PATTERN.search(line) and not PRIVATE_KEY_REGEX_DEFINITION_PATTERN.search(line):
                findings.append(
                    {
                        "path": path.relative_to(root).as_posix(),
                        "line": index,
                        "kind": "私钥本体落点",
                    }
                )
                continue
            # 2. 键名命中凭据类且赋了非占位符字面量时判为疑似落点。
            match = ASSIGNMENT_PATTERN.search(line)
            if not match:
                continue
            if not CREDENTIAL_KEY_PATTERN.search(match.group("key")):
                continue
            if is_placeholder(match.group("value")):
                continue
            # 3. 已按本凭据登记回退理由时不判为落点问题。
            hints = credential_hints(match.group("key"), match.group("value"))
            if has_fallback_evidence(root, hints):
                continue
            # 4. 测试哨兵样本不是真实凭据，不判为落点问题。
            if is_sentinel(match.group("value")):
                continue
            # 5. 只有具备真实凭据形态（高熵混合串）才判为落点问题；
            #    低熵业务值沿用 `AGENTS.md` 的允许口径，不误伤普通配置。
            if not looks_like_secret(match.group("value")):
                continue
            findings.append(
                {
                    "path": path.relative_to(root).as_posix(),
                    "line": index,
                    "kind": "疑似凭据原值落点",
                }
            )
    findings.sort(key=lambda item: (item["path"], item["line"], item["kind"]))
    return findings


__all__ = ["check_files"]
