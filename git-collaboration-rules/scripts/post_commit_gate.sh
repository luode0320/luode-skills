#!/usr/bin/env bash
set -euo pipefail

# [参数] 无
# [返回] 0=python 解释器可用；非 0=缺少 python 工具链
# 最近修改时间: 2027-01-01 02:09:14 统一 python 与 python3 的回退口径
resolve_python() {
  if command -v python >/dev/null 2>&1; then
    echo "python"
    return 0
  fi
  if command -v python3 >/dev/null 2>&1; then
    echo "python3"
    return 0
  fi
  return 1
}

subject="$(git log -1 --pretty=%s)"
body="$(git log -1 --pretty=%B)"

PYTHON_BIN="$(resolve_python)" || {
  echo "BLOCK: 缺少 python 工具链，无法执行标题校验" >&2
  exit 21
}

# 标题闸门：用 Python 标准库正则，避免 rg 缺少 PCRE2 时误判
if ! "$PYTHON_BIN" -B - "$subject" <<'PY'
import re
import sys

pattern = r"^(feat|fix|refactor|style|docs|test|chore|perf|build|ci|revert): \[[^]]*[\u4e00-\u9fa5][^]]*\] .+"
if not re.match(pattern, sys.argv[1]):
    sys.exit(1)
PY
then
  echo "BLOCK: latest subject invalid" >&2
  echo "$subject" >&2
  exit 21
fi

if printf '%s\n' "$body" | rg '\\n' >/dev/null; then
  echo "BLOCK: literal \\n found in commit body" >&2
  exit 22
fi

echo "PASS: post-commit gate"
git log -1 --pretty=%B
git log -1 --pretty=%s
