"""校验审核范围内每个文件的 OCR 应用证据。"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def resolve_bash() -> str:
    """定位可用于执行审核入口的 bash 可执行文件。

    [参数] 无。
    [返回] 可执行 bash 的路径；已知位置都不存在时回退到 PATH 中的 bash 名称。
    最近修改时间：2026-12-15，修复 Windows 下裸 bash 命中 WSL 存根导致校验失败。

    Windows 的 CreateProcess 搜索顺序优先系统目录，裸 "bash" 会命中
    C:/Windows/System32/bash.exe（WSL 存根），即使 PATH 中 Git Bash 在前；
    因此优先使用 Git for Windows 自带的 bash 绝对路径。
    """
    if sys.platform == "win32":
        for candidate in (
            Path(r"C:\Program Files\Git\bin\bash.exe"),
            Path(r"C:\Program Files\Git\usr\bin\bash.exe"),
        ):
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash") or "bash"


def read_ocr_manifest(args: list[str], snippet: str | None) -> dict:
    """复用审核入口获得真实文件范围与已加载规则正文。

    [参数] args 为原审核参数，snippet 为可选片段正文。
    [返回] 文件规则、正文及当前版本快照。
    最近修改时间：2026-12-01，重新采集受审版本与规则。
    """
    # 1. 显式审核重取同一目标，收口审核使用已确认的本轮路径。
    scripts = Path(__file__).resolve().parent
    if args[:1] == ["--"] and len(args) > 1:
        command = [sys.executable, "-X", "utf8", "-B", str(scripts / "load_review_rules.py"), *args]
    elif not args or args[0] in {"worktree", "commit", "range", "code", "snippet"}:
        command = [resolve_bash(), (scripts / "review.sh").as_posix(), *args]
    else:
        raise ValueError("verify 后应提供原审核参数，或 -- 和已确认的文件路径。")
    result = subprocess.run(command, input=None if snippet is None else snippet.encode("utf-8"),
                            stdin=subprocess.DEVNULL if snippet is None else None, capture_output=True)
    if result.returncode != 0:
        reason = result.stderr.decode("utf-8", errors="replace").strip() or str(result.returncode)
        raise ValueError(f"无法取得审核范围和规则：{reason}")

    # 2. 核对完成标记、文件映射和规则正文三者一致。
    output = result.stdout.decode("utf-8").replace("\r\n", "\n")
    _, separator, ledger = f"\n{output}".partition("\n[ocr-files]\n")
    if not separator:
        raise ValueError("审核输出缺少文件规则清单。")
    path_rules = {}
    for row in ledger.split("\n"):
        if row.startswith(("[ocr-rule ", "[ocr-ready]")):
            break
        path, names = row.split("\t", 1)
        path_rules[json.loads(path)] = names.split(", ")
    bodies = dict(re.findall(
        r"^\[ocr-rule ([a-z0-9_]+\.md)\]\n(.*?)^\[/ocr-rule \1\]$",
        ledger,
        flags=re.MULTILINE | re.DOTALL,
    ))
    lines = ledger.rstrip("\n").split("\n")
    ready = f"[ocr-ready] files={len(path_rules)} rules={len(bodies)}"
    if len(lines) < 5 or lines[-5] != ready or {
        rule for names in path_rules.values() for rule in names
    } != bodies.keys():
        raise ValueError("审核文件清单与规则正文不完整。")
    if not re.fullmatch(r"\[ocr-snapshot\] sha256:[0-9a-f]{64}", lines[-4]):
        raise ValueError("审核输出缺少有效快照。")
    if (not lines[-3].startswith("[ocr-required] ") or not lines[-2].startswith("[ocr-limitations] ")
            or not lines[-1].startswith("[ocr-coverage] ")):
        raise ValueError("审核输出缺少版本规则或覆盖限制。")
    required = json.loads(lines[-3][len("[ocr-required] "):])
    limitations = json.loads(lines[-2][len("[ocr-limitations] "):])
    coverage = json.loads(lines[-1][len("[ocr-coverage] "):])
    if not isinstance(required, dict) or not isinstance(limitations, list) or not isinstance(coverage, dict):
        raise ValueError("审核版本规则或覆盖限制格式无效。")
    return {"paths": path_rules, "bodies": bodies, "snapshot": lines[-4].split(" ", 1)[1],
            "required": required, "limitations": limitations, "coverage": coverage}


def check_clauses(checks: object, bodies: dict[str, str]) -> None:
    """确认已用规则和条款来自该文件的实际匹配结果。

    [参数] checks 为规则到条款和核对事实的映射，bodies 为可用规则正文。
    [返回] 无，缺项或规则不符时抛出错误。
    最近修改时间：2026-12-01，验证规则和条款及核对事实。
    """
    if not isinstance(checks, dict) or not checks:
        raise ValueError("缺少所用 OCR 规则及核对条款。")
    # 1. 每份填报的规则必须出现在当前文件的候选映射中。
    for rule, clauses in checks.items():
        if rule not in bodies:
            raise ValueError(f"使用了未匹配的 OCR 规则 {rule!r}。")
        if not isinstance(clauses, dict) or not clauses:
            raise ValueError(f"规则 {rule} 缺少核对条款。")
        # 2. 规则正文提供条款依据，每个条款配一条具体核对事实。
        for clause, observation in clauses.items():
            if not clause.strip() or clause not in bodies[rule]:
                raise ValueError(f"规则 {rule} 未包含条款 {clause!r}。")
            if not isinstance(observation, str) or not observation.strip():
                raise ValueError(f"条款 {clause!r} 缺少具体核对事实。")


def check_file_records(
    source: str, manifest: dict
) -> list[dict]:
    """验证证据输入与实际审核路径一一对应。

    [参数] source 为逐文件 JSON Lines，manifest 为审核范围及规则。
    [返回] 按审核范围顺序返回通过校验的逐文件证据。
    最近修改时间：2026-12-01，验证各版本实际使用的规则。
    """
    path_rules, bodies = manifest["paths"], manifest["bodies"]
    seen = {}
    # 1. 验证每条证据的路径、规则条款和明确结论。
    for number, line in enumerate(source.split("\n"), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or record.keys() != {"path", "checks", "conclusion"}:
                raise ValueError("证据需要 path、checks 和 conclusion 三个字段。")
            path = record["path"]
            if not isinstance(path, str) or path not in path_rules:
                raise ValueError(f"文件 {path!r} 不在审核范围。")
            if path in seen:
                raise ValueError(f"文件 {path!r} 的证据重复。")
            conclusion = record["conclusion"]
            if not isinstance(conclusion, str) or not conclusion.strip():
                raise ValueError("缺少检查结论。")
            if any(note not in conclusion for note in manifest["coverage"].get(path, [])):
                raise ValueError(f"文件 {path!r} 的结论必须说明覆盖限制。")
            required = manifest["required"].get(path, path_rules[path])
            if not isinstance(record["checks"], dict) or set(record["checks"]) != set(required):
                raise ValueError(f"文件 {path!r} 使用未匹配规则或缺少实际版本需要的规则 {required}。")
            check_clauses(record["checks"], {rule: bodies[rule] for rule in required})
        except ValueError as error:
            raise ValueError(f"第 {number} 行证据：{error}") from error
        seen[path] = record
    # 2. 只有全部审核文件都有证据才允许输出成功记录。
    missing = [path for path in path_rules if path not in seen]
    if missing:
        raise ValueError(f"缺少 {len(missing)} 个文件的证据：{json.dumps(missing, ensure_ascii=False)}")
    return [seen[path] for path in path_rules]


def main() -> int:
    """运行校验并将通过后的证据写入工具执行记录。

    [参数] 无，审核参数取自命令行。
    [返回] 通过时返回 0，输入或审核范围不符合要求时返回 2。
    最近修改时间：2026-12-01，校验原始快照与各文件证据。
    """
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        first, separator, records = source.partition("\n")
        metadata = json.loads(first)
        args = sys.argv[1:]
        snippet_mode = args[:1] == ["snippet"]
        fields = {"snapshot", "snippet"} if snippet_mode else {"snapshot"}
        if not isinstance(metadata, dict) or metadata.keys() != fields:
            raise ValueError("首行必须提供审核时的 snapshot；片段审核还需提供 snippet。")
        if not isinstance(metadata["snapshot"], str):
            raise ValueError("审核快照格式无效。")
        snippet = metadata.get("snippet")
        if snippet_mode and not isinstance(snippet, str):
            raise ValueError("片段正文必须是 UTF-8 文本。")
        manifest = read_ocr_manifest(args, snippet)
        if metadata["snapshot"] != manifest["snapshot"]:
            raise ValueError("审核快照已变化，请重新采集并审查受影响内容。")
        if manifest["limitations"]:
            raise ValueError(f"审核范围存在无法绑定的内容：{json.dumps(manifest['limitations'], ensure_ascii=True)}")
        rows = check_file_records(records if separator else "", manifest)
    except (OSError, ValueError) as error:
        print(f"OCR 证据校验失败：{error}", file=sys.stderr)
        return 2
    # 1. 回显经过校验的每行，供审核记录逐文件对账。
    print("[ocr-evidence]")
    print(json.dumps({"snapshot": manifest["snapshot"]}, separators=(",", ":")))
    for row in rows:
        print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
    print(f"[ocr-evidence-ok] files={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
