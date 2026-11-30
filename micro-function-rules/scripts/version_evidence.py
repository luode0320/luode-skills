"""验证调用方实际运行的微函数测试和契约对照结果。"""

import json
import re


def verify_version_tests(spec, runner):
    """逐版本执行由调用方确认安全的测试，并核对 Go 测试事件。

    [参数] spec: 版本与三类测试映射; runner: 经调用方确认 local 的执行器
    [返回] 错误列表，空列表表示事件核对通过
    最近修改时间: 2026-11-30 新增逐版本证据检查。
    """
    errors = []
    used = set()
    if not spec or runner is None:
        return ["缺少版本测试或已确认 local 的执行器"]
    for version, cases in spec.items():
        match = re.fullmatch(r"[A-Za-z0-9_./-]+\.([A-Za-z][A-Za-z0-9_]*_v[1-9][0-9]*)", version)
        if not match or not isinstance(cases, dict):
            errors.append(f"{version}: 需要完整函数单元版本符号")
            continue
        if not version or set(cases) != {"主路径", "边界", "异常"}:
            errors.append(f"{version}: 必须指定三类测试")
            continue
        if len({case.get("test") for case in cases.values() if isinstance(case, dict)}) != 3:
            errors.append(f"{version}: 三类测试必须分别指定")
            continue
        for category, case in cases.items():
            if not isinstance(case, dict) or set(case) != {"package", "test"} or not isinstance(case["test"], str) or not re.search(r"^Test.*" + re.escape(match.group(1)) + r"(?:_|$)", case["test"], re.IGNORECASE):
                errors.append(f"{version}/{category}: 测试声明无效")
                continue
            identity = (case["package"], case["test"])
            if identity in used:
                errors.append(f"{version}/{category}: 测试不可重复用于多个单元或分类")
                continue
            used.add(identity)
            result = runner(case["package"], case["test"])
            try:
                events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
            except (ValueError, AttributeError):
                errors.append(f"{version}/{category}: 无法解析测试事件")
                continue
            passed = any(e.get("Action") == "pass" and e.get("Test") == case["test"] for e in events)
            started = any(e.get("Action") == "run" and e.get("Test") == case["test"] for e in events)
            if result.returncode != 0 or not started or not passed:
                errors.append(f"{version}/{category}: 指定测试未实际运行并通过")
    return errors


def verify_contract(runners, expected=None):
    """执行独立旧新入口并比较输出。

    [参数] run_old: 已确认 local 的旧入口执行器; run_new: 新入口执行器
    [返回] 错误列表，空列表表示输出一致
    最近修改时间: 2026-11-30 新增契约执行对照。
    """
    if not isinstance(runners, tuple) or len(runners) != 2:
        return ["缺少独立旧新入口执行器"]
    run_old, run_new = runners
    if run_old is None or run_new is None or run_old is run_new:
        return ["缺少独立旧新入口执行器"]
    old, new = run_old(), run_new()
    if old.returncode or new.returncode:
        return ["旧版或新版入口执行失败"]
    if expected is not None:
        if not isinstance(expected, dict) or set(expected) != {"old", "new"} or not all(isinstance(v, str) for v in expected.values()):
            return ["旧新预期必须明确指定字符串"]
        if old.stdout != expected["old"] or new.stdout != expected["new"]:
            return ["旧版或新版输出不符合各自预期"]
        return []
    if old.stdout != new.stdout:
        return ["旧版与新版输出不一致"]
    return []
