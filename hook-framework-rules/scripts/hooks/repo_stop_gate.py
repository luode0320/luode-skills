"""仓库级 Stop 门禁包装脚本：把两条只读检查接入会话结束时的门禁。

本脚本只作为宿主与既有检查脚本之间的适配层：读取宿主编排上下文、从当前工作目录解析被检仓库根、
在有改动时以只读参数调用对应检查脚本，并把结论映射为宿主可识别的退出码。
标准输出恒为空，阻断原因与告警只写标准错误，且总长度受上限约束。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]

CHECK_SCRIPTS: Dict[str, Tuple[str, int, str]] = {
    "code-rules": (
        "git-collaboration-rules/scripts/code_rules_gate.py",
        5,
        "[code-rules-gate] 失败子门禁：",
    ),
    "test-pollution": (
        "test-strategy-rules/scripts/scan_test_pollution.py",
        7,
        "POLLUTION: FAIL",
    ),
}

GATE_DIFF_ARG = "--diff-only"

GATE_SUMMARY_ARG = "--summary"

# 合并检查项的根归属：目标根表示子检查的 --root 语义是被检仓库；规则根表示子检查的 --root 语义是规则资产仓库；
# 拆分根表示同一 --root 承担两种语义，需要同时把规则资产根单独透传，避免业务仓库里找不到规则目录与来源映射。
ROOT_KIND_TARGET = "target"

ROOT_KIND_RULES = "rules"

ROOT_KIND_SPLIT = "split"

RULES_ROOT_ARG = "--rules-root"

# 合并检查：同一处理器内按改动范围顺序执行九项只读检查，共用一次改动状态读取。
# 每项为（检查名, 脚本相对路径, 内部超时秒数, 阻断标记, 附加参数元组, 范围判定, 是否透传根, 根归属）。
# 范围判定接收改动路径列表，返回 False 时跳过该项，避免与本次改动无关的检查消耗预算。
# 九项内部超时合计 6.5 秒，比 hook 声明的 10 秒 Stop 预算少 3.5 秒，留足改动状态读取与进程启动余量。
# 单项分配按实测耗时留出余量：test-pollution 与 markdown-links 改为剪枝遍历后实测分别约 0.32 秒与
# 0.84 秒，对应预算收到 0.5 秒与 1.5 秒；frontend-static 要跑完 11 个子脚本，实测约 1.4 到 1.6 秒，
# 原 0.4 秒必然超时，故扩到 1.8 秒，其余各项沿用原分配。
CLOSEOUT_CHECKS: Tuple[Tuple[str, str, float, str, Tuple[str, ...], str, bool, str], ...] = (
    (
        "code-rules",
        "git-collaboration-rules/scripts/code_rules_gate.py",
        1.3,
        "[code-rules-gate] 失败子门禁：",
        (GATE_DIFF_ARG,),
        "touches_code",
        True,
        ROOT_KIND_TARGET,
    ),
    (
        "test-pollution",
        "test-strategy-rules/scripts/scan_test_pollution.py",
        0.5,
        "POLLUTION: FAIL",
        (GATE_DIFF_ARG,),
        "touches_code",
        True,
        ROOT_KIND_TARGET,
    ),
    (
        "skill-corpus",
        "skill-governance-rules/scripts/scan_skill_corpus.py",
        0.25,
        "[FAIL]",
        (GATE_SUMMARY_ARG,),
        "touches_skill_entry",
        True,
        ROOT_KIND_RULES,
    ),
    (
        "description-audit",
        "code-change-finalization-gate-rules/scripts/description_audit.py",
        0.25,
        "[audit] gaps=",
        (),
        "touches_skill_entry",
        True,
        ROOT_KIND_RULES,
    ),
    (
        "pua-consistency",
        "pua/scripts/validate-consistency.py",
        0.3,
        "PUA_CONSISTENCY: FAIL",
        (GATE_SUMMARY_ARG,),
        "touches_pua",
        True,
        ROOT_KIND_RULES,
    ),
    (
        "owner-router",
        "code-style-consistency-rules/scripts/static_owner_router.py",
        0.4,
        "来源映射校验失败",
        ("--changed-from-git",),
        "touches_code_or_markdown",
        True,
        ROOT_KIND_SPLIT,
    ),
    (
        "punctuation",
        "delivery-rules/scripts/check_punctuation.py",
        0.7,
        "PUNCTUATION: FAIL",
        (GATE_DIFF_ARG, GATE_SUMMARY_ARG),
        "touches_markdown",
        True,
        ROOT_KIND_TARGET,
    ),
    (
        "frontend-static",
        "frontend-design/scripts/run_static_checks.py",
        1.8,
        "FRONTEND_STATIC: FAIL",
        (),
        "always_applies",
        True,
        ROOT_KIND_TARGET,
    ),
    (
        "markdown-links",
        "test/shared/markdown_link_integrity_test.py",
        1.5,
        "FAILED (",
        (),
        "touches_markdown",
        False,
        ROOT_KIND_TARGET,
    ),
)

# 合并检查名：一个处理器覆盖收口期全部只读门禁，占用一次 Stop 事件预算。
CLOSEOUT_CHECK_NAME = "repo-closeout"

GIT_STATUS_TIMEOUT_SECONDS = 3

MAX_STDERR_BYTES = 1600

MAX_CHILD_OUTPUT_BYTES = 1400

EXIT_ALLOW = 0

EXIT_WARN = 1

EXIT_BLOCK = 2

# 合并检查的退出码 1 与 2 都是检查结论失败：owner-router 按路由器契约用 2 报来源映射失败，
# frontend-static 用 2 报组件根或 git 读取失败，因此两项都要参与阻断判定。
CLOSEOUT_BLOCKING_CODES = (EXIT_WARN, EXIT_BLOCK)

GIT_EXECUTABLE = "git"

GIT_STATUS_ARGS: Tuple[str, ...] = ("status", "--porcelain", "--untracked-files=normal")

# 代码规则类子检查只看这些后缀的源码文件；口径取自 check_hardcode_constants 与 scan_test_pollution。
CODE_SUFFIXES: Tuple[str, ...] = (".py", ".go", ".js", ".ts", ".tsx", ".jsx", ".vue", ".java")

# 编码相关配置文件会命中 owner-router 的 windows-encoding-rules 路由。
ENCODING_FILE_NAMES: Tuple[str, ...] = (".gitattributes", ".editorconfig")

MARKDOWN_SUFFIX = ".md"

PUA_PREFIX = "pua/"

SKILL_ENTRY_NAME = "SKILL.md"

# 测试资产与文档目录不参与代码规则扫描，与 scan_scope / scan_test_pollution 的跳过口径一致。
CODE_SCAN_EXCLUDED_DIRS: Tuple[str, ...] = ("test", "doc", "node_modules", "vendor", ".venv", "dist", "build")

PYTHON_FLAG_NO_BYTECODE = "-B"

GATE_ROOT_ARG = "--root"

CHECK_FLAG = "--check"

ENCODING_UTF8 = "utf-8"

CHILD_ENV_UTF8_MODE = "PYTHONUTF8"

CHILD_ENV_IO_ENCODING = "PYTHONIOENCODING"

CHILD_ENV_NO_BYTECODE = "PYTHONDONTWRITEBYTECODE"

CHILD_ENV_ENABLED = "1"

STOP_ACTIVE_KEY = "stop_hook_active"

CWD_KEY = "cwd"

MSG_STDIN_INVALID = "[repo-stop-gate] 无法解析输入上下文，已跳过检查"

MSG_CWD_INVALID = "[repo-stop-gate] 无法解析工作目录上下文，已跳过检查"

MSG_GIT_FAILED = "[repo-stop-gate] 无法读取仓库改动状态，请人工复核"

MSG_ARGS_INVALID = "[repo-stop-gate] 参数不合法，检查未能完成，请人工复核"

MSG_BLOCK_HEAD = "[repo-stop-gate] {check} 检查发现阻断项，请修复后重新结束回复"

MSG_WARN = "[repo-stop-gate] {check} 检查未能完成，请人工复核"

MSG_TRUNCATED = "（输出已截断）"


def parse_check(argv: List[str]) -> str:
    """解析命令行里的检查名。

    [参数] argv: 命令行参数列表，不含解释器与脚本名。
    [返回] str：合法检查名，参数不合法时返回空字符串。
    最近修改时间：2026-12-17 02:20:00；新增合并检查名，参数只接受一种形态。
    """
    # 1. 只接受「--check 检查名」两段形态，其余组合一律判为参数不合法。
    if len(argv) != 2 or argv[0] != CHECK_FLAG:
        return ""
    name = argv[1]
    if name == CLOSEOUT_CHECK_NAME:
        return CLOSEOUT_CHECK_NAME
    return name if name in CHECK_SCRIPTS else ""


def read_stdin_context(stream: Any) -> Optional[Dict[str, Any]]:
    """读取并解析宿主传入的上下文。

    [参数] stream: 标准输入流，二进制或文本均可。
    [返回] dict 或 None：解析成功且顶层为对象时返回该对象，否则返回 None。
    最近修改时间：2026-12-15 23:45:00；新增上下文解析，异常一律收敛为 None。
    """
    # 1. 读取全量文本后解析 JSON，解析失败或顶层不是对象都视为无上下文。
    try:
        raw = stream.read()
    except (OSError, ValueError):
        return None
    if isinstance(raw, bytes):
        text = raw.decode(ENCODING_UTF8, "ignore")
    else:
        text = str(raw)
    try:
        payload = json.loads(text)
    except ValueError:
        return None
    if not isinstance(payload, dict):
        return None
    return payload


def resolve_cwd(payload: Dict[str, Any]) -> Optional[Path]:
    """从上下文里解析工作目录。

    [参数] payload: 宿主传入的上下文对象。
    [返回] Path 或 None：解析成功返回绝对路径，缺失或非法返回 None。
    最近修改时间：2026-12-15 23:45:00；新增工作目录解析，只接受非空字符串。
    """
    # 1. 目录字段必须是可解析的非空字符串，其余类型直接判为解析失败。
    value = payload.get(CWD_KEY)
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return Path(value).resolve()
    except (OSError, ValueError):
        return None


def resolve_work_root(cwd: Path) -> Optional[Path]:
    """解析本次门禁要检查的仓库根目录。

    [参数] cwd: 宿主传入并已解析的工作目录。
    [返回] Path 或 None：cwd 位于规则仓库内时返回该仓库根；否则向上回溯到最近的带 .git 的目录并返回；找不到返回 None。
    最近修改时间：2026-12-20 16:30:00；业务项目子目录也能回溯到项目根，避免只认仓库根目录本身。
    """
    # 1. 规则仓库自身及其子目录统一回落到规则仓库根，保持自检口径不变。
    if cwd == REPO_ROOT or cwd.is_relative_to(REPO_ROOT):
        return REPO_ROOT
    # 2. 业务项目场景：从宿主工作目录向上找最近的 git 仓库根，子目录同样能定位到项目根。
    for candidate in (cwd, *cwd.parents):
        if (candidate / GIT_DIR_NAME).exists():
            return candidate
    return None


def parse_status_paths(text: str, work_root: Path = REPO_ROOT) -> List[str]:
    """把 porcelain 状态输出解析为仓库相对路径列表。

    [参数] text: git status --porcelain 的标准输出文本；work_root: 被检仓库根目录，用于展开未跟踪目录。
    [返回] List[str]：去重后的相对路径列表；重命名取箭头后的新路径，未跟踪目录展开为目录内实际文件。
    最近修改时间：2026-12-20 15:40:00；未跟踪目录展开改为按被检仓库根解析，支持业务项目仓库。
    """
    # 1. 逐行取状态位之后的路径，重命名取箭头后的新路径并去掉引号转义。
    paths: List[str] = []
    for raw in text.splitlines():
        if len(raw) < 4:
            continue
        entry = raw[3:]
        if " -> " in entry:
            entry = entry.rsplit(" -> ", 1)[1]
        if entry.startswith('"') and entry.endswith('"'):
            entry = entry[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        entry = entry.strip()
        if not entry:
            continue
        # 2. 未跟踪目录在 normal 模式下只给目录名，展开成实际文件，避免按目录名误判后缀。
        if entry.endswith("/"):
            directory = work_root / entry.rstrip("/")
            if directory.is_dir():
                for item in sorted(directory.rglob("*")):
                    if item.is_file():
                        relative = item.relative_to(work_root).as_posix()
                        if relative not in paths:
                            paths.append(relative)
            continue
        if entry not in paths:
            paths.append(entry)
    return paths


def changed_paths(work_root: Path = REPO_ROOT) -> Optional[List[str]]:
    """读取仓库改动路径。

    [参数] work_root: 被检仓库根目录，缺省为规则仓库根。
    [返回] List[str] 或 None：改动路径列表，无改动为空列表，读取失败为 None。
    最近修改时间：2026-12-20 15:40:00；改为按被检仓库根读取改动清单，支持业务项目仓库。
    """
    # 1. 以被检仓库根为工作目录读取改动清单，失败或超时都不当作「无改动」。
    try:
        completed = subprocess.run(
            [GIT_EXECUTABLE, *GIT_STATUS_ARGS],
            cwd=str(work_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_STATUS_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    return parse_status_paths(completed.stdout.decode(ENCODING_UTF8, "ignore"), work_root)


def _is_code_scan_candidate(path: str) -> bool:
    """判断单个改动路径是否属于代码规则扫描候选。

    [参数] path: 仓库相对路径。
    [返回] bool：后缀属于源码集合且不在跳过目录、或为编码配置文件时为 True。
    最近修改时间：2026-12-20 01:30:00；新增代码规则候选判定。
    """
    # 1. 先排除测试资产与文档依赖目录，与扫描器自身跳过口径一致。
    parts = path.split("/")
    if any(part in CODE_SCAN_EXCLUDED_DIRS for part in parts[:-1]):
        return False
    name = parts[-1]
    if name in ENCODING_FILE_NAMES:
        return True
    return any(name.endswith(suffix) for suffix in CODE_SUFFIXES)


def touches_code(paths: List[str]) -> bool:
    """判断改动是否触及代码规则类子检查的扫描范围。

    [参数] paths: 改动路径列表。
    [返回] bool：任一改动属于代码规则候选时为 True。
    最近修改时间：2026-12-20 01:30:00；新增代码范围判定。
    """
    # 1. 逐个路径判定，命中即短路。
    return any(_is_code_scan_candidate(path) for path in paths)


def touches_markdown(paths: List[str]) -> bool:
    """判断改动是否触及 Markdown 文件。

    [参数] paths: 改动路径列表。
    [返回] bool：任一改动以 .md 结尾时为 True。
    最近修改时间：2026-12-20 01:30:00；新增标点检查范围判定。
    """
    # 1. 只按后缀判定，与 check_punctuation 的 MARKDOWN_SUFFIX 一致。
    return any(path.endswith(MARKDOWN_SUFFIX) for path in paths)


def touches_code_or_markdown(paths: List[str]) -> bool:
    """判断改动是否触及风格路由器的来源范围。

    [参数] paths: 改动路径列表。
    [返回] bool：任一改动属于代码候选或 Markdown 时为 True。
    最近修改时间：2026-12-20 01:30:00；新增路由范围判定，宁可多跑一次也不错跳。
    """
    # 1. 路由对源码后缀、编码配置与规则 Markdown 均有命中路径，两类取并集。
    return touches_code(paths) or touches_markdown(paths)


def touches_skill_entry(paths: List[str]) -> bool:
    """判断改动是否触及仓库根单层 skill 入口文件。

    [参数] paths: 改动路径列表。
    [返回] bool：存在形如 `<目录>/SKILL.md` 的改动时为 True。
    最近修改时间：2026-12-20 01:30:00；新增 skill 语料与描述审计范围判定。
    """
    # 1. 两项子检查都按 root.glob("*/SKILL.md") 扫描，只认仓库根下一层目录的入口文件。
    for path in paths:
        parts = path.split("/")
        if len(parts) == 2 and parts[1] == SKILL_ENTRY_NAME:
            return True
    return False


def touches_pua(paths: List[str]) -> bool:
    """判断改动是否触及 pua 目录。

    [参数] paths: 改动路径列表。
    [返回] bool：任一改动位于 pua/ 前缀下时为 True。
    最近修改时间：2026-12-20 01:30:00；新增 pua 一致性范围判定。
    """
    # 1. validate-consistency 的扫描根固定在 pua 目录，只认该前缀。
    return any(path.startswith(PUA_PREFIX) for path in paths)


def always_applies(paths: List[str]) -> bool:
    """恒定适用的范围判定，用于自带变更门控的子检查。

    [参数] paths: 改动路径列表，本函数不使用。
    [返回] bool：恒为 True。
    最近修改时间：2026-12-20 01:30:00；新增恒定范围判定。
    """
    # 1. frontend-static 自带 SKIP 门控，门禁层不重复判断。
    return True


# 被检仓库的 git 目录名，用于判定宿主工作目录自身是否为独立仓库根。
GIT_DIR_NAME = ".git"

# 范围谓词注册表：CLOSEOUT_CHECKS 元组用谓词名引用，运行时再解析，避免定义顺序耦合。
SCOPE_PREDICATES: Dict[str, Callable[[List[str]], bool]] = {
    "touches_code": touches_code,
    "touches_markdown": touches_markdown,
    "touches_code_or_markdown": touches_code_or_markdown,
    "touches_skill_entry": touches_skill_entry,
    "touches_pua": touches_pua,
    "always_applies": always_applies,
}


def run_check_script(
    relative: str,
    internal_timeout: float,
    extra_args: Tuple[str, ...],
    pass_root: bool = True,
    work_root: Path = REPO_ROOT,
    root_kind: str = ROOT_KIND_TARGET,
) -> Tuple[Optional[int], str]:
    """以只读参数运行单个检查脚本。

    [参数] relative: 检查脚本相对规则仓库根的路径；internal_timeout: 子进程超时秒数；
    extra_args: 透传给检查脚本的附加参数元组；pass_root: 是否透传被检仓库根；work_root: 被检仓库根目录；
    root_kind: 根归属，规则根时 --root 传规则资产根，拆分根时额外把规则资产根透传给 --rules-root。
    [返回] 元组：退出码在超时或启动失败时为 None，第二项为合并输出文本。
    最近修改时间：2026-12-20 17:55:00；按检查的根语义分别传被检仓库根、规则资产根或两者。
    """
    # 1. 脚本路径取规则仓库，子进程环境固定 UTF-8 且不写字节码。
    script = REPO_ROOT / relative
    environment = os.environ.copy()
    environment[CHILD_ENV_UTF8_MODE] = CHILD_ENV_ENABLED
    environment[CHILD_ENV_IO_ENCODING] = ENCODING_UTF8
    environment[CHILD_ENV_NO_BYTECODE] = CHILD_ENV_ENABLED
    # 2. 仅对支持 `--root` 的检查透传根参数：规则语义的检查传规则资产根，
    #    被检语义的检查传被检仓库根，拆分根检查两者都传；unittest 脚本不接受该参数，直接按脚本路径运行。
    root_args: Tuple[str, ...] = ()
    if pass_root:
        if root_kind == ROOT_KIND_RULES:
            root_args = (GATE_ROOT_ARG, str(REPO_ROOT))
        elif root_kind == ROOT_KIND_SPLIT:
            root_args = (GATE_ROOT_ARG, str(work_root), RULES_ROOT_ARG, str(REPO_ROOT))
        else:
            root_args = (GATE_ROOT_ARG, str(work_root))
    try:
        completed = subprocess.run(
            [
                sys.executable,
                PYTHON_FLAG_NO_BYTECODE,
                str(script),
                *root_args,
                *extra_args,
            ],
            cwd=str(work_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=internal_timeout,
            env=environment,
        )
    except subprocess.TimeoutExpired:
        return None, ""
    except OSError:
        return None, ""
    return completed.returncode, completed.stdout.decode(ENCODING_UTF8, "ignore")


def run_gate(
    check: str,
    paths: List[str],
    work_root: Path = REPO_ROOT,
) -> Tuple[Optional[int], str, bool]:
    """以只读参数运行指定检查。

    [参数] check: 已校验的检查名；paths: 本轮改动路径列表，用于按范围跳过无关子检查；
    work_root: 被检仓库根目录，由宿主工作目录解析得到。
    [返回] 三元组：退出码在超时或启动失败时为 None，第二项为合并输出文本，第三项为是否判定为阻断。
    最近修改时间：2026-12-20 15:40:00；把被检仓库根透传给子检查，不再固定规则仓库。
    """
    # 1. 合并检查按范围顺序跑各项，遇到阻断项即返回，避免后续检查继续消耗预算。
    if check == CLOSEOUT_CHECK_NAME:
        for _name, relative, internal_timeout, marker, extra_args, predicate, pass_root, root_kind in CLOSEOUT_CHECKS:
            if not SCOPE_PREDICATES[predicate](paths):
                continue
            code, output_text = run_check_script(relative, internal_timeout, extra_args, pass_root, work_root, root_kind)
            if code is None:
                return None, "", False
            if code == EXIT_ALLOW:
                continue
            return code, output_text, code in CLOSEOUT_BLOCKING_CODES and marker in output_text
        return EXIT_ALLOW, "", False
    relative, internal_timeout, marker = CHECK_SCRIPTS[check]
    code, output_text = run_check_script(relative, internal_timeout, (GATE_DIFF_ARG,), work_root=work_root)
    blocked = code == EXIT_WARN and marker in output_text
    return code, output_text, blocked


def build_excerpt(output_text: str) -> Tuple[str, bool]:
    """把子进程输出裁剪为可回传的摘要。

    [参数] output_text: 子进程合并输出文本。
    [返回] 元组：第一项为裁剪后的文本，第二项表示是否发生截断。
    最近修改时间：2026-12-15 23:45:00；新增摘要裁剪，按 UTF-8 字节计长。
    """
    # 1. 按字节上限裁剪后重新解码，丢弃被截断的半个多字节字符。
    data = output_text.encode(ENCODING_UTF8)
    if len(data) <= MAX_CHILD_OUTPUT_BYTES:
        return output_text, False
    return data[:MAX_CHILD_OUTPUT_BYTES].decode(ENCODING_UTF8, "ignore"), True


def emit_block(check: str, output_text: str) -> int:
    """输出阻断原因并返回阻断退出码。

    [参数] check: 检查名；output_text: 子进程合并输出文本。
    [返回] int：阻断退出码。
    最近修改时间：2026-12-15 23:45:00；新增阻断输出，写标准错误前统一裁剪。
    """
    # 1. 首行是固定阻断文案，其后是截断后的检查摘要，总长不超过上限。
    excerpt, truncated = build_excerpt(output_text)
    lines = [MSG_BLOCK_HEAD.format(check=check), excerpt]
    if truncated:
        lines.append(MSG_TRUNCATED)
    text = "\n".join(lines)
    data = text.encode(ENCODING_UTF8)[:MAX_STDERR_BYTES]
    sys.stderr.buffer.write(data.decode(ENCODING_UTF8, "ignore").encode(ENCODING_UTF8))
    sys.stderr.buffer.flush()
    return EXIT_BLOCK


def emit_warning(message: str) -> int:
    """输出单行告警并返回告警退出码。

    [参数] message: 固定告警文案，不含任何上下文原文。
    [返回] int：告警退出码。
    最近修改时间：2026-12-15 23:45:00；新增告警输出，只写固定文案单行。
    """
    # 1. 告警只输出给定固定文案，不拼接标准输入内容与异常原文。
    data = (message + "\n").encode(ENCODING_UTF8)[:MAX_STDERR_BYTES]
    sys.stderr.buffer.write(data.decode(ENCODING_UTF8, "ignore").encode(ENCODING_UTF8))
    sys.stderr.buffer.flush()
    return EXIT_WARN


def main(argv: Optional[List[str]] = None) -> int:
    """执行八步判断并返回宿主退出码。

    [参数] argv: 命令行参数列表，缺省取进程实际参数。
    [返回] int：0 放行或跳过，1 非阻断告警，2 阻断。
    最近修改时间：2026-12-19 22:40:00；合并检查的阻断判定同时识别退出码 1 与 2。
    """
    # 1. 参数不合法时直接告警，无法确定要运行哪条检查。
    arguments = list(sys.argv[1:] if argv is None else argv)
    check = parse_check(arguments)
    if not check:
        return emit_warning(MSG_ARGS_INVALID)
    # 2. 读取宿主上下文；无法解析时告警而不是阻断，避免误伤会话。
    stream = getattr(sys.stdin, "buffer", sys.stdin)
    payload = read_stdin_context(stream)
    if payload is None:
        return emit_warning(MSG_STDIN_INVALID)
    # 3. 续跑状态为真时静默放行，避免阻断后形成循环。
    if payload.get(STOP_ACTIVE_KEY) is True:
        return EXIT_ALLOW
    # 4. 归属守卫在读取改动状态与启动子进程之前完成。
    cwd = resolve_cwd(payload)
    if cwd is None:
        return emit_warning(MSG_CWD_INVALID)
    work_root = resolve_work_root(cwd)
    if work_root is None:
        return EXIT_ALLOW
    # 5. 工作树干净时跳过检查，不为无关改动付出子进程成本。
    paths = changed_paths(work_root)
    if paths is None:
        return emit_warning(MSG_GIT_FAILED)
    if not paths:
        return EXIT_ALLOW
    # 6. 运行检查脚本，合并检查按改动范围跳过无关子检查，退出码 1 或 2 且含阻断标记即判阻断。
    code, output_text, blocked = run_gate(check, paths, work_root)
    if code == EXIT_ALLOW:
        return EXIT_ALLOW
    if blocked:
        return emit_block(check, output_text)
    # 7. 其余情形一律告警，交给人工复核。
    return emit_warning(MSG_WARN.format(check=check))


if __name__ == "__main__":
    raise SystemExit(main())
