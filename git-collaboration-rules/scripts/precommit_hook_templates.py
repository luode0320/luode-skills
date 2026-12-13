"""提交前 hook 的脚本模板。

模板正文集中在本模块，`install_precommit_hook.py` 只负责解析生效目录与原子落盘，
避免安装器与钩子正文混在同一个文件里。

Git 的 hook 职责分工：
- `pre-commit`：提交对象写入前触发，git **不传任何参数**，因此只跑不需要标题的检查
  （代码规则子门禁）。
- `commit-msg`：提交信息文件写好后触发，git 传入信息文件路径，因此在这里取标题
  校验标题格式与 README 改动日志一致性。

把两类检查塞进同一个 `pre-commit` hook 会导致标题永远取不到、提交被无条件拦死，
因此按 git 的实际语义拆成两个 hook。
"""
from __future__ import annotations

# 安装标记：只认带本标记的钩子文件，避免把用户自建钩子误判为已安装。
MARKER = "# luode-skills code rules gate"

# pre-commit hook：git 不传参数，只跑不需要提交标题的代码规则子门禁。
PRE_COMMIT_BODY = """#!/usr/bin/env bash
# luode-skills code rules gate
# 由 git-collaboration-rules/scripts/install_precommit_hook.py 生成，请勿手工编辑。
set -euo pipefail

HOOK_ROOT="$(git rev-parse --show-toplevel)"
cd "$HOOK_ROOT"

# 标题与 README 日志比对由 commit-msg hook 负责；此处只跑代码规则子门禁。
python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only
"""

# commit-msg hook：git 传入提交信息文件路径，标题校验在这里进行。
COMMIT_MSG_BODY = """#!/usr/bin/env bash
# luode-skills code rules gate
# 由 git-collaboration-rules/scripts/install_precommit_hook.py 生成，请勿手工编辑。
set -euo pipefail

HOOK_ROOT="$(git rev-parse --show-toplevel)"
cd "$HOOK_ROOT"

# git 传入提交信息文件路径，首行即提交标题。
MESSAGE_FILE="${1:-}"
COMMIT_TITLE=""
if [[ -n "$MESSAGE_FILE" && -f "$MESSAGE_FILE" ]]; then
  COMMIT_TITLE="$(head -n 1 "$MESSAGE_FILE")"
fi

# 标题缺失时按空标题交给门禁判定，不在此处静默放行。
bash git-collaboration-rules/scripts/pre_commit_gate.sh "$COMMIT_TITLE"
"""

# 待安装的钩子文件清单：名称与正文一一对应。
HOOK_FILES = (
    ("pre-commit", PRE_COMMIT_BODY),
    ("commit-msg", COMMIT_MSG_BODY),
)


__all__ = ["COMMIT_MSG_BODY", "HOOK_FILES", "MARKER", "PRE_COMMIT_BODY"]
