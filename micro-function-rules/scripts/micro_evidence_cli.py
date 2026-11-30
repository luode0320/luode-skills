"""执行已确认 local 的逐版本测试及旧新契约样本。"""

import argparse
import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from version_evidence import verify_contract, verify_version_tests
from micro_symbols import analyze_symbols, cleanup_analyzer
from micro_evidence_ast import ast_probe, cleanup_ast_cache
from micro_git_snapshot import snapshot_baseline


@dataclass
class EvidenceRequest:
    options: dict
    identity_verified: bool = False
    baseline: object = None


def validate_symbols(root, versions):
    """核对证据符号、入口及测试镜像位置。

    [参数] root: 项目根目录; versions: 版本测试声明
    [返回] 错误列表
    最近修改时间: 2026-11-30 验证真实符号身份。
    """
    try:
        declarations = analyze_symbols(root).get("declarations", [])
        for symbol in versions:
            matches = [item for item in declarations if item.get("symbol") == symbol]
            if len(matches) != 1:
                return [f"版本符号不存在或不唯一: {symbol}"]
            target = matches[0]
            mirror = "./test/" + Path(target["location"]["file"]).parent.as_posix()
            if any(case["package"] != mirror for case in versions[symbol].values()):
                return [f"测试包不是源码镜像目录: {symbol}"]
            base = re.sub(r"_v[1-9][0-9]*$", "", target["name"], flags=re.IGNORECASE)
            entries = [item for item in declarations if item.get("location", {}).get("file") == target.get("location", {}).get("file") and item.get("name", "").lower() == base.lower()]
            if len(entries) != 1:
                return [f"版本没有唯一同文件入口: {symbol}"]
            if entries[0].get("forwarded_to") != symbol:
                return [f"版本并非入口当前活跃版本: {symbol}"]
            module = re.search(r"(?m)^\s*module\s+(\S+)\s*$", (root / "go.mod").read_text(encoding="utf-8"))
            if not module:
                return ["无法确定 Go 模块名"]
            package = target["package"]
            import_path = module.group(1) if package == "." else module.group(1) + "/" + package
            for category, case in versions[symbol].items():
                request = {"file": root / case["package"] / "*_test.go", "function": case["test"], "import": import_path, "entry": entries[0]["name"], "mode": "test", "category": category}
                if not ast_probe(root, request)[0]:
                    return [f"无法证明测试直接断言当前入口: {case['test']}"]
    except (OSError, subprocess.SubprocessError, UnicodeError, TypeError, ValueError, KeyError):
        return ["无法证明版本符号或排除动态分派"]
    return []


def run_evidence(root, request):
    """运行已由调用方确认使用 local 依赖的证据。

    [参数] root: Go 模块根; options: 测试声明与旧新样本
    [返回] 检查错误列表
    最近修改时间: 2026-11-30 增加真实证据执行入口。
    """
    root = Path(root).resolve(strict=True)
    options = request.options
    if not (root / "go.mod").is_file():
        return ["项目根缺少 go.mod"]
    if not isinstance(options, dict) or set(options) not in ({"versions", "old", "new"}, {"versions", "old", "new", "expect"}):
        return ["证据格式需要 versions、old、new"]
    versions = options["versions"]
    if not isinstance(versions, dict) or not versions:
        return ["缺少版本测试"]
    for version, cases in versions.items():
        if not re.fullmatch(r"[A-Za-z0-9_./-]+\.[A-Za-z][A-Za-z0-9_]*_v[1-9][0-9]*", version) or not isinstance(cases, dict):
            return ["版本声明无效"]
        for case in cases.values():
            if not isinstance(case, dict) or set(case) != {"package", "test"}:
                return ["测试声明无效"]
            package, test = case["package"], case["test"]
            if not isinstance(package, str) or not re.fullmatch(r"\.(?:/[A-Za-z0-9_-]+)*", package):
                return ["测试包必须为模块内相对路径"]
            if not isinstance(test, str) or not re.fullmatch(r"Test[A-Za-z0-9_]+", test):
                return ["测试名称无效"]
            directory = (root / package).resolve()
            if not directory.is_relative_to(root) or not directory.is_dir():
                return ["测试包不存在或越过项目根"]
    samples = []
    pair = (options["old"], options["new"])
    if (pair[0] is None) != (pair[1] is None):
        return ["旧新样本必须同时指定或同时为空"]
    if pair == (None, None) and "expect" in options:
        return ["没有旧新样本时不能声明契约预期"]
    for name in (() if pair == (None, None) else pair):
        if not isinstance(name, str) or not name or Path(name).is_absolute():
            return ["契约样本必须是项目根内相对文件"]
        sample = (root / name).resolve()
        testdata = (root / "testdata").resolve()
        if not testdata.is_relative_to(root) or not sample.is_relative_to(testdata) or not sample.is_file() or sample.suffix != ".go":
            return ["契约样本不存在或越过项目根"]
        samples.append(sample)
    if samples and samples[0] == samples[1]:
        return ["旧新样本必须为独立文件"]
    if samples and not request.identity_verified:
        return ["旧新样本尚未通过 Git 基线身份核验"]
    if samples and (request.baseline is None or Path(request.baseline.root).resolve() != root):
        return ["缺少与项目对应的 Git 基线"]
    errors = validate_symbols(root, versions)
    if errors:
        return errors
    env = dict(os.environ, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local", GOWORK="off", APP_ENV="local")

    run = lambda command: subprocess.run(["go", *command], cwd=root, env=env, stdin=subprocess.DEVNULL,
                                         capture_output=True, text=True, encoding="utf-8", timeout=120)
    runner = lambda package, name: run(["test", "-json", "-count=1", "-run", "^" + name + "$", package])

    try:
        errors = verify_version_tests(versions, runner)
        if samples:
            with snapshot_baseline(request.baseline) as snapshot:
                directory = Path(tempfile.mkdtemp(prefix="micro-contract-", dir=snapshot))
                old_sample = directory / "main.go"
                old_sample.write_bytes(samples[0].read_bytes())
                run_old = lambda: subprocess.run(["go", "run", str(old_sample)], cwd=snapshot, env=env,
                                                 stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                                 encoding="utf-8", timeout=120)
                errors.extend(verify_contract((run_old, lambda: run(["run", str(samples[1])])), options.get("expect")))
        return errors
    except (OSError, subprocess.SubprocessError, UnicodeError, TypeError, ValueError):
        return ["证据执行失败或超时"]


def main():
    """读取证据 JSON 并运行校验。

    [参数] 无
    [返回] 退出码
    最近修改时间: 2026-11-30 新增命令行入口。
    """
    parser = argparse.ArgumentParser(description="执行已确认 local 的版本测试与契约对比")
    parser.add_argument("--root", required=True)
    parser.add_argument("--spec", required=True)
    args = parser.parse_args()
    try:
        options = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        errors = run_evidence(args.root, EvidenceRequest(options))
    except (OSError, ValueError, TypeError):
        errors = ["无法读取项目或证据声明"]
    for cleanup in (cleanup_ast_cache, cleanup_analyzer):
        try:
            cleanup()
        except OSError:
            errors.append("临时检查器清理失败")
    print(json.dumps({"errors": errors}, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
