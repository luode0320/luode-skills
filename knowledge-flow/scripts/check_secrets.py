#!/usr/bin/env python3
"""校验知识库凭据目录 60-Secrets 的命名、索引对齐、id 一致、泄漏与 git 忽略状态。

设计前提：知识库索引脚本全部按 `rglob("*.md")` 扫描，凭据用 `.yaml` / `.env` 存放天生
不进 `_index.json`。本脚本守住这条通道不被破坏——一旦有人在活动区笔记或索引 JSON 里
写进凭据值，或索引表与磁盘文件双向漂移，立即判 FAIL。

检查项（五项，任一失败整体 FAIL）：
1. 文件名合规：匹配三段式 `<类型>--<服务>--<环境>.<ext>`，`_` 开头元文件豁免。
2. 索引双向对齐：磁盘每个凭据文件在 `_SECRETS_INDEX.md` 有且仅有一行；表内每行指向
   的文件真实存在。
3. id 与文件名一致：`.yaml` 内的 `id` 字段等于文件名去扩展名。
4. 泄漏检测：`60-Secrets/` 内的凭据值不得出现在活动区笔记与 `_index.json` /
   `_index_summary.json`。
5. git 忽略：知识库根存在 `.git` 时，`60-Secrets/` 必须被 `.gitignore` 覆盖。

用法：
    python check_secrets.py            # 全量校验，人读输出
    python check_secrets.py --json     # 机器可读
    python check_secrets.py --root DIR # 指定知识库根（默认按宿主候选解析）

退出码：0 = PASS，1 = FAIL。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# 知识库根跨宿主解析，口径与 audit_vault_knowledge.py 保持一致。
KB_ROOT_ENV = "KNOWLEDGE_VAULT_ROOT"
KB_ROOT_CANDIDATES = (
    Path("D:/谷歌云盘/知识库"),
    Path("/mnt/d/谷歌云盘/知识库"),
)
SECRETS_DIR_NAME = "60-Secrets"
INDEX_NAME = "_SECRETS_INDEX.md"
TEMPLATE_NAME = "_TEMPLATE.yaml"
# 凭据扩展名白名单：`.disabled` 停用态也接受，它只是把原文件改名保留历史。
CREDENTIAL_SUFFIXES = (".yaml", ".yml", ".env", ".disabled")
# 文件名三段式：<类型>--<服务>--<环境或标识>.<ext>。
SECRET_TYPE_PATTERN = r"(?:account|database|middleware|server|apitoken|cert|other)"
SAFE_SEGMENT = r"[a-z0-9][a-z0-9-]*"
FILENAME_RE = re.compile(rf"^{SECRET_TYPE_PATTERN}--{SAFE_SEGMENT}--{SAFE_SEGMENT}\.(?:yaml|yml|env)$")
DISABLED_RE = re.compile(
    rf"^{SECRET_TYPE_PATTERN}--{SAFE_SEGMENT}--{SAFE_SEGMENT}\.(?:yaml|yml|env)\.disabled$"
)
# `.env` 里低于该长度的值不参与泄漏扫描：太短的值（如 "1"、"true"）会把正常笔记文本误判。
MIN_LEAK_VALUE_LEN = 8
# 这些键名承载的是引用/说明而非密钥本体，扫描时跳过，避免把路径当凭据值做泄漏比对。
NON_SECRET_KEYS = frozenset(
    {
        "id",
        "type",
        "service",
        "env",
        "owner",
        "purpose",
        "projects",
        "source_of_truth",
        "rotate_hint",
        "created",
        "updated",
        "notes",
        "host",
        "port",
        "database",
        "user",
        "username",
        "ssh_host",
        "ssh_port",
        "ssh_user",
        "ssh_key_path",
        "cert_path",
        "key_path",
        "expires",
        "token_type",
    }
)
# 活动区：泄漏扫描只盯这些目录，90-Archive 是历史归档同样纳入。
ACTIVE_SCAN_DIRS = ("20-Knowledge", "30-MOCs", "50-Sources", "90-Archive")
INDEX_JSON_NAMES = ("_index.json", "_index_summary.json")
GITIGNORE_NAME = ".gitignore"


def resolve_kb_root() -> Path:
    """按环境变量与宿主候选解析知识库根目录。

    [参数] 无。
    [返回] Path: 命中的知识库根目录；全部候选不存在时返回首个候选。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    import os

    override = os.environ.get(KB_ROOT_ENV)
    if override:
        return Path(override)
    for candidate in KB_ROOT_CANDIDATES:
        if candidate.exists():
            return candidate
    return KB_ROOT_CANDIDATES[0]


