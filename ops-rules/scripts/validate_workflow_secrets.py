#!/usr/bin/env python3
"""校验 .github/workflows 是否已对齐「仓库级 Actions Secret 四要素」。

检查三件事（任一失败即视为未完成，不得用口头说明替代）：
  1. 每个工作流文件能被 YAML 解析；
  2. job 级 `env` 中不存在四要素明文键（如 `REMOTE_PORT: 22`）；
  3. 每个含 `host:` 的步骤（scp / ssh / rsync / 自定义 action），四要素均为 `secrets.*` 表达式；
  4. 全文无 `env.REMOTE_*` 中转残留。

用法：
    python validate_workflow_secrets.py .github/workflows
    python validate_workflow_secrets.py .github/workflows/main.yml --required REMOTE_HOST,REMOTE_PORT
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# 自动定位目标时使用的共享模块：五个共用同一套 --latest / --staged 语义，避免各入口各写一份。
REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "git-collaboration-rules" / "scripts"))

import target_locator  # noqa: E402

# with 入参名 → 期望的 secret 名。ssh 用小写 -p、scp 用大写 -P 属于裸命令脚本范畴，此处只管 action 入参。
# 工作流文件的搜索目录与允许后缀：Actions 工作流统一落在 .github/workflows。
WORKFLOW_DIRECTORIES = (".github/workflows",)
WORKFLOW_SUFFIXES = (".yml", ".yaml")

DEFAULT_MAPPING = {
    "host": "REMOTE_HOST",
    "port": "REMOTE_PORT",
    "username": "REMOTE_USER",
    "password": "REMOTE_PASSWORD",
}


def normalize(expr: object) -> str:
    """归一化 secrets 表达式便于比较。

    [参数] expr: 工作流中的原始表达式片段。
    [返回] str：归一化后的表达式文本。
    最近修改时间：2026-11-14 19:40:07；归一化 secrets 表达式便于比较。
    """
    return re.sub(r"\s+", " ", str(expr)).strip()


def collect_files(targets: list[str]) -> list[Path]:
    """按目标路径收集工作流文件。

    [参数] targets: 工作流文件或目录路径列表。
    [返回] list[Path]: 存在的工作流文件列表。
    最近修改时间：2026-11-14 19:40:07；按目标路径收集工作流文件。
    """
    files: list[Path] = []
    for target in targets:
        path = Path(target)
        if path.is_dir():
            files.extend(sorted(p for p in path.rglob("*.yml") if p.is_file()))
            files.extend(sorted(p for p in path.rglob("*.yaml") if p.is_file()))
        elif path.is_file():
            files.append(path)
    return files


def check_file(path: Path, required: set[str], mapping: dict[str, str]) -> list[str]:
    """校验单个工作流文件的 secret 对齐情况。

    [参数] path: 工作流文件路径；required: 必须存在的 secret 名集合；mapping: 入参名到 secret 名的映射。
    [返回] list[str]: 校验问题说明列表；无问题时为空列表。
    最近修改时间：2026-11-14 19:40:07；校验单个工作流文件的 secret 对齐情况。
    """
    import yaml  # 延迟导入，便于给出安装提示

    problems: list[str] = []
    text = path.read_text(encoding="utf-8")

    try:
        doc = yaml.safe_load(text)
    except Exception as exc:  # noqa: BLE001 - 解析失败需要原样呈现
        return [f"YAML 解析失败: {exc}"]

    if not isinstance(doc, dict) or "jobs" not in doc:
        return ["缺少 jobs 段，跳过（可能不是工作流文件）"]

    for job_name, job in (doc.get("jobs") or {}).items():
        if not isinstance(job, dict):
            continue

        # 检查 2：job.env 明文
        for key in (job.get("env") or {}):
            if key in required:
                problems.append(f"job<{job_name}>.env 存在明文 {key}，应改为 secrets 引用并删除")

        # 检查 3：含 host 的步骤四项必须指向 secrets
        for idx, step in enumerate(job.get("steps") or [], start=1):
            if not isinstance(step, dict):
                continue
            with_block = step.get("with") or {}
            if not isinstance(with_block, dict) or not mapping["host"] in with_block:
                continue
            label = step.get("name") or step.get("uses") or f"step#{idx}"
            for input_key, secret_name in mapping.items():
                if secret_name not in required:
                    continue
                if input_key not in with_block:
                    problems.append(f"step<{label}> 缺少 `{input_key}`，期望 ${{{{ secrets.{secret_name} }}}}")
                    continue
                actual = normalize(with_block[input_key])
                expected = f"${{{{ secrets.{secret_name} }}}}"
                if actual != expected:
                    problems.append(f"step<{label}>.{input_key} = {actual}，期望 {expected}")

    # 检查 4：env.* 中转残留
    for secret_name in sorted(required):
        if re.search(rf"\$\{{\{{\s*env\.{secret_name}\s*\}}\}}", text):
            problems.append(f"仍存在 env.{secret_name} 中转引用，应改为 secrets.{secret_name}")

    return problems


def resolve_workflow_targets(args: argparse.Namespace) -> tuple[list[str] | None, str]:
    """按命令行来源解析工作流目标列表。

    [参数] args: 已解析的命令行参数。
    [返回] tuple[list[str]|None, str]：目标列表与空说明；来源非法或定位不到唯一目标时返回 None 与原因。
    最近修改时间：2026-12-17 04:30:00；新增 --latest 与 --staged 工作流来源自动定位。
    """
    # 1. 三个来源互斥：位置参数、--latest、--staged 只能选一种。
    sources = [bool(args.targets), bool(args.latest), bool(args.staged)]
    if sum(sources) > 1:
        return None, "只能指定一种工作流来源：位置参数、--latest 或 --staged"
    # 2. 缺省仍要求显式目标，不做隐式推断。
    if not any(sources):
        return None, "必须指定工作流来源：位置参数、--latest 或 --staged"
    if args.targets:
        return list(args.targets), ""
    if args.latest:
        target, reason = target_locator.resolve_latest(REPO_ROOT, WORKFLOW_DIRECTORIES, WORKFLOW_SUFFIXES)
    else:
        target, reason = target_locator.resolve_staged(REPO_ROOT, WORKFLOW_SUFFIXES, WORKFLOW_DIRECTORIES)
    if target is None:
        return None, reason
    return [str(target)], ""


def main() -> int:
    """解析命令行参数并校验工作流 secret 对齐情况。

    [参数] 无：从命令行读取工作流目标来源、必需 secret 与入参映射。
    [返回] int：校验通过返回 0，发现问题返回 1，参数非法返回 2。
    最近修改时间：2026-12-17 04:30:00；解析命令行参数并校验工作流 secret 对齐情况。
    """
    parser = argparse.ArgumentParser(description="校验工作流是否已对齐仓库级 Actions Secret")
    parser.add_argument("targets", nargs="*", help="工作流文件或目录")
    parser.add_argument("--required", default=",".join(DEFAULT_MAPPING.values()),
                        help="要求的 secret 名，逗号分隔")
    parser.add_argument("--mapping", default=None,
                        help="with 入参到 secret 的映射，如 host=REMOTE_HOST,port=REMOTE_PORT")
    parser.add_argument(target_locator.LATEST_TARGET_FLAG, action="store_true", help="自动定位最新的工作流文件")
    parser.add_argument(target_locator.STAGED_TARGET_FLAG, action="store_true", help="自动定位暂存区内的目标工作流文件")
    args = parser.parse_args()

    targets, reason = resolve_workflow_targets(args)
    if targets is None:
        # 零候选是"本仓库暂无工作流"，显式跳过；歧义与非法来源按参数错误处理。
        if reason == target_locator.NO_TARGET_MESSAGE:
            print("SKIP: 未找到工作流")
            return 0
        parser.error(reason)

    required = {item.strip() for item in args.required.split(",") if item.strip()}
    mapping = dict(DEFAULT_MAPPING)
    if args.mapping:
        mapping = {}
        for pair in args.mapping.split(","):
            key, _, value = pair.partition("=")
            mapping[key.strip()] = value.strip()

    try:
        import yaml  # noqa: F401
    except ImportError:
        sys.exit("缺少 PyYAML：python -m pip install pyyaml")

    files = collect_files(targets)
    if not files:
        # 判定表要求本仓库无工作流时显式跳过而不是报错，避免 Hook 常态红灯。
        print("SKIP: 未找到工作流文件")
        return 0

    failed = 0
    for path in files:
        problems = check_file(path, required, mapping)
        if problems:
            failed += 1
            print(f"FAIL {path}")
            for item in problems:
                print(f"     - {item}")
        else:
            print(f"PASS {path}")

    print(f"\n汇总：{len(files)} 个文件，{failed} 个未通过")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
