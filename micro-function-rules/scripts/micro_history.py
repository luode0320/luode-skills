from dataclasses import dataclass
import re
import subprocess
from pathlib import Path
from micro_common import BUSINESS_DIRS
from micro_base import classify_function
from micro_symbols import source_declarations


@dataclass
class Baseline:
    root: Path
    base: str
    business_paths: tuple = ()


@dataclass
class HistoryCheck:
    violations: list
    moved: dict


def resolve_git_tree(root, revision):
    """固定检查期间使用的 Git 基线树。

    [参数] root: 项目根目录; revision: 用户提供的基线引用
    [返回] 不会随分支移动而改变的树对象标识
    最近修改时间: 2026-11-30 防止基线漂移和参数歧义。
    """
    result = subprocess.run(["git", "rev-parse", "--verify", "--end-of-options", revision + "^{tree}"],
                            cwd=str(root), capture_output=True, text=True, encoding="utf-8", timeout=120)
    tree = result.stdout.strip()
    if result.returncode or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", tree):
        raise ValueError("无法固定 Git 基线树")
    return tree


def git_changed_source_files(root, base):
    """读取相对基线的源码变更，包括未跟踪文件。

    [参数] root: 项目根目录; base: Git 基线
    [返回] 源码文件相对路径列表
    最近修改时间: 2026-11-30 基线失败时明确报错。
    """
    commands = (["git", "diff", "--no-renames", "--name-only", "-z", base, "--"],
                ["git", "diff", "--cached", "--no-renames", "--name-only", "-z", base, "--"],
                ["git", "diff", "--no-renames", "--name-only", "-z", "--"],
                ["git", "diff", "--cached", "--diff-filter=D", "--name-only", "-z", base, "--"],
                ["git", "ls-files", "--others", "--exclude-standard", "-z"])
    results = []
    for command in commands:
        result = subprocess.run(command, cwd=str(root), capture_output=True, encoding="utf-8")
        if result.returncode:
            raise ValueError(f"无法读取 Git 基线或变更: {result.stderr.strip()}")
        results.append(set(result.stdout.split("\0")) - {""})
    extensions = {".go", ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".rs",
                  ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hxx", ".m", ".mm",
                  ".swift", ".rb", ".php", ".cs", ".scala", ".dart", ".gd", ".lua",
                  ".sh", ".bash", ".ex", ".exs"}
    worktree, index, unstaged, deleted, untracked = results
    divergent = (index & unstaged) | {p for p in deleted if (root / p).exists()}
    divergent = sorted(p for p in divergent if Path(p).suffix.lower() in extensions)
    if divergent:
        raise ValueError("暂存区与工作区源码不一致，无法同时验证: " + ", ".join(divergent))
    return sorted(p for p in worktree | index | untracked if Path(p).suffix.lower() in extensions)


def git_changed_go_files(root, base):
    """从源码变更中选择 Go 文件。

    [参数] root: 项目根目录; base: 已固定的 Git 基线
    [返回] Go 文件相对路径列表
    最近修改时间: 2026-11-30 区分 Go 与其他语言。
    """
    return [p for p in git_changed_source_files(root, base) if p.endswith(".go")]


def git_show_file(baseline, rel_path):
    """读取 base 引用下某文件的内容(不存在或非 git 返回 None)。

    [参数] baseline: 项目与 Git 基线; rel_path: 仓库相对路径
    [返回] 文件文本, 或 None
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "-z", "--name-only", baseline.base, "--", rel_path],
        cwd=str(baseline.root), capture_output=True, text=True, encoding="utf-8",
    )
    if listing.returncode:
        raise ValueError(f"读取 Git 基线目录失败: {listing.stderr.strip()}")
    if rel_path not in listing.stdout.split("\0"):
        return None
    result = subprocess.run(
        ["git", "show", f"{baseline.base}:{rel_path}"],
        cwd=str(baseline.root), capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode:
        raise ValueError(f"读取 Git 基线文件失败: {rel_path}")
    return result.stdout


def moved_unit_sources(baseline, violations):
    """按唯一入口对应被移动的历史函数单元。

    [参数] baseline: 项目与 Git 基线; violations: 违规记录
    [返回] 新路径到旧路径的映射
    最近修改时间: 2026-11-30 对账归组前后的函数单元。
    """
    root, base = baseline.root, baseline.base
    changed = git_changed_go_files(root, base)
    removed = [p for p in changed if is_business_path(p, baseline) and not (root / p).is_file()]
    added = [p for p in changed if is_business_path(p, baseline) and (root / p).is_file() and git_show_file(baseline, p) is None]
    mapping = {}
    for old in removed:
        text = git_show_file(baseline, old)
        if text is None:
            continue
        funcs = source_declarations(text)
        versions = {(f["receiver"], f["name"]) for f in funcs if classify_function(f["name"])[0] == "impl"}
        if not versions:
            continue
        entries = {(f["receiver"], f["name"]) for f in funcs if classify_function(f["name"])[0] == "entry"}
        candidates = []
        for new in added:
            current = source_declarations((root / new).read_text(encoding="utf-8"))
            names = {(f["receiver"], f["name"]) for f in current}
            if entries and entries <= names and versions & names:
                candidates.append(new)
        if len(candidates) != 1 or candidates[0] in mapping:
            violations.append(f"[H 版本迁移] {old}: 历史单元删除或迁移目标不唯一，无法核对版本")
            continue
        mapping[candidates[0]] = old
    return mapping


def check_append_only(baseline, check):
    """H 只增不改: 已提交的 _vN 实现函数体代码不得被原地修改(纯注释改动放行)。

    [参数] baseline: 项目与 Git 基线; check: 违规记录及迁移映射
    [返回] 无(违规写入 violations); 非 git 环境静默跳过
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    root, base, violations, moved = baseline.root, baseline.base, check.violations, check.moved
    changed = git_changed_go_files(root, base)
    if not changed:
        return
    for rel in changed:
        if not is_business_path(rel, baseline):
            continue
        new_path = root / rel
        if not new_path.is_file():
            continue
        old_text = git_show_file(baseline, moved.get(rel, rel))
        if old_text is None:
            continue
        new_text = new_path.read_text(encoding="utf-8")
        old_funcs = {(f["receiver"], f["name"]): f for f in source_declarations(old_text)}
        new_funcs = {(f["receiver"], f["name"]): f for f in source_declarations(new_text)}
        for key, old_func in old_funcs.items():
            name = key[1]
            kind, _ = classify_function(name)
            if kind != "impl":
                continue  # 只增不改仅约束 _vN 实现函数
            if key not in new_funcs:
                violations.append(f"[H 只增不改] {rel}: 已提交实现函数 {name} 被删除, 应保留并标记过期")
                continue
            if old_func["tokens"] != new_funcs[key]["tokens"]:
                violations.append(f"[H 只增不改] {rel}: 已提交实现函数 {name} 的函数体代码被原地修改, 必须新增 _vN 版本而非改原函数")


def is_business_path(rel_path, baseline=None):
    """判断仓库相对路径是否位于业务目录(service/controller/router)内。

    [参数] rel_path: 仓库相对路径字符串; baseline: 可选显式业务范围
    [返回] True 表示属于业务函数文件
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    parts = Path(rel_path).parts
    if not parts or parts[0] in ("test", "testdata") or rel_path.endswith("_test.go"):
        return False
    explicit = () if baseline is None else baseline.business_paths
    return any(biz in parts for biz in BUSINESS_DIRS) or any(
        Path(rel_path) == Path(item) or Path(item) in Path(rel_path).parents for item in explicit)