def parse_frontmatter(text: str) -> dict[str, Any]:
    """极简解析凭据 yaml 的顶层标量字段，只认 `key: value` 与行内注释剥离。

    凭据文件结构扁平，不引入第三方 yaml 依赖；`credential:` 下的嵌套段由
    collect_yaml_secret_values 单独按缩进收集，不走本函数。

    [参数] text: 文件全文。
    [返回] dict[str, Any]: 顶层标量键值。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    fields: dict[str, Any] = {}
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line or line.startswith((" ", "\t", "-")):
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and value:
            fields[key] = value
    return fields


def collect_yaml_secret_values(text: str) -> list[tuple[str, str]]:
    """按缩进收集 `credential:` 段内的键值对，作为泄漏扫描的候选值。

    [参数] text: 文件全文。
    [返回] list[tuple[str, str]]: (键名, 值) 列表；已剔除注释、空值与说明性键。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    values: list[tuple[str, str]] = []
    in_credential = False
    for raw in text.splitlines():
        stripped = raw.split("#", 1)[0].rstrip()
        if not stripped:
            continue
        indent = len(stripped) - len(stripped.lstrip(" "))
        if indent == 0:
            in_credential = stripped.startswith("credential:")
            continue
        if not in_credential or ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if not value or key in NON_SECRET_KEYS:
            continue
        if len(value) < MIN_LEAK_VALUE_LEN:
            continue
        values.append((key, value))
    return values


def collect_env_secret_values(text: str) -> list[tuple[str, str]]:
    """收集 `.env` 形态文件里的赋值项作为泄漏扫描候选值。

    [参数] text: 文件全文。
    [返回] list[tuple[str, str]]: (变量名, 值) 列表。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    values: list[tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :]
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if not value or len(value) < MIN_LEAK_VALUE_LEN:
            continue
        values.append((key, value))
    return values


def is_meta_file(name: str) -> bool:
    """判断是否为目录元文件（索引 / 模板 / 说明），元文件不参与凭据检查。

    [参数] name: 文件名。
    [返回] bool: 元文件为真。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    return name.startswith("_")


def list_credential_files(secrets_dir: Path) -> list[Path]:
    """列出目录下的凭据文件，排除元文件与子目录。

    [参数] secrets_dir: 60-Secrets 目录。
    [返回] list[Path]: 凭据文件列表，按名排序。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    if not secrets_dir.is_dir():
        return []
    files: list[Path] = []
    for item in sorted(secrets_dir.iterdir()):
        if item.is_dir() or is_meta_file(item.name):
            continue
        if item.name.lower().endswith(CREDENTIAL_SUFFIXES):
            files.append(item)
    return files


def check_filenames(files: list[Path], secrets_dir: Path) -> list[dict[str, str]]:
    """检查凭据文件名是否满足三段式命名规范。

    [参数] files: 凭据文件列表；secrets_dir: 凭据目录。
    [返回] list[dict[str, str]]: 违规项，含 path 与 reason。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    violations: list[dict[str, str]] = []
    for path in files:
        name = path.name
        if FILENAME_RE.match(name) or DISABLED_RE.match(name):
            continue
        violations.append(
            {
                "path": path.relative_to(secrets_dir).as_posix(),
                "reason": "文件名不符合三段式 <类型>--<服务>--<环境>.yaml|env",
            }
        )
    return violations


