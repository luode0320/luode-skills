"""通过 Go 类型系统核对函数符号和生产引用。"""
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from dataclasses import dataclass, field
from micro_symbol_structure import archived_versions, check_structure, helper_declared


_ANALYZER_DIR = None


@dataclass
class SymbolOptions:
    files: list
    evidence_files: list = field(default_factory=list)


def cleanup_analyzer():
    """清理当前进程创建的 Go 分析器。

    [参数] 无
    [返回] 无，清理失败时抛出异常
    最近修改时间: 2026-11-30 明确回收临时程序。
    """
    global _ANALYZER_DIR
    if _ANALYZER_DIR is not None:
        _ANALYZER_DIR.cleanup()
        _ANALYZER_DIR = None


def analyzer_command():
    """编译并复用本次进程的离线 Go 分析器。

    [参数] 无
    [返回] 分析器可执行路径和离线环境
    最近修改时间: 2026-11-30 避免每个源码文件重复编译。
    """
    global _ANALYZER_DIR
    env = os.environ.copy()
    env.update({"GOPROXY": "off", "GOSUMDB": "off", "GOTOOLCHAIN": "local", "GOWORK": "off"})
    if _ANALYZER_DIR is None:
        sources = sorted((Path(__file__).parent / "go_symbols").glob("*.go"))
        if not sources:
            raise ValueError("Go 符号分析器缺失")
        directory = tempfile.TemporaryDirectory(prefix="micro-symbols-")
        binary = Path(directory.name) / ("analyzer.exe" if os.name == "nt" else "analyzer")
        result = subprocess.run(["go", "build", "-o", str(binary), *map(str, sources)],
                                capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
        if result.returncode:
            directory.cleanup()
            raise ValueError(f"Go 符号分析器编译失败: {result.stderr.strip()}")
        _ANALYZER_DIR = directory
    binary = Path(_ANALYZER_DIR.name) / ("analyzer.exe" if os.name == "nt" else "analyzer")
    return binary, env


def source_declarations(source):
    """用 Go 解析源码并返回声明词法序列。

    [参数] source: Go 源码文本
    [返回] 函数声明列表
    最近修改时间: 2026-11-30 比对版本代码与字符串。
    """
    binary, env = analyzer_command()
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "baseline.go"
        path.write_text(source, encoding="utf-8")
        result = subprocess.run([str(binary), "-file", str(path)],
                                capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
    if result.returncode:
        raise ValueError(f"Go 基线解析失败: {result.stderr.strip()}")
    return json.loads(result.stdout)


def analyze_symbols(root):
    """加载当前构建范围的 Go 声明和引用。

    [参数] root: Go 模块根目录
    [返回] 类型化扫描结果；接口与反射影响由 unverifiable_symbols 收窄标注
    最近修改时间: 2026-12-09 接口/反射不再作废整轮检查。
    """
    binary, env = analyzer_command()
    result = subprocess.run([str(binary), "-root", str(root)], cwd=root,
                            capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
    if result.returncode:
        raise ValueError(f"Go 符号分析失败: {result.stderr.strip()}")
    return json.loads(result.stdout)


def unverifiable_symbols(data):
    """汇总静态调用方计数不完整的符号。

    [参数] data: 类型化扫描结果
    [返回] 受接口动态分派或反射影响的符号集合
    最近修改时间: 2026-12-09 把全局阻断收窄到符号级。
    """
    symbols = set(data.get("interface_uses", {}))
    files = set(data.get("reflection", []))
    if files:
        symbols.update(item["symbol"] for item in data.get("declarations", [])
                       if item["location"]["file"] in files)
    return symbols


def check_helper_boundary(data, selected, helpers, evidence):
    """核对 helper 私有辅助函数只被本文件内的代码引用。

    [参数] data: 类型化扫描结果; selected: 业务范围内的声明; helpers: helper 符号集合; evidence: 证据样本文件
    [返回] 违规列表
    最近修改时间: 2026-12-09 引入 helper 外部引用门禁。
    """
    errors = []
    for item in selected:
        symbol = item["symbol"]
        if symbol not in helpers:
            continue
        file = item["location"]["file"]
        outsiders = {use["caller"] for use in data.get("uses", {}).get(symbol, [])
                     if use["location"]["file"] != file
                     and not use["location"]["file"].endswith("_test.go")
                     and use["location"]["file"] not in evidence}
        if outsiders:
            errors.append(f"[H helper 边界] {symbol} 被本文件之外的代码引用: "
                          + ", ".join(sorted(outsiders)))
    return errors


def check_symbols(root, options):
    """按真实符号识别调用方和实现函数引用。

    [参数] root: 项目根目录; options: 业务文件和已核实的证据文件
    [返回] 共享入口名集合与违规列表
    最近修改时间: 2026-12-09 接口与反射改为符号级窄化阻断。
    """
    data = analyze_symbols(root)
    unverifiable = unverifiable_symbols(data)
    expected = {p.relative_to(root).as_posix() for p in options.files if not p.name.endswith("_test.go")}
    evidence = set()
    for name in options.evidence_files:
        candidate = (root / name).resolve()
        if not candidate.is_file() or not candidate.is_relative_to(root.resolve()):
            raise ValueError("证据样本必须是项目内真实文件")
        evidence.add(candidate.relative_to(root.resolve()).as_posix())
    declarations = data.get("declarations", [])
    seen = {item["location"]["file"] for item in declarations}
    if not expected <= seen:
        raise ValueError("构建范围未覆盖业务文件: " + ", ".join(sorted(expected - seen)))
    shared = set()
    errors = []
    selected = [item for item in declarations if item["location"]["file"] in expected]
    helpers = {item["symbol"] for item in selected if helper_declared(item)}
    utilities = {item["symbol"] for item in selected if item.get("utility_safe")
                 and re.search(r"micro-function:\s*utility\s+\S", item.get("doc", ""))}
    for symbol in sorted(helpers & utilities):
        errors.append(f"[分类待核] {symbol}: 同时声明 micro-function: helper 与 utility，必须二选一")
    unclassified = [item for item in selected
                    if item["symbol"] not in utilities and item["symbol"] not in helpers
                    and not re.search(r"_v[0-9]+$", item["name"]) and not item.get("forwarded_to")]
    for item in unclassified:
        errors.append(f"[分类待核] {item['symbol']}: 非版本化函数需明确业务、纯工具或 helper 分类")
    selected = [item for item in selected if item["symbol"] not in utilities and item not in unclassified]
    errors.extend(check_structure(root, selected))
    errors.extend(check_helper_boundary(data, selected, helpers, evidence))
    active_symbols = {item["symbol"] for item in selected}
    production = dict(data)
    production["uses"] = {key: [use for use in values if use["location"]["file"] not in evidence]
                          for key, values in data.get("uses", {}).items()}
    archived = archived_versions(production, selected)
    reachable = active_symbols - archived
    while True:
        added = {target for target, uses in production["uses"].items()
                 if any(use["caller"] in reachable for use in uses)} - reachable - archived
        if not added:
            break
        reachable.update(added)
    for item in declarations:
        if item["symbol"] not in active_symbols:
            continue
        symbol = item["symbol"]
        uses = [use for use in data.get("uses", {}).get(symbol, [])
                if use["location"]["file"] not in evidence and use["caller"] not in archived]
        if re.search(r"_v[0-9]+$", item["name"]):
            allowed = {entry["symbol"] for entry in declarations if entry.get("forwarded_to") == symbol
                       and entry["location"]["file"] == item["location"]["file"]}
            if any(use["caller"] not in allowed for use in uses):
                errors.append(f"[F 版本结构] 实现 {symbol} 被入口以外的调用方引用")
            continue
        callers = {use["caller"] for use in uses if use["caller"] != symbol}
        exempt = re.search(r"exemption:\s*\[?single-caller\]?\s+\S", item.get("doc", ""))
        if len(callers) > 1:
            shared.add(item["name"])
            if not exempt:
                errors.append(f"[A 单一调用方] 入口 {symbol} 被多个生产函数引用: {', '.join(sorted(callers))}")
        if symbol in unverifiable and not exempt:
            errors.append(f"[A 不可核验] 入口 {symbol} 落在接口动态分派或反射范围内，"
                          "静态调用方计数不完整；须登记 // exemption: single-caller <理由> 或提供等价人工证据")
    for name, uses in data.get("globals", {}).items():
        uses = [use for use in uses if use["location"]["file"] not in evidence and use["caller"] not in archived]
        writes = [use for use in data.get("global_writes", {}).get(name, [])
                  if use["location"]["file"] not in evidence and use["caller"] not in archived]
        if writes and any(use["caller"] in reachable for use in uses):
            errors.append(f"[G 函数独立] 包级变量 {name} 存在写入或可能的可变引用逸出")
    return shared, errors
