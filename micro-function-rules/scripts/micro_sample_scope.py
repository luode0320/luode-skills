"""确认契约样本身份并限制非业务样本路径。"""
from dataclasses import dataclass
import json
from pathlib import Path
from micro_contract_identity import ContractIdentity, check_contract_identity
from micro_scope import normalize_paths


@dataclass
class SampleOptions:
    manifests: list
    moved: dict
    nonbusiness_paths: list
    local_verified: bool


def verified_sample_files(baseline, options):
    """仅在基线及样本身份验证通过后排除证据调用方。

    [参数] baseline: 项目根和基线; options: 证据、迁移与非业务范围
    [返回] 已证明的证据文件相对路径集合
    最近修改时间: 2026-11-30 防止把生产调用误排除。
    """
    root = baseline.root
    classified = normalize_paths(root, options.nonbusiness_paths)
    files = set()
    for manifest in options.manifests:
        data = json.loads(Path(manifest).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("versions"), dict):
            raise ValueError("证据文件缺少版本对象")
        samples = (data.get("old"), data.get("new"))
        if samples == (None, None):
            continue
        if not options.local_verified or not all(isinstance(value, str) and value for value in samples):
            raise ValueError("旧新样本须成对提供并确认 local 环境")
        normalized = normalize_paths(root, samples)
        for rel in normalized:
            path = Path(rel)
            if not (root / path).is_file() or not any(path == Path(item) or Path(item) in path.parents for item in classified):
                raise ValueError(f"样本须位于明确声明的非业务目录: {rel}")
        errors = check_contract_identity(baseline, ContractIdentity(options.moved, data))
        if errors:
            raise ValueError("；".join(errors))
        files.update(normalized)
    return files
