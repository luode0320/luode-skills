"""凭据落点判定原语。

判据来源：`AGENTS.md` 的受管章节「凭据与服务器信息默认存知识库（最高优先级，强制）」——
默认真源是知识库 `60-Secrets/`；项目代码 / 配置只在知识库不可读或用户当轮明确要求时
才作回退，且必须把回退原因记进 `PROJECT_CURRENT.md`。

重要口径：该章节同时明确「允许将真实 API key、token、密码、私钥、连接串原值有意持久化到
代码、配置、普通维护文档和对应 Git 提交」，因此本模块**不得**把凭据写入代码本身判为违规。
本模块判定的是「是否缺少应有的知识库登记或回退留痕」，即落点合规性，而不是原值禁令。

红线：任何输出都不得包含凭据原值，只报文件名、行号与类别。
因此回退留痕的匹配线索只用**赋值键名**与**知识库指代文件名**，不使用凭据原值本身。
"""
from __future__ import annotations

import re
from pathlib import Path

# 凭据类键名：命中这些键名且赋了非空字面量时判为疑似凭据落点。
# 不用 \b 词边界：下划线属于词字符，DB_PASSWORD 这类前缀写法会因边界不成立而漏判，
# 因此改为「以分隔符或字符串首尾界定」的匹配方式。
CREDENTIAL_KEY_PATTERN = re.compile(
    r"(?i)(?:^|[^A-Za-z0-9])"
    r"(?:[A-Za-z0-9]*[_-])?"
    r"(?:password|passwd|pwd|secret|apikey|api[_-]?key|access[_-]?key|"
    r"private[_-]?key|token|credential|auth[_-]?token|client[_-]?secret)"
    r"(?:[^A-Za-z0-9]|$)"
)

# 赋值形态：键名后面跟等号或冒号再跟引号包裹的值。
ASSIGNMENT_PATTERN = re.compile(
    r"(?P<key>[A-Za-z_][A-Za-z0-9_\-]*)\s*[:=]\s*[\"'](?P<value>[^\"'\n]+)[\"']"
)

# 私钥文件头：出现即说明是凭据本体。
# 口径说明：私钥标记出现在行内任意位置都算命中，这样单行内联私钥
# （PRIVATE_KEY = "-----BEGIN RSA PRIVATE KEY-----..."）也能检出。
PRIVATE_KEY_PATTERN = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")

# 「检测私钥的正则定义」形态：形如 re.compile(r"-----BEGIN ... PRIVATE KEY-----")，
# 行内出现的是正则源码而不是私钥本体，命中私钥标记但必须排除。
PRIVATE_KEY_REGEX_DEFINITION_PATTERN = re.compile(
    r"(re\.compile|re\.match|re\.search|pattern\s*=|PATTERN\s*=)"
    r"[^\n]*-----BEGIN [A-Z ]*PRIVATE KEY-----"
)

# 回退留痕登记位点：提到这些文件才算已登记回退理由。
FALLBACK_EVIDENCE_FILES = ("PROJECT_CURRENT.md",)

# 回退说明词：只有写明「为什么回退」才算有效留痕。
FALLBACK_REASON_PATTERN = re.compile(
    r"(回退|fallback|知识库不可读|60-Secrets|用户.{0,6}(明确)?要求)"
)

# 知识库指代文件名：形如 60-Secrets/db.yaml 的登记文件名，作为留痕匹配线索。
KNOWLEDGE_FILE_PATTERN = re.compile(
    r"([A-Za-z0-9_\-]+\.(?:yaml|yml|env))"
)

# 这些值明显是占位符而不是真实凭据，不判为落点问题。
PLACEHOLDER_VALUES = frozenset(
    {
        "xxx", "todo", "changeme", "your_password", "your_token", "your_api_key",
        "<password>", "<token>", "<secret>", "<api_key>", "placeholder", "example",
        "test", "dummy", "fake", "none", "null", "",
    }
)

# 明显的测试哨兵标记：值里带这些词说明是夹具样本而非真实凭据。
# 口径：`AGENTS.md` 允许把真实凭据有意持久化到代码 / 配置，
# 因此门禁必须能区分「真实凭据」与「测试哨兵」，否则会误伤测试资产。
SENTINEL_MARKERS = (
    "fixture",
    "placeholder",
    "dummy",
    "fake",
    "sample",
    "example",
    "changeme",
    "your_",
    "your-",
    "test-",
    "test_",
    "见 60-secrets",
)


