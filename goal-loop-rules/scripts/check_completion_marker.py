#!/usr/bin/env python3
"""goal-loop-rules: check_completion_marker.py

检测 worker 输出中是否包含完成标记。

用法:
    python check_completion_marker.py --text <worker_output_text> --marker <marker_string>
    python check_completion_marker.py --file <output_file_path> --marker <marker_string>
    python check_completion_marker.py --text <text> --marker <marker> --mode regex

输出: {"found": true/false, "marker": "...", "position": N, "evidence": "..."}
"""

import argparse
import json
import re
import sys


# 精确匹配完成标记，返回命中位置与上下文证据。
def check_exact(text, marker):
    """精确匹配完成标记，返回命中位置与上下文证据。

    [参数] text: worker 输出全文；marker: 待匹配的完成标记原文。
    [返回] dict: found/marker/position/evidence 四项结果。
    最近修改时间：2026-12-09 03:00:00；补函数头元信息，脚本归属名改为 goal-loop-rules。
    """
    pos = text.find(marker)
    if pos >= 0:
        # 提取上下文
        start = max(0, pos - 40)
        end = min(len(text), pos + len(marker) + 40)
        evidence = text[start:end]
        return {"found": True, "marker": marker, "position": pos, "evidence": evidence.strip()}
    return {"found": False, "marker": marker, "position": -1, "evidence": ""}


# 按正则匹配完成标记，匹配失败时把异常信息一并返回。
def check_regex(text, marker):
    """按正则匹配完成标记，匹配失败时把异常信息一并返回。

    [参数] text: worker 输出全文；marker: 正则表达式原文。
    [返回] dict: found/marker/position/evidence，正则非法时附 error。
    最近修改时间：2026-12-09 03:00:00；补函数头元信息。
    """
    try:
        pattern = re.compile(marker, re.DOTALL)
        match = pattern.search(text)
        if match:
            start = max(0, match.start() - 40)
            end = min(len(text), match.end() + 40)
            evidence = text[start:end]
            return {"found": True, "marker": marker, "position": match.start(), "evidence": evidence.strip()}
        return {"found": False, "marker": marker, "position": -1, "evidence": ""}
    except re.error as e:
        return {"found": False, "marker": marker, "position": -1, "evidence": "", "error": str(e)}


# 解析命令行参数并输出 JSON 匹配结果。
def main():
    """解析命令行参数并输出 JSON 匹配结果。

    [参数] 无：全部参数来自命令行。
    [返回] 无：结果直接打印到标准输出。
    最近修改时间：2026-12-09 03:00:00；补函数头元信息与 argparse 描述。
    """
    parser = argparse.ArgumentParser(description="goal-loop-rules: completion marker checker")
    parser.add_argument("--text", default=None, help="worker output text (inline)")
    parser.add_argument("--file", default=None, help="path to worker output file")
    parser.add_argument("--marker", required=True, help="completion marker to search for")
    parser.add_argument("--mode", default="exact", choices=["exact", "regex"], help="match mode (default: exact)")
    args = parser.parse_args()

    text = args.text
    if args.file:
        with open(args.file, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()

    if not text:
        print(json.dumps({"found": False, "marker": args.marker, "position": -1, "evidence": "", "error": "no input text"}))
        sys.exit(0)

    if args.mode == "regex":
        result = check_regex(text, args.marker)
    else:
        result = check_exact(text, args.marker)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
