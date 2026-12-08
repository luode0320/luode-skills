"""核验旧新契约样本引用的函数单元。"""
from dataclasses import dataclass
from pathlib import Path
import re
import tempfile
from micro_history import git_show_file
from micro_symbols import analyze_symbols, source_declarations
from micro_evidence_cli import ast_probe
from micro_git_snapshot import snapshot_baseline


@dataclass
class ContractIdentity:
    moved: dict
    spec: dict


def check_contract_identity(baseline, options):
    """核对样本实际调用入口及旧版词法基线。

    [参数] baseline: Git 基线; options: 迁移映射与证据声明
    [返回] 错误列表
    最近修改时间: 2026-11-30 校验旧新样本身份。
    """
    data = analyze_symbols(baseline.root)
    declarations = data["declarations"]
    versions = set(options.spec["versions"])
    entries = [d for d in declarations if d.get("forwarded_to") in versions]
    if len(entries) != 1:
        return ["无法唯一确定当前版本的生产入口"]
    entry = entries[0]
    rel = entry["location"]["file"]
    old_text = git_show_file(baseline, options.moved.get(rel, rel))
    if old_text is None:
        return ["无法读取生产入口的历史基线"]
    old = source_declarations(old_text)
    old_entry = [d for d in old if d["name"] == entry["name"]
                 and d["receiver"].lstrip("*") == entry.get("receiver", "")]
    if len(old_entry) != 1 or not old_entry[0]["forward"]:
        return ["无法确定历史生产入口和版本"]
    old_version = [d for d in old if d["name"] == old_entry[0]["forward"]
                   and d["receiver"] == old_entry[0]["receiver"]]
    if len(old_version) != 1:
        return ["无法确定历史版本实现"]
    module = re.search(r"(?m)^\s*module\s+(\S+)\s*$", (baseline.root / "go.mod").read_text(encoding="utf-8"))
    baseline_mod = git_show_file(baseline, "go.mod")
    old_module = re.search(r"(?m)^\s*module\s+(\S+)\s*$", baseline_mod or "")
    if not module or not old_module:
        return ["无法确定 Go 模块名"]
    new_path = (baseline.root / options.spec["new"]).resolve()
    old_path = (baseline.root / options.spec["old"]).resolve()
    test_root = (baseline.root / "test" / Path(rel).parent).resolve()
    if not test_root.is_relative_to(baseline.root / "test") or not new_path.is_relative_to(test_root) or not old_path.is_relative_to(test_root) or new_path == old_path:
        return ["契约样本越界或重复"]
    new_import = module.group(1) if entry["package"] == "." else module.group(1) + "/" + entry["package"]
    request = {"file": new_path, "function": "main", "import": new_import, "entry": entry["name"], "mode": "main"}
    valid, new_args = ast_probe(baseline.root, request)
    if not valid:
        return ["无法证明新版样本直接输出生产入口结果"]
    old_dir = Path(options.moved.get(rel, rel)).parent.as_posix()
    old_import = old_module.group(1) if old_dir == "." else old_module.group(1) + "/" + old_dir
    with snapshot_baseline(baseline) as snapshot:
        with tempfile.TemporaryDirectory(prefix="micro-identity-", dir=snapshot) as directory:
            sample = Path(directory) / "main.go"
            sample.write_bytes(old_path.read_bytes())
            request = {"file": sample, "function": "main", "import": old_import, "entry": old_entry[0]["name"], "mode": "main"}
            valid, old_args = ast_probe(snapshot, request)
    if not valid or old_args != new_args:
        return ["旧版样本没有直接调用历史入口或旧新实参不一致"]
    return []
