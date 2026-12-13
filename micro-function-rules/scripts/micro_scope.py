"""确定业务扫描范围并拒绝未分类的 Go 变更。"""
from dataclasses import dataclass
from pathlib import Path
from micro_base import list_business_go_files
from micro_history import git_changed_source_files, is_business_path


@dataclass
class ScopeOptions:
    business_dir: str
    nonbusiness_paths: list
    evidence_files: set


def normalize_paths(root, paths):
    """校验并归一项目内显式分类的路径。

    [参数] root: 项目根目录; paths: 业务或非业务路径
    [返回] 项目内相对路径元组
    最近修改时间: 2026-11-30 限制扫描范围越界。
    """
    result = []
    for name in paths:
        target = (root / name).resolve()
        if not target.is_relative_to(root) or target == root:
            raise ValueError(f"分类路径必须位于项目根内部: {name}")
        result.append(target.relative_to(root).as_posix())
    return tuple(result)


def collect_scope(baseline, options):
    """收集业务文件并拒绝未明确分类的变更。

    [参数] baseline: 项目和 Git 基线; options: 业务、非业务及证据范围
    [返回] 业务文件列表、未分类路径列表和待人工核验路径列表
    最近修改时间：2026-12-14 02:40:00；非 Go 业务源码与非 Go 文件改为待人工核验，不再阻断混合仓库提交。
    """
    root = baseline.root
    nonbusiness = normalize_paths(root, options.nonbusiness_paths)
    files = set(list_business_go_files(root, options.business_dir))
    for name in baseline.business_paths:
        target = root / name
        if target.is_dir():
            files.update(target.rglob("*.go"))
        elif target.is_file() and target.suffix == ".go":
            files.add(target)
    files = {p for p in files if is_business_path(p.relative_to(root).as_posix(), baseline)}
    unknown = []
    manual_review = []
    for rel in git_changed_source_files(root, baseline.base):
        path = Path(rel)
        if path.parts[0] == "test" or rel.endswith("_test.go") or rel in options.evidence_files:
            continue
        if is_business_path(rel, baseline):
            if path.suffix.lower() != ".go":
                # 1. 非 Go 业务源码不在本检查器覆盖范围，列入待人工核验而非阻断。
                manual_review.append(f"{rel}（非 Go 业务源码，本检查器不覆盖，需人工核验）")
                continue
            if (root / rel).is_file():
                files.add(root / rel)
            continue
        if any(path == Path(item) or Path(item) in path.parents for item in nonbusiness):
            continue
        if path.suffix.lower() != ".go":
            # 2. 非 Go 文件且不在业务路径内，超出本检查器覆盖范围，列入待人工核验而非阻断。
            manual_review.append(f"{rel}（非 Go 文件，不在本检查器覆盖范围，需人工核验）")
            continue
        unknown.append(rel)
    return sorted(files), unknown, manual_review
