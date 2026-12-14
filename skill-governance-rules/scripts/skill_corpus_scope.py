#!/usr/bin/env python3
"""按目录名分类 skill。"""
from __future__ import annotations

import re

HUB_SUFFIX = "__skillhub"
NUMERIC = re.compile(r"skill_\d+")


def is_external(directory: str) -> bool:
    """判断目录是否为外部同步件或导入件。"""
    return directory.endswith(HUB_SUFFIX) or bool(NUMERIC.fullmatch(directory))


def classify(directory: str) -> str:
    """返回 local、hub 或 numeric。"""
    if directory.endswith(HUB_SUFFIX):
        return "hub"
    if NUMERIC.fullmatch(directory):
        return "numeric"
    return "local"