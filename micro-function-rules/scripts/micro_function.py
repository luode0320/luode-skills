#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""微函数检查命令入口。"""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from micro_cli import main
from micro_evidence_ast import cleanup_ast_cache
from micro_symbols import cleanup_analyzer

if __name__ == "__main__":
    status = 2
    try:
        status = main()
    finally:
        for cleanup in (cleanup_ast_cache, cleanup_analyzer):
            try:
                cleanup()
            except OSError:
                print("临时分析器清理失败", file=sys.stderr)
                status = 2
    sys.exit(status)
