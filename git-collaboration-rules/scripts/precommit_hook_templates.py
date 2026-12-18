"""提交前 hook 的脚本模板。

模板正文集中在本模块，`install_precommit_hook.py` 只负责解析生效目录与原子落盘，
避免安装器与钩子正文混在同一个文件里。

Git 的 hook 职责分工：
- `pre-commit`：提交对象写入前触发，git **不传任何参数**，因此只跑不需要标题的检查
  （代码规则子门禁）。
- `commit-msg`：提交信息文件写好后触发，git 传入信息文件路径，因此在这里取标题
  并执行完整提交门禁（标题格式、空白错误、测试落点、服务层落点、编译与代码规则子门禁）。

把两类检查塞进同一个 `pre-commit` hook 会导致标题永远取不到、提交被无条件拦死，
因此按 git 的实际语义拆成两个 hook。

路径口径：钩子正文写入门禁脚本的绝对路径（规则资产随 Skill 分发），
被检仓库不需要存在 `git-collaboration-rules/` 目录也能生效。
"""
from __future__ import annotations

from pathlib import Path

# 安装标记：只认带本标记的钩子文件，避免把用户自建钩子误判为已安装。
MARKER = "# luode-skills code rules gate"

# 规则资产根：本文件位于 <规则资产根>/git-collaboration-rules/scripts/ 下，上溯两级即规则资产根。
RULES_ROOT = Path(__file__).resolve().parents[2]

# 门禁脚本绝对路径：钩子落盘到业务仓库时仍指向规则资产，不依赖业务仓库目录结构。
GATE_SCRIPT = RULES_ROOT / "git-collaboration-rules" / "scripts" / "pre_commit_gate.sh"
CODE_RULES_GATE_SCRIPT = RULES_ROOT / "git-collaboration-rules" / "scripts" / "code_rules_gate.py"


def _shell_path(path: Path) -> str:
    """把绝对路径转成可写进 shell 正文的 POSIX 风格路径。

    [参数] path: 待转换的绝对路径。
    [返回] str: POSIX 风格路径文本。
    最近修改时间：2026-12-14 14:30:00；新增钩子正文的路径格式化。
    """

    # 1. Git Bash 与 POSIX shell 均可识别正斜杠路径。
    return path.as_posix()


# pre-commit hook：git 不传参数，只跑不需要提交标题的代码规则子门禁。
PRE_COMMIT_BODY = f"""#!/usr/bin/env bash
# luode-skills code rules gate
# 由 git-collaboration-rules/scripts/install_precommit_hook.py 生成，请勿手工编辑。
set -euo pipefail

HOOK_ROOT="$(git rev-parse --show-toplevel)"
cd "$HOOK_ROOT"

# 标题相关门禁由 commit-msg hook 负责；此处只跑代码规则子门禁。
# 门禁脚本从规则资产目录加载，被检范围取当前业务仓库。
python -B "{_shell_path(CODE_RULES_GATE_SCRIPT)}" --root . --diff-only
"""

# commit-msg hook：git 传入提交信息文件路径，标题在这里取出并交给完整提交门禁。
COMMIT_MSG_BODY = f"""#!/usr/bin/env bash
# luode-skills code rules gate
# 由 git-collaboration-rules/scripts/install_precommit_hook.py 生成，请勿手工编辑。
set -euo pipefail

HOOK_ROOT="$(git rev-parse --show-toplevel)"
cd "$HOOK_ROOT"

# git 传入提交信息文件路径，首行即提交标题。
MESSAGE_FILE="${{1:-}}"
COMMIT_TITLE=""
if [[ -n "$MESSAGE_FILE" && -f "$MESSAGE_FILE" ]]; then
  COMMIT_TITLE="$(head -n 1 "$MESSAGE_FILE")"
fi

# 标题缺失时按空标题交给门禁判定，不在此处静默放行。
bash "{_shell_path(GATE_SCRIPT)}" "$COMMIT_TITLE"
"""

# 待安装的钩子文件清单：名称与正文一一对应。
HOOK_FILES = (
    ("pre-commit", PRE_COMMIT_BODY),
    ("commit-msg", COMMIT_MSG_BODY),
)


__all__ = ["COMMIT_MSG_BODY", "HOOK_FILES", "MARKER", "PRE_COMMIT_BODY"]
