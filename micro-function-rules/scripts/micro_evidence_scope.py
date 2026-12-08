"""确定变更的 Go 函数单元需要哪些版本证据。"""
import re
from micro_history import git_changed_go_files, git_show_file, is_business_path
from micro_symbols import analyze_symbols, source_declarations
from micro_symbol_structure import archived_versions


def required_versions(baseline, moved):
    """对比 Git 基线并映射到当前构建范围的完整符号。

    [参数] baseline: 项目根和 Git 基线; moved: 迁移文件映射
    [返回] 必须测试的版本集合与需旧新对照的版本集合
    最近修改时间: 2026-11-30 根据实际变更确定证据范围。
    """
    root = baseline.root
    data = analyze_symbols(root)
    declarations = data["declarations"]
    archived = archived_versions(data, declarations)
    required = set()
    contracts = set()
    changed_helpers = []
    for rel in git_changed_go_files(root, baseline.base):
        path = root / rel
        if not is_business_path(rel, baseline) or not path.is_file():
            continue
        old = git_show_file(baseline, moved.get(rel, rel))
        previous = {(f["receiver"], f["name"]): f for f in source_declarations(old)} if old else {}
        current = source_declarations(path.read_text(encoding="utf-8"))
        for func in current:
            key = (func["receiver"], func["name"])
            old_func = previous.get(key)
            if old_func is not None and old_func["tokens"] == func["tokens"]:
                continue
            name = func["name"] if re.search(r"_v[0-9]+$", func["name"]) else func["forward"]
            if not name or not re.search(r"_v[0-9]+$", name):
                # 1. 已存在的非版本函数被改动时记录为 helper，稍后展开到调用它的版本
                if old_func is not None:
                    changed_helpers.append((rel, func["name"]))
                continue
            matches = [item["symbol"] for item in declarations if item["location"]["file"] == rel
                       and item["name"] == name]
            if len(matches) != 1:
                raise ValueError(f"无法唯一确定变更版本: {rel} {name}")
            if matches[0] in archived:
                continue
            required.add(matches[0])
            base_name = name.rsplit("_v", 1)[0].lower()
            if old_func is not None or any(re.search(r"_v[0-9]+$", n) and n.rsplit("_v", 1)[0].lower() == base_name
                                           for _, n in previous):
                contracts.add(matches[0])
    # 2. helper 改动等价于改所属版本：展开为调用它的活跃版本，并要求旧新对照
    for rel, helper_name in changed_helpers:
        for item in declarations:
            if item["location"]["file"] != rel or item["name"] != helper_name:
                continue
            for use in data.get("uses", {}).get(item["symbol"], []):
                caller = use["caller"]
                if re.search(r"_v[0-9]+$", caller) and caller not in archived:
                    required.add(caller)
                    contracts.add(caller)
    return required, contracts
