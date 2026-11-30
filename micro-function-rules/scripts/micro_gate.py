"""对账变更版本并执行实际测试证据。"""
from dataclasses import dataclass
import json
import re
from pathlib import Path
from micro_evidence_cli import EvidenceRequest, run_evidence
from micro_evidence_scope import required_versions
from micro_contract_identity import ContractIdentity, check_contract_identity


@dataclass
class EvidenceOptions:
    moved: dict
    files: list
    local_verified: bool


def check_evidence(baseline, options):
    """对账变更单元并执行已核实 local 的证据。

    [参数] baseline: Git 基线; options: 迁移、证据文件和环境确认
    [返回] 验证错误列表
    最近修改时间: 2026-11-30 防止遗漏变更版本。
    """
    required, contracts = required_versions(baseline, options.moved)
    if not required:
        return []
    if not options.local_verified or not options.files:
        return ["变更版本缺少已核实 local 的执行证据"]
    covered = set()
    errors = []
    for name in options.files:
        data = json.loads(Path(name).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("versions"), dict):
            errors.append("证据文件必须包含版本对象")
            continue
        versions = set(data.get("versions", {}))
        units = {re.sub(r"_v[0-9]+$", "", value) for value in versions}
        if len(units) != 1 or covered & versions:
            errors.append("每份证据须对应一个函数单元，且不得重复")
            continue
        if versions & contracts and (not data.get("old") or not data.get("new")):
            errors.append("版本切换或共享入口变更缺少旧新对照")
            continue
        if versions & contracts:
            identity_errors = check_contract_identity(baseline, ContractIdentity(options.moved, data))
            if identity_errors:
                errors.extend(identity_errors)
                continue
        errors.extend(run_evidence(baseline.root, EvidenceRequest(data, bool(versions & contracts), baseline)))
        covered.update(versions)
    if covered != required:
        errors.append(f"版本证据与变更不一致: 缺少 {sorted(required - covered)}；多余 {sorted(covered - required)}")
    return errors