def is_placeholder(value: str) -> bool:
    """判断字面量是否只是占位符而非真实凭据。

    [参数] value: 待判断的赋值右侧字面量。
    [返回] bool: 属于占位符形态时为 True。
    最近修改时间：2026-12-13 18:00:00；由 check_credential_placement 拆出为独立原语模块。
    """

    # 1. 去掉首尾空白后与占位符名单比对，忽略大小写。
    stripped = value.strip().lower()
    if stripped in PLACEHOLDER_VALUES:
        return True
    # 2. 形如 <xxx> 或 ${VAR} 的模板引用不算真实凭据。
    return bool(re.fullmatch(r"<[^>]+>|\$\{[^}]+\}|\$[A-Za-z_][A-Za-z0-9_]*", stripped))


def is_sentinel(value: str) -> bool:
    """判断字面量是否明显是测试哨兵样本。

    [参数] value: 待判断的赋值右侧字面量。
    [返回] bool: 含哨兵标记时为 True。
    最近修改时间：2026-12-13 23:55:00；新增测试哨兵识别原语。
    """

    # 1. 哨兵标记大小写不敏感，避免夹具样本被判成真实凭据。
    lowered = (value or "").lower()
    return any(marker in lowered for marker in SENTINEL_MARKERS)


def looks_like_secret(value: str) -> bool:
    """判断字面量是否具备真实凭据的形态特征。

    [参数] value: 待判断的赋值右侧字面量。
    [返回] bool: 具备高熵随机串形态时为 True。
    最近修改时间：2026-12-13 23:55:00；新增真实凭据形态判定原语。
    """

    # 1. 真实凭据通常是 16 位以上的混合大小写字母数字串，且不是纯单词。
    stripped = (value or "").strip()
    if len(stripped) < 16:
        return False
    if not re.search(r"[A-Za-z]", stripped) or not re.search(r"[0-9]", stripped):
        return False
    # 2. 含分隔符的连接串与带空格的可读句式都不像随机凭据。
    if " " in stripped:
        return False
    return True


def credential_hints(key: str, value: str) -> list[str]:
    """提取用于回退留痕匹配的线索。

    [参数] key: 赋值键名；value: 赋值右侧字面量。
    [返回] list[str]: 线索列表，可能为空。
    最近修改时间：2026-12-13 23:30:00；线索只用键名与知识库文件名，不含凭据原值。
    """

    # 1. 键名是本条凭据的稳定标识，可直接用于留痕匹配。
    hints = [key.strip().lower()] if key else []
    # 2. 值里出现知识库登记文件名时一并作为线索。
    match = KNOWLEDGE_FILE_PATTERN.search(value or "")
    if match:
        hints.append(match.group(1).lower())
    return hints


def has_fallback_evidence(root: Path, hints: list[str]) -> bool:
    """判断仓库内是否已登记与该凭据相关的回退理由。

    [参数] root: 仓库根目录；hints: 凭据匹配线索列表。
    [返回] bool: 找到与该凭据匹配的回退留痕时为 True。
    最近修改时间：2026-12-13 23:30:00；回退留痕改为按凭据逐条匹配，避免一条历史记录抑制全仓告警。
    """

    # 1. 线索为空时无法判定对应关系，不得据此豁免。
    normalized = [item.strip().lower() for item in hints if item and item.strip()]
    if not normalized:
        return False
    for name in FALLBACK_EVIDENCE_FILES:
        path = root / name
        if not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for line in content.splitlines():
            # 2. 留痕行必须写明回退原因，并提到本凭据的线索。
            if not FALLBACK_REASON_PATTERN.search(line):
                continue
            lowered = line.lower()
            if any(hint in lowered for hint in normalized):
                return True
    return False


__all__ = [
    "ASSIGNMENT_PATTERN",
    "CREDENTIAL_KEY_PATTERN",
    "FALLBACK_EVIDENCE_FILES",
    "FALLBACK_REASON_PATTERN",
    "KNOWLEDGE_FILE_PATTERN",
    "PRIVATE_KEY_PATTERN",
    "credential_hints",
    "has_fallback_evidence",
    "is_placeholder",
]