def parse_index_rows(index_path: Path) -> list[dict[str, str]]:
    """从索引表 Markdown 中解析出登记行。

    只认「索引表」章节下以 `|` 开头的行，跳过表头与分隔行；按列位置还原字段。
    行内 `文件名` 列即磁盘对齐的键。

    [参数] index_path: `_SECRETS_INDEX.md` 路径。
    [返回] list[dict[str, str]]: 每行一个字典，含 filename 与原始列。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    if not index_path.exists():
        return []
    rows: list[dict[str, str]] = []
    in_section = False
    header_seen = False
    for raw in index_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            in_section = line[3:].strip() == "索引表"
            header_seen = False
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if not header_seen:
            header_seen = True
            continue
        if all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        if len(cells) < 5:
            continue
        if not any(cells):
            continue
        rows.append(
            {
                "filename": cells[4],
                "type": cells[1],
                "service": cells[2],
                "env": cells[3],
                "status": cells[7] if len(cells) > 7 else "",
            }
        )
    return rows


def check_index_alignment(
    files: list[Path], secrets_dir: Path, index_path: Path
) -> list[dict[str, str]]:
    """检查索引表与磁盘凭据文件的双向对齐。

    双向都查：磁盘有文件但表没登记（漏登记），以及表登记了但磁盘没有（幽灵行）。

    [参数] files: 凭据文件列表；secrets_dir: 凭据目录；index_path: 索引表路径。
    [返回] list[dict[str, str]]: 违规项，含 path 与 reason。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    violations: list[dict[str, str]] = []
    rows = parse_index_rows(index_path)
    registered = [row["filename"] for row in rows if row["filename"]]
    disk_names = {path.name for path in files}

    for path in files:
        count = registered.count(path.name)
        if count == 0:
            violations.append(
                {"path": path.name, "reason": "凭据文件未在 _SECRETS_INDEX.md 登记"}
            )
        elif count > 1:
            violations.append(
                {"path": path.name, "reason": f"_SECRETS_INDEX.md 重复登记 {count} 次"}
            )

    for name in registered:
        if name and name not in disk_names:
            violations.append(
                {"path": name, "reason": "索引表登记了磁盘上不存在的凭据文件（幽灵行）"}
            )
    return violations


def check_id_consistency(files: list[Path], secrets_dir: Path) -> list[dict[str, str]]:
    """检查 yaml 凭据文件内的 `id` 字段是否等于文件名去扩展名。

    [参数] files: 凭据文件列表；secrets_dir: 凭据目录。
    [返回] list[dict[str, str]]: 违规项，含 path 与 reason。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    violations: list[dict[str, str]] = []
    for path in files:
        name = path.name
        if name.endswith(".disabled"):
            continue
        lower = name.lower()
        if not (lower.endswith(".yaml") or lower.endswith(".yml")):
            continue
        expected = name.rsplit(".", 1)[0]
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            violations.append({"path": name, "reason": f"读取失败：{exc}"})
            continue
        actual = parse_frontmatter(text).get("id", "")
        if not actual:
            violations.append({"path": name, "reason": "缺少 id 字段"})
        elif actual != expected:
            violations.append(
                {
                    "path": name,
                    "reason": f"id 字段为 {actual!r}，与文件名 {expected!r} 不一致",
                }
            )
    return violations


def collect_secret_values(files: list[Path]) -> list[tuple[str, str, str]]:
    """汇总全部凭据值，供泄漏扫描使用。

    [参数] files: 凭据文件列表。
    [返回] list[tuple[str, str, str]]: (来源文件名, 键名, 值) 列表。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    collected: list[tuple[str, str, str]] = []
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        lower = path.name.lower()
        if lower.endswith(".env"):
            pairs = collect_env_secret_values(text)
        else:
            pairs = collect_yaml_secret_values(text)
        for key, value in pairs:
            collected.append((path.name, key, value))
    return collected


