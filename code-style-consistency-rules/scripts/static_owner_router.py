"""共享静态 Owner 路由与风格回归检查流水线。

本模块只根据变更路径和已确认的语义信号计算规则 Owner，不执行规则内容，
也不判断业务正确性。风格回归和持续代码质量监督可以复用同一份路由结果。

风格回归的检查步骤由 `route_review_pipeline()` 从「已加载的来源映射」推导：
来源映射必须真实加载并通过一致性断言（禁止重复 Owner、禁止 v1 对象形态、
Owner 集合必须与 `OWNER_NAMES` 完全一致、声明路径必须存在），
流水线不得引用未登记的 Owner，也不得让任何已登记 Owner 失去检查落点。
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
from typing import Iterable


# 扫描计数行文案：空转也必须输出，避免「没检查」被读成「已通过」。
# 文本模式与 JSON 模式共用同一份文案，重复出现即违反业务字面量复用红线。
SCAN_COUNT_TEMPLATE = "STYLE: PASS（扫描 {count} 个文件）"
ERROR_REPORT_TEMPLATE = "来源映射校验失败：{detail}"
GIT_STATUS_ERROR_TEMPLATE = "读取 git 变更失败：{detail}"
GIT_EXECUTABLE = "git"
GIT_STATUS_ARGS = ("-c", "core.quotepath=false", "status", "--porcelain", "--untracked-files=all")
GIT_STATUS_TIMEOUT_SECONDS = 3


OWNER_NAMES = {
    "backend-rules",
    "code-conventions-rules",
    "code-style-consistency-rules",
    "frontend-rules",
    "package-structure-rules",
    "testing-rules",
    "windows-encoding-rules",
}

BASE_OWNER_NAMES = (
    "code-conventions-rules",
    "code-style-consistency-rules",
)

FRONTEND_SUFFIXES = (".vue", ".ts", ".tsx", ".js", ".jsx")
REACT_SUFFIXES = (".tsx", ".jsx")
TEST_FILE_PATTERN = re.compile(
    r"(?:^|[/_.-])(?:test|spec|fixture|mock|stub)s?(?:[/_.-]|$)"
    r"|(?:_test|_mock|_stub)\.[a-z0-9]+$|\.(?:test|spec)\.[a-z0-9]+$"
)
WINDOWS_SCRIPT_SUFFIXES = (".ps1", ".bat", ".cmd")
ENCODING_FILES = {".gitattributes", ".editorconfig"}
ENCODING_SIGNALS = {
    "windows-encoding",
    "chinese-text",
    "encoding",
    "bom",
    "eol",
    "mojibake",
    "redirect",
    "charset",
}
COMPONENT_SIGNALS = {
    "component",
    "components",
    "props",
    "emits",
    "events",
    "state",
    "effect",
    "watch",
    "computed",
    "composable",
    "hook",
    "lifecycle",
}
VISUAL_SIGNALS = {
    "frontend-visual",
    "ui",
    "css",
    "style",
    "styles",
    "layout",
    "aria",
    "responsive",
    "a11y",
    "class",
    "classname",
    "color",
}
REACT_SIGNALS = {
    "react",
    "nextjs",
    "next",
    "rsc",
    "hydration",
    "bundle",
    "react-performance",
}
VUE_ROUTER_SIGNALS = {
    "vue-router",
    "route",
    "routes",
    "router",
    "routers",
    "navigation-guard",
    "beforerouteenter",
    "onbeforerouteupdate",
}


def route_owners(changed_files: Iterable[str], signals: Iterable[str] = ()) -> list[str]:
    """按路径和已确认信号返回允许 Owner 的稳定顺序。

    [参数] changed_files：本次变更的仓库相对路径；signals：已确认语义信号
    [返回] 去重后的 Owner 名称列表；空变更返回空列表
    最近修改时间：2026-12-18 15:05:00；统一风格回归与持续监控的静态 Owner 路由。
    """

    # 1. 规范化输入并为路径、语义信号建立稳定的查找集合。
    files = [str(item) for item in changed_files]
    if not files:
        return []
    normalized_files = [item.replace("\\", "/").lower() for item in files]
    signal_set = {str(item).strip().lower() for item in signals if str(item).strip()}
    result = list(BASE_OWNER_NAMES)
    path_parts = [{part for part in item.split("/") if part} for item in normalized_files]
    path_tokens = [set(re.findall(r"[a-z0-9]+", item)) for item in normalized_files]

    def has_path_term(*terms: str) -> bool:
        """判断完整路径段或文件名 token 是否命中给定术语。

        [参数] terms：待比较的受控路径术语。
        [返回] 是否存在至少一个命中术语。
        最近修改时间：2026-08-01 00:00:00；补齐共享路由局部判定函数的注释元信息。
        """

        # 1. 只对完整路径段和 token 比较，避免任意子串误命中。
        expected = set(terms)
        return any(
            expected.intersection(parts) or expected.intersection(tokens)
            for parts, tokens in zip(path_parts, path_tokens)
        )

    def has_file_suffix(*suffixes: str) -> bool:
        """判断变更集中是否存在给定后缀的文件。

        [参数] suffixes：允许匹配的文件后缀。
        [返回] 是否存在后缀匹配的文件。
        最近修改时间：2026-08-01 00:00:00；补齐共享路由局部判定函数的注释元信息。
        """

        # 1. 使用标准库元组后缀匹配，保持与路径路由规则一致。
        return any(item.endswith(suffixes) for item in normalized_files)

    def has_same_file_term_and_suffix(terms: set[str], suffixes: tuple[str, ...]) -> bool:
        """判断同一文件是否同时满足术语与后缀条件。

        [参数] terms：受控路径术语；suffixes：允许匹配的文件后缀。
        [返回] 是否存在同时命中两类条件的文件。
        最近修改时间：2026-08-01 00:00:00；补齐共享路由局部判定函数的注释元信息。
        """

        # 1. 限制为同一文件的交集，避免跨文件组合造成过度路由。
        return any(
            item.endswith(suffixes) and terms.intersection(parts.union(tokens))
            for item, parts, tokens in zip(normalized_files, path_parts, path_tokens)
        )

    def add(*owners: str) -> None:
        """按声明顺序追加尚未出现的 Owner。

        [参数] owners：待追加的 Owner 名称。
        [返回] 无。
        最近修改时间：2026-08-01 00:00:00；补齐共享路由局部判定函数的注释元信息。
        """

        # 1. 保留首次出现顺序并阻止同一 Owner 重复进入结果。
        for owner in owners:
            if owner not in result:
                result.append(owner)

    if has_path_term("api", "controller", "controllers", "handler", "handlers", "openapi", "swagger") or signal_set.intersection(
        {"http-api", "api-endpoint", "api-request", "api-response", "api-swagger"}
    ):
        add("backend-rules")
    if has_path_term("migration", "migrations", "schema", "schemas") or signal_set.intersection({"database-schema", "schema"}):
        add("backend-rules")
    if has_file_suffix(".sql") or has_path_term("repository", "repositories", "repo", "dao", "mapper", "query", "queries") or signal_set.intersection(
        {"database-query", "sql", "transaction", "lock"}
    ):
        add("backend-rules")
    if has_path_term("exception", "exceptions", "error", "errors") or signal_set.intersection({"error-handling", "retry"}):
        add("backend-rules")
    if has_path_term("logger", "logging", "tracing") or signal_set.intersection({"logging", "trace", "span"}):
        add("backend-rules")
    if has_path_term("timezone", "scheduler", "cron") or signal_set.intersection({"time", "date", "time-window", "schedule"}):
        add("backend-rules")
    if has_path_term("package", "module") or any(item.endswith("/main.go") or item == "main.go" for item in normalized_files) or "package-structure" in signal_set:
        add("package-structure-rules")
    if has_path_term("util", "utils", "common", "shared") or "common-util" in signal_set:
        add("code-conventions-rules")
    if has_path_term("service", "services", "controller", "controllers", "router", "routers", "handler", "handlers", "migrate", "migration") or signal_set.intersection({"backend", "backend-service"}):
        add("backend-rules")

    vue_file = has_file_suffix(".vue")
    frontend_code_file = has_file_suffix(*FRONTEND_SUFFIXES)
    if vue_file or "vue" in signal_set:
        add("frontend-rules")
    if signal_set.intersection(COMPONENT_SIGNALS) or has_same_file_term_and_suffix({"component", "components"}, FRONTEND_SUFFIXES):
        add("frontend-rules")
    if signal_set.intersection(VISUAL_SIGNALS) or has_file_suffix(".css", ".scss", ".less", ".html") or has_same_file_term_and_suffix({"style", "styles", "theme", "themes", "layout"}, FRONTEND_SUFFIXES):
        add("frontend-rules")
    if signal_set.intersection(VUE_ROUTER_SIGNALS) or has_same_file_term_and_suffix({"router", "routers", "route", "routes"}, FRONTEND_SUFFIXES):
        if vue_file or frontend_code_file or "vue" in signal_set or "vue-router" in signal_set:
            add("frontend-rules")
    react_file = has_file_suffix(*REACT_SUFFIXES)
    if react_file or signal_set.intersection(REACT_SIGNALS):
        add("frontend-rules")
    if any(TEST_FILE_PATTERN.search(item) for item in normalized_files) or signal_set.intersection({"test-program", "fixture", "mock", "stub"}):
        add("testing-rules")
    if has_file_suffix(*WINDOWS_SCRIPT_SUFFIXES) or any(Path(item).name in ENCODING_FILES for item in normalized_files) or signal_set.intersection(ENCODING_SIGNALS):
        add("windows-encoding-rules")
    return result


def owner_source_map_path(repository_root: str | Path) -> Path:
    """返回共享 Owner 静态来源映射的仓库绝对路径。

    [参数] repository_root：待解析来源映射的仓库根目录。
    [返回] 静态 Owner 来源映射的绝对路径。
    最近修改时间：2026-08-01 00:00:00；暴露共享路由唯一的来源映射入口。
    """

    # 1. 统一由风格 Owner 解析来源映射的绝对路径。
    return Path(repository_root).expanduser().resolve() / "code-style-consistency-rules" / "references" / "static-owner-source-map.json"


SOURCE_MAP_VERSION = 2
OWNER_KEY_PATTERN = re.compile(r'"owner":\s*"([a-z0-9-]+)"')
SITE_KEY_PATTERN = re.compile(r'"source_paths":\s*\[')

# 规则来源只收 Markdown：非 Markdown 的脚本与配置由各自的登记位点单独负责。
RULE_REFERENCE_SUFFIX = ".md"

# 非规则资产名单：溯源登记、吸收映射与仓库治理文件不承载判定口径，
# 因此不要求登记进来源映射，也不参与风格回归的检查来源投影。
NON_RULE_FILE_NAMES = frozenset(
    {
        "readme.md",
        "license.md",
        "license",
        "sync.md",
        "agents.md",
        "claude.md",
        "changelog.md",
        "source-notes.md",
        "workbuddy-absorption-map.md",
    }
)
NON_RULE_FILE_PATTERN = re.compile(r"^case-[a-z0-9-]+-absorption\.md$")
NON_RULE_DIR_NAMES = frozenset(
    {"templates", "data", "assets", "scripts", "__pycache__", ".workbuddy"}
)


class OwnerSourceMapError(RuntimeError):
    """来源映射结构失真或违反加载契约。

    最近修改时间：2026-09-11 00:00:00；新增来源映射加载失败的统一异常。
    """


def _read_source_map_text(repository_root: str | Path) -> str:
    """读取来源映射原文，缺失即失败关闭。

    [参数] repository_root：仓库根目录。
    [返回] 来源映射的 UTF-8 原文。
    最近修改时间：2026-09-11 00:00:00；为文本层对账提供原文入口。
    """

    # 1. 读取失败必须显式抛出，不能退回空映射造成静默漏检。
    path = owner_source_map_path(repository_root)
    if not path.is_file():
        raise OwnerSourceMapError(f"来源映射不存在：{path}")
    return path.read_text(encoding="utf-8")


def _assert_text_matches_parsed(text: str, owners: list[dict]) -> None:
    """对账文本声明与解析结果，拦截静默覆盖。

    [参数] text：来源映射原文；owners：解析后的 Owner 列表。
    [返回] 无；不一致时抛出 OwnerSourceMapError。
    最近修改时间：2026-09-11 00:00:00；让重复 Owner 覆盖在加载期就报错。
    """

    # 1. 文本层独立计数，任何"少一块"都在这里暴露。
    declared_owners = OWNER_KEY_PATTERN.findall(text)
    declared_sites = len(SITE_KEY_PATTERN.findall(text))
    parsed_sites = sum(len(item.get("sites") or []) for item in owners if isinstance(item, dict))
    if len(declared_owners) != len(owners):
        raise OwnerSourceMapError(
            f"Owner 声明数与解析数不一致：文本 {len(declared_owners)} / 解析 {len(owners)}。"
        )
    if declared_sites != parsed_sites:
        raise OwnerSourceMapError(
            f"来源分组数与解析数不一致：文本 {declared_sites} / 解析 {parsed_sites}。"
        )

    # 2. 去重后数量不变才说明没有同键覆盖。
    duplicated = sorted({name for name in declared_owners if declared_owners.count(name) > 1})
    if duplicated:
        raise OwnerSourceMapError(f"来源映射重复声明 Owner：{duplicated}")


def _assert_site_paths(repository_root: Path, owner: str, site_index: int, site: dict) -> list[str]:
    """校验单个来源分组并返回其仓库相对路径。

    [参数] repository_root：仓库根目录；owner：归属 Owner；site_index：分组序号；site：分组内容。
    [返回] 该分组的仓库相对路径列表；违例时抛出 OwnerSourceMapError。
    最近修改时间：2026-09-11 00:00:00；落实静态路由契约中的路径拒绝条件。
    """

    # 1. 分组必须声明来源类型，且至少有一条来源路径，glob 不得为空字符串。
    consumption = site.get("consumption")
    if not isinstance(consumption, str) or not consumption.strip():
        raise OwnerSourceMapError(f"{owner} 第 {site_index} 组缺少 consumption。")
    paths = site.get("source_paths")
    if not isinstance(paths, list) or not paths:
        raise OwnerSourceMapError(f"{owner} 第 {site_index} 组 source_paths 必须是非空列表。")
    globs = site.get("source_globs", [])
    if not isinstance(globs, list) or any(not isinstance(item, str) or not item.strip() for item in globs):
        raise OwnerSourceMapError(f"{owner} 第 {site_index} 组 source_globs 不得包含空 glob。")

    # 2. 拒绝绝对路径、路径穿越、跨 Owner 路径与缺失文件。
    collected = []
    for raw in paths:
        if not isinstance(raw, str) or not raw.strip():
            raise OwnerSourceMapError(f"{owner} 第 {site_index} 组存在空路径。")
        normalized = raw.replace("\\", "/")
        if normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
            raise OwnerSourceMapError(f"{owner} 第 {site_index} 组不得使用绝对路径：{raw}")
        if ".." in normalized.split("/"):
            raise OwnerSourceMapError(f"{owner} 第 {site_index} 组不得路径穿越：{raw}")
        if not normalized.startswith(f"{owner}/"):
            raise OwnerSourceMapError(f"{owner} 第 {site_index} 组存在跨 Owner 路径：{raw}")
        if not (repository_root / normalized).is_file():
            raise OwnerSourceMapError(f"{owner} 声明了不存在的来源文件：{raw}")
        collected.append(normalized)
    return collected


def iter_rule_reference_files(repository_root: str | Path, owner: str) -> list[str]:
    """列出单个 Owner 目录下应当登记为规则来源的 Markdown 文件。

    [参数] repository_root：仓库根目录；owner：Owner 名称。
    [返回] 按路径排序的仓库相对路径列表。
    最近修改时间：2026-09-11 00:00:00；为来源映射覆盖率断言提供唯一枚举口径。
    """

    # 1. 只枚举 Markdown，并排除非规则资产目录与命名。
    owner_dir = Path(repository_root) / owner
    if not owner_dir.is_dir():
        return []
    found: list[str] = []
    for path in sorted(owner_dir.rglob(f"*{RULE_REFERENCE_SUFFIX}")):
        relative = path.relative_to(repository_root)
        if set(relative.parts[:-1]) & NON_RULE_DIR_NAMES:
            continue
        name = path.name.lower()
        if name in NON_RULE_FILE_NAMES or NON_RULE_FILE_PATTERN.match(name):
            continue
        found.append(str(relative).replace("\\", "/"))
    return found


def _assert_rule_file_coverage(repository_root: Path, mapping: dict[str, dict]) -> None:
    """断言目录内每个规则文件都已登记，防止来源映射静默漏登记。

    [参数] repository_root：仓库根目录；mapping：已校验的来源映射。
    [返回] 无；存在未登记的规则文件时抛出 OwnerSourceMapError。
    最近修改时间：2026-09-11 00:00:00；让漏登记的规则文件在加载期就暴露。
    """

    # 1. 逐 Owner 比对目录枚举结果与登记结果，任一遗漏都失败关闭。
    unregistered: list[str] = []
    for owner in sorted(mapping):
        declared = set(mapping[owner]["source_paths"])
        for path in iter_rule_reference_files(repository_root, owner):
            if path not in declared:
                unregistered.append(path)
    if unregistered:
        raise OwnerSourceMapError(
            "以下规则文件未在来源映射登记，会导致风格回归失去检查落点："
            + "、".join(unregistered)
            + "；请补登记，或按 NON_RULE_FILE_NAMES / NON_RULE_DIR_NAMES 明确豁免。"
        )


def load_owner_source_map(repository_root: str | Path = ".") -> dict[str, dict]:
    """加载并校验静态 Owner 来源映射。

    [参数] repository_root：仓库根目录，用于解析相对路径。
    [返回] {owner: {"sites": [...], "source_paths": [...]}} 的映射。
    最近修改时间：2026-09-11 00:00:00；把来源映射从死数据变成带断言的加载入口。
    """

    # 1. 原文与结构形态先过关，v1 对象形态直接失败关闭。
    text = _read_source_map_text(repository_root)
    try:
        document = json.loads(text)
    except json.JSONDecodeError as error:
        raise OwnerSourceMapError(f"来源映射不是合法 JSON：{error}") from error
    if document.get("version") != SOURCE_MAP_VERSION:
        raise OwnerSourceMapError(
            f"来源映射 version 必须是 {SOURCE_MAP_VERSION}（当前 {document.get('version')}）；"
            "v1 用对象 key 承载 Owner，同一 Owner 的多个位点会被 JSON 静默覆盖。"
        )
    owners = document.get("owners")
    if not isinstance(owners, list) or not owners:
        raise OwnerSourceMapError("来源映射 owners 必须是非空数组。")

    # 2. 文本层对账，拦截重复声明与分组丢失。
    _assert_text_matches_parsed(text, owners)

    # 3. 逐 Owner 校验登记状态、重复与来源路径合法性。
    root = Path(repository_root).expanduser().resolve()
    mapping: dict[str, dict] = {}
    for index, item in enumerate(owners):
        if not isinstance(item, dict):
            raise OwnerSourceMapError(f"owners[{index}] 必须是对象。")
        owner = item.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            raise OwnerSourceMapError(f"owners[{index}] 缺少 owner。")
        if owner not in OWNER_NAMES:
            raise OwnerSourceMapError(f"来源映射出现未登记 Owner：{owner}；请先登记 OWNER_NAMES。")
        if owner in mapping:
            raise OwnerSourceMapError(f"来源映射重复声明 Owner：{owner}")
        sites = item.get("sites")
        if not isinstance(sites, list) or not sites:
            raise OwnerSourceMapError(f"{owner} 的 sites 必须是非空数组。")
        merged: list[str] = []
        for site_index, site in enumerate(sites, start=1):
            if not isinstance(site, dict):
                raise OwnerSourceMapError(f"{owner} 第 {site_index} 组必须是对象。")
            for path in _assert_site_paths(root, owner, site_index, site):
                if path not in merged:
                    merged.append(path)
        mapping[owner] = {"sites": sites, "source_paths": merged}

    # 4. Owner 集合必须与路由声明完全一致，任一方向漂移都失败关闭。
    if set(mapping) != set(OWNER_NAMES):
        missing = sorted(set(OWNER_NAMES) - set(mapping))
        extra = sorted(set(mapping) - set(OWNER_NAMES))
        raise OwnerSourceMapError(f"来源映射与 OWNER_NAMES 不一致；缺少 {missing}，多余 {extra}。")

    # 5. 目录内的规则文件必须全部登记，否则风格回归会静默漏检。
    _assert_rule_file_coverage(root, mapping)
    return mapping


def owner_source_paths(repository_root: str | Path, owner: str) -> tuple[str, ...]:
    """返回单个 Owner 的去重来源路径。

    [参数] repository_root：仓库根目录；owner：Owner 名称。
    [返回] 仓库相对路径元组；Owner 未登记时抛出 OwnerSourceMapError。
    最近修改时间：2026-09-11 00:00:00；为消费者提供按 Owner 取来源的稳定入口。
    """

    # 1. 统一走加载入口，消费者不得自行读取 JSON 绕过断言。
    mapping = load_owner_source_map(repository_root)
    if owner not in mapping:
        raise OwnerSourceMapError(f"Owner 未在来源映射登记：{owner}")
    return tuple(mapping[owner]["source_paths"])


REVIEW_STEPS = (
    {
        "step_id": "STYLE-01",
        "name": "静态格式与编码一致性",
        "dimensions": "维度2 编写习惯与风格；维度5 静态风格命名与位置",
        "owners": ("code-style-consistency-rules", "windows-encoding-rules"),
    },
    {
        "step_id": "STYLE-02",
        "name": "写法与约定（命名 / 注释 / 函数结构 / 公共复用）",
        "dimensions": "维度3 命名方式与注释；维度4 引用方式；维度6 函数签名与参数结构；维度8 纯转换工具落点",
        "owners": ("code-conventions-rules",),
    },
    {
        "step_id": "STYLE-03",
        "name": "结构与落点（结构体角色 / 目录位置 / 依赖方向）",
        "dimensions": "维度1 架构与模块划分；维度7 结构体按类型与作用分层",
        "owners": ("package-structure-rules",),
    },
    {
        "step_id": "STYLE-04",
        "name": "后端契约与数据访问（接口 / 数据 / 错误 / 日志 / 时间）",
        "dimensions": "维度1 架构与模块划分（接口与数据边界）；维度2 后端语言与框架写法",
        "owners": ("backend-rules",),
    },
    {
        "step_id": "STYLE-05",
        "name": "前端写法与视觉规范（组件 / 交互 / 可访问性）",
        "dimensions": "维度2 前端框架与视觉写法",
        "owners": ("frontend-rules",),
    },
    {
        "step_id": "STYLE-06",
        "name": "测试资产与测试写法",
        "dimensions": "维度5 静态风格命名与位置（测试资产归位）",
        "owners": ("testing-rules",),
    },
)


def route_review_pipeline(
    changed_files: Iterable[str],
    signals: Iterable[str] = (),
    repository_root: str | Path = ".",
) -> list[dict]:
    """由已加载的来源映射推导风格回归的有序检查步骤。

    [参数] changed_files：本次变更的仓库相对路径；signals：已确认语义信号；repository_root：仓库根目录。
    [返回] 有序步骤列表，每步含 step_id / name / dimensions / owners / sources。
    最近修改时间：2026-12-18 15:05:00；把来源映射加载纳入风格回归流水线。
    """

    # 1. 先按既有路由计算相关 Owner；无变更直接返回空步骤。
    owners = route_owners(changed_files, signals)
    if not owners:
        return []

    # 2. 加载来源映射；未通过断言的映射不得进入流水线。
    mapping = load_owner_source_map(repository_root)

    # 3. 流水线不得引用未登记 Owner，也不得让任何已登记 Owner 失去检查落点。
    step_owners = {owner for step in REVIEW_STEPS for owner in step["owners"]}
    unregistered = sorted(step_owners - set(mapping))
    if unregistered:
        raise OwnerSourceMapError(f"流水线引用了未登记的 Owner：{unregistered}")
    uncovered = sorted(set(mapping) - step_owners)
    if uncovered:
        raise OwnerSourceMapError(f"以下已登记 Owner 在流水线中没有检查落点：{uncovered}")

    # 4. 按步骤投影命中的 Owner 与来源路径，保持声明顺序。
    selected = set(owners)
    pipeline = []
    for step in REVIEW_STEPS:
        hit = [owner for owner in step["owners"] if owner in selected]
        if not hit:
            continue
        sources: list[str] = []
        for owner in hit:
            for path in mapping[owner]["source_paths"]:
                if path not in sources:
                    sources.append(path)
        pipeline.append(
            {
                "step_id": step["step_id"],
                "name": step["name"],
                "dimensions": step["dimensions"],
                "owners": hit,
                "sources": sources,
            }
        )
    return pipeline


def render_review_pipeline(pipeline: Iterable[dict]) -> str:
    """把流水线渲染成可粘贴进风格回归记录的 Markdown 清单。

    [参数] pipeline：`route_review_pipeline` 的返回值。
    [返回] Markdown 文本；空流水线返回空字符串。
    最近修改时间：2026-12-18 15:05:00；让检查步骤可直接进入风格回归记录。
    """

    # 1. 逐步输出步骤、覆盖维度、Owner 与来源，判定口径指向流水线文档。
    steps = list(pipeline)
    if not steps:
        return ""
    lines = ["## 检查步骤（由来源映射推导）", ""]
    for step in steps:
        anchor = step["step_id"].lower()
        lines.append(f"### {step['step_id']} {step['name']}")
        lines.append(f"- 覆盖维度：{step['dimensions']}")
        lines.append(f"- 规则 Owner：{'、'.join(step['owners'])}")
        lines.append(f"- 判定口径与证据格式：`references/style-review-pipeline.md#{anchor}`")
        lines.append("- 规则来源：")
        for source in step["sources"]:
            lines.append(f"  - `{source}`")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def collect_git_changed_files(repository_root: str | Path) -> list[str]:
    """从 git 工作区收集变更路径，供 `--changed-from-git` 复用。

    [参数] repository_root：目标仓库根目录或工作目录。
    [返回] 变更相对路径列表，保持 git 输出顺序并去重。
    最近修改时间：2026-12-19 23:30:00；接入 Stop 门禁时需要从工作区读取变更路径。
    """

    # 1. 以只读 porcelain 输出覆盖已暂存、未暂存与未跟踪文件，关闭路径转义便于解析。
    try:
        completed = subprocess.run(
            [GIT_EXECUTABLE, *GIT_STATUS_ARGS],
            cwd=str(repository_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_STATUS_TIMEOUT_SECONDS,
            check=False,
        )
    except FileNotFoundError as error:
        raise OwnerSourceMapError(GIT_STATUS_ERROR_TEMPLATE.format(detail=error)) from error
    except subprocess.SubprocessError as error:
        raise OwnerSourceMapError(GIT_STATUS_ERROR_TEMPLATE.format(detail=error)) from error
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip() or str(completed.returncode)
        raise OwnerSourceMapError(GIT_STATUS_ERROR_TEMPLATE.format(detail=detail))
    # 2. 解析 porcelain 行，重命名取箭头后的新路径，必要时去掉引号与转义。
    paths: list[str] = []
    for raw in completed.stdout.decode("utf-8", errors="replace").splitlines():
        if len(raw) < 4:
            continue
        path = raw[3:]
        if " -> " in path:
            path = path.rsplit(" -> ", 1)[1]
        if path.startswith('"') and path.endswith('"'):
            path = path[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        if path and path not in paths:
            paths.append(path)
    return paths


def _main(argv: list[str] | None = None) -> int:
    """命令行入口：按变更路径输出风格回归检查流水线与扫描计数行。

    [参数] argv：命令行参数，缺省取 `sys.argv`。
    [返回] 进程退出码；0 表示路由成功，2 表示来源映射校验失败。
    最近修改时间：2026-12-19 23:30:00；新增 `--changed-from-git`，供 Stop 门禁直接读取工作区变更。
    """

    import argparse
    import sys

    # 1. Windows 控制台默认编码会破坏中文输出，显式统一为 UTF-8。
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="按变更路径输出风格回归检查流水线")
    parser.add_argument("--changed", action="append", default=[], help="变更文件相对路径，可重复或逗号分隔")
    parser.add_argument("--signal", action="append", default=[], help="已确认语义信号，可重复")
    parser.add_argument("--root", default=".", help="被检仓库根目录，用于读取变更路径")
    parser.add_argument("--rules-root", default=None, help="规则资产根目录，用于加载来源映射；缺省与 --root 相同")
    parser.add_argument("--json", action="store_true", help="输出 JSON 而非 Markdown")
    parser.add_argument("--changed-from-git", action="store_true", help="从工作区收集变更路径，含未跟踪文件")
    args = parser.parse_args(argv)
    # 1.1 规则资产根缺省与被检仓库根相同，兼容在规则仓库内直接调用的既有口径。
    rules_root = args.rules_root or args.root

    changed: list[str] = []
    for item in args.changed:
        changed.extend(part.strip() for part in item.split(",") if part.strip())
    if args.changed_from_git:
        try:
            git_changed = collect_git_changed_files(args.root)
        except OwnerSourceMapError as error:
            print(str(error), file=sys.stderr)
            return 2
        for path in git_changed:
            if path not in changed:
                changed.append(path)
    # 2. 路由成功与否只由来源映射校验决定，越界路径不引入新的退出码语义。
    try:
        pipeline = route_review_pipeline(changed, args.signal, rules_root)
    except OwnerSourceMapError as error:
        print(ERROR_REPORT_TEMPLATE.format(detail=error), file=sys.stderr)
        return 2
    if args.json:
        # 3. JSON 模式下标准输出必须是纯 JSON，计数行改写标准错误以免污染可解析输出。
        print(json.dumps(pipeline, ensure_ascii=False, indent=2))
        print(SCAN_COUNT_TEMPLATE.format(count=len(changed)), file=sys.stderr)
        return 0
    print(render_review_pipeline(pipeline), end="")
    # 4. 文本模式末尾补扫描计数行，扫描数为零也输出，避免空转被当成通过。
    print(SCAN_COUNT_TEMPLATE.format(count=len(changed)))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())


__all__ = [
    "BASE_OWNER_NAMES",
    "SCAN_COUNT_TEMPLATE",
    "NON_RULE_DIR_NAMES",
    "NON_RULE_FILE_NAMES",
    "NON_RULE_FILE_PATTERN",
    "OWNER_NAMES",
    "REVIEW_STEPS",
    "RULE_REFERENCE_SUFFIX",
    "SOURCE_MAP_VERSION",
    "OwnerSourceMapError",
    "collect_git_changed_files",
    "iter_rule_reference_files",
    "load_owner_source_map",
    "owner_source_map_path",
    "owner_source_paths",
    "render_review_pipeline",
    "route_owners",
    "route_review_pipeline",
]
