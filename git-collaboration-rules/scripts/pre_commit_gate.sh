#!/usr/bin/env bash
set -euo pipefail

TITLE="${1:-}"
COMPILE_TIMEOUT="${COMPILE_GATE_TIMEOUT:-600}"

# 编译闸门实现独立成文件，本脚本只做编排。
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/pre_commit_gate_compile.sh"

# [参数] 无
# [返回] 0=python 解释器可用；非 0=缺少 python 工具链
# 最近修改时间: 2026-12-13 22:30:00 统一 python 与 python3 的回退口径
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

if [[ -z "$TITLE" ]]; then
  echo "BLOCK: missing commit title" >&2
  exit 11
fi

# 1) 标题闸门
TITLE_REGEX='^(feat|fix|refactor|style|docs|test|chore|perf|build|ci|revert): \[[^]]*[一-龥][^]]*\] .+'
if ! printf '%s\n' "$TITLE" | rg -P "$TITLE_REGEX" >/dev/null; then
  echo "BLOCK: invalid title format" >&2
  echo "EXPECT: <type>: [中文简要说明] 标题说明" >&2
  exit 12
fi

# 2) 基础格式底线：只检查 staged diff 的空白错误；项目专用格式化检查由 skill 的基础代码核查执行
if ! git diff --cached --check; then
  echo "BLOCK: staged diff has whitespace errors" >&2
  exit 18
fi

# 3) README 必须在改动日志末尾追加本次标题日志
if [[ ! -f README.md ]]; then
  echo "BLOCK: README.md not found at repo root" >&2
  exit 13
fi
LAST_LOG_LINE="$(awk '
  BEGIN { in_section=0; last="" }
  /^##[[:space:]]+改动日志[[:space:]]*$/ { in_section=1; next }
  /^##[[:space:]]+/ && in_section { in_section=0 }
  in_section {
    line=$0
    gsub(/\r$/, "", line)
    if (line ~ /^[[:space:]]*$/) next
    last=line
  }
  END { print last }
' README.md)"
if [[ -z "$LAST_LOG_LINE" ]]; then
  echo "BLOCK: README.md change log section missing or empty" >&2
  exit 14
fi
# Strip timestamp prefix if present (yyyy-MM-dd HH:mm:ss followed by space)
LOG_TITLE="$LAST_LOG_LINE"
if [[ "$LAST_LOG_LINE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ (.+)$ ]]; then
  LOG_TITLE="${BASH_REMATCH[1]}"
fi
if [[ "$LOG_TITLE" != "$TITLE" ]]; then
  echo "BLOCK: README.md last change log entry (title part) does not match this title" >&2
  echo "EXPECT_LAST: $TITLE" >&2
  echo "ACTUAL_LAST: $LOG_TITLE (raw: $LAST_LOG_LINE)" >&2
  exit 14
fi

# 4) Go 测试文件位置扫描：只检查本次提交涉及的新增/修改 *_test.go
if staged_name_only --diff-filter=AM | rg '_test\.go$' | rg -v '^test/' >/dev/null; then
  echo "BLOCK: staged *_test.go must be under root test/" >&2
  staged_name_only --diff-filter=AM | rg '_test\.go$' | rg -v '^test/' >&2 || true
  exit 15
fi

# 5) staged 禁放扫描：internal/service/*.go 根目录直落
if staged_name_only | rg '^internal/service/[^/]+\.go$' >/dev/null; then
  echo "BLOCK: staged file in internal/service/*.go root" >&2
  staged_name_only | rg '^internal/service/[^/]+\.go$' >&2 || true
  exit 16
fi

# 6) 代码项目最基本编译闸门：只要求能编译通过，不替代真实测试与功能验证
if ! compile_gate; then
  echo "BLOCK: baseline compile failed for code project" >&2
  exit 19
fi

# 7) 说明：提交粒度按业务目标划分，代码实现、可执行测试与流程文档可同笔提交；
#    本脚本不再做提交域隔离阻断，落点约束由第 4、5 步继续保护。

# 8) 盘点命令（供证据输出）
git status --short
git diff --cached --stat || true

# 9) 代码规则子门禁：注释头、硬编码、目录落点（规则资产仓库另含字典校验）
#    聚合器按脚本自身目录定位（规则资产随 Skill 分发），不要求业务仓库根目录存在规则目录；
#    被检范围仍取当前业务仓库，聚合器缺失时必须阻断，不得因「脚本找不到」而静默放行。
if [[ ! -f "$SCRIPT_DIR/code_rules_gate.py" ]]; then
  echo "BLOCK: code rules gate script missing" >&2
  exit 20
fi
PYTHON_BIN="$(resolve_python)" || {
  echo "BLOCK: 缺少 python 工具链，无法执行代码规则门禁" >&2
  exit 20
}
if ! "$PYTHON_BIN" -B "$SCRIPT_DIR/code_rules_gate.py" --root . --diff-only; then
  echo "BLOCK: code rules gate failed" >&2
  exit 20
fi

echo "PASS: pre-commit gate"