def check_leaks(
    files: list[Path], kb_root: Path, secrets_dir: Path
) -> list[dict[str, str]]:
    """扫描活动区笔记与索引 JSON，确认没有凭据值被复制出去。

    [参数] files: 凭据文件列表；kb_root: 知识库根；secrets_dir: 凭据目录。
    [返回] list[dict[str, str]]: 违规项，含 path 与 reason（不含凭据值本身）。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    violations: list[dict[str, str]] = []
    secrets = collect_secret_values(files)
    if not secrets:
        return violations

    targets: list[Path] = []
    for dirname in ACTIVE_SCAN_DIRS:
        scan_root = kb_root / dirname
        if scan_root.is_dir():
            targets.extend(sorted(scan_root.rglob("*.md")))
    for json_name in INDEX_JSON_NAMES:
        candidate = kb_root / json_name
        if candidate.is_file():
            targets.append(candidate)

    for target in targets:
        try:
            text = target.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        hits = {source for source, _key, value in secrets if value in text}
        if hits:
            violations.append(
                {
                    "path": target.relative_to(kb_root).as_posix(),
                    "reason": f"出现 60-Secrets 中的凭据值（来源：{', '.join(sorted(hits))}）",
                }
            )
    return violations


def check_gitignore(kb_root: Path) -> list[dict[str, str]]:
    """知识库根存在 .git 时，确认 60-Secrets 已被 .gitignore 覆盖。

    [参数] kb_root: 知识库根。
    [返回] list[dict[str, str]]: 违规项，含 path 与 reason。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    if not (kb_root / ".git").exists():
        return []
    gitignore = kb_root / GITIGNORE_NAME
    if not gitignore.is_file():
        return [
            {"path": GITIGNORE_NAME, "reason": "知识库已初始化为 git 仓库但缺少 .gitignore"}
        ]
    text = gitignore.read_text(encoding="utf-8", errors="ignore")
    patterns = {line.strip() for line in text.splitlines()}
    covered = any(
        SECRETS_DIR_NAME in pattern
        for pattern in patterns
        if pattern and not pattern.startswith("#")
    )
    if not covered:
        return [
            {
                "path": GITIGNORE_NAME,
                "reason": f".gitignore 未包含 {SECRETS_DIR_NAME}/ 排除规则",
            }
        ]
    return []


def run_checks(kb_root: Path) -> dict[str, Any]:
    """执行五项检查并汇总结果。

    [参数] kb_root: 知识库根。
    [返回] dict[str, Any]: 含 ok、各检查项明细与违规总数的结果对象。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    secrets_dir = kb_root / SECRETS_DIR_NAME
    index_path = secrets_dir / INDEX_NAME
    files = list_credential_files(secrets_dir)

    result: dict[str, Any] = {
        "ok": True,
        "kb_root": str(kb_root),
        "secrets_dir": str(secrets_dir),
        "secrets_dir_exists": secrets_dir.is_dir(),
        "credential_count": len(files),
        "checks": {},
    }

    if not secrets_dir.is_dir():
        result["ok"] = False
        result["checks"]["secrets_dir"] = {
            "ok": False,
            "violations": [{"path": SECRETS_DIR_NAME, "reason": "凭据目录不存在"}],
        }
        return result

    filename_v = check_filenames(files, secrets_dir)
    index_v = check_index_alignment(files, secrets_dir, index_path)
    id_v = check_id_consistency(files, secrets_dir)
    leak_v = check_leaks(files, kb_root, secrets_dir)
    git_v = check_gitignore(kb_root)

    for name, violations in (
        ("filename", filename_v),
        ("index_alignment", index_v),
        ("id_consistency", id_v),
        ("leak", leak_v),
        ("gitignore", git_v),
    ):
        result["checks"][name] = {"ok": not violations, "violations": violations}
        if violations:
            result["ok"] = False

    result["violation_count"] = sum(
        len(item["violations"]) for item in result["checks"].values()
    )
    return result


def main() -> int:
    """命令行入口。

    [参数] 无（读 sys.argv）。
    [返回] int: 退出码，0 为 PASS，1 为 FAIL。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    parser = argparse.ArgumentParser(description="校验知识库 60-Secrets 凭据目录")
    parser.add_argument("--root", default="", help="知识库根目录，默认按宿主候选解析")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args()

    kb_root = Path(args.root) if args.root else resolve_kb_root()
    result = run_checks(kb_root)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"SECRETS: {status}")
        print(f"根目录: {result['kb_root']}")
        print(f"凭据文件数: {result['credential_count']}")
        for name, detail in result["checks"].items():
            mark = "OK" if detail["ok"] else "BAD"
            print(f"- [{mark}] {name}")
            for violation in detail["violations"]:
                print(f"    {violation['path']}: {violation['reason']}")
        if not result["ok"]:
            print(f"违规总数: {result.get('violation_count', 0)}")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
