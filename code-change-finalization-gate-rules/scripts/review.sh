#!/usr/bin/env bash
set -euo pipefail

export GIT_OPTIONAL_LOCKS=0
export GIT_NO_LAZY_FETCH=1
export GIT_NO_REPLACE_OBJECTS=1
export GIT_ALLOW_PROTOCOL=''

# 输出审核范围命令的用法。
# [参数] 无。
# [返回] 向标准输出写入帮助。
# 最近修改时间：2026-12-01，新增按需审核入口。
review_usage() {
  cat <<'USAGE'
用法：bash review.sh [worktree | commit <引用> | range <基线> <终点> | code <路径>... | snippet [文件名]]
审核命令均匹配文件路径并加载对应的 OCR 规则正文。
verify   从标准输入读取 JSON Lines（首行为快照），后接原审核参数或 -- <已确认路径>...
worktree  列出暂存、未暂存和未忽略的未跟踪文件（默认）
commit    列出单个提交相对第一父提交的变更
range     列出连续提交及起止版本间的变更
code      列出指定仓库根相对文件或目录中的代码
snippet   从标准输入读取用户提供的独立代码内容作为审核范围
USAGE
}

# 报告无法确定审核范围的原因。
# [参数] $1 为给调用方的错误消息。
# [返回] 向标准错误输出消息并退出 2。
# 最近修改时间：2026-12-01，新增范围错误提示。
review_error() {
  printf '错误：%s\n' "$1" >&2
  exit 2
}

# 以字面路径和只读配置调用 Git。
# [参数] $@ 为 Git 子命令和参数。
# [返回] Git 的原始退出码。
# 最近修改时间：2026-12-01，禁用 fsmonitor 与分页器。
review_git() {
  git --no-pager -c core.fsmonitor=false -c core.quotePath=false --literal-pathspecs "$@"
}

# 列出差异中的文件与改动类型。
# [参数] $1 为差异子命令，其余参数为选项和已解析对象 ID。
# [返回] Git 差异命令的退出码。
# 最近修改时间：2026-12-01 18:35:35，包含子模块工作树状态。
review_diff() {
  local operation="$1"
  shift
  review_git "$operation" --name-status -z --no-relative --no-color --no-ext-diff --no-textconv \
    --ignore-submodules=none "$@" --
}

# 将用户指定的引用解析为本地提交 ID。
# [参数] $1 为提交引用。
# [返回] 输出完整提交 ID，解析失败时退出 2。
# 最近修改时间：2026-12-01，先校验引用再构造差异参数。
resolve_review_commit() {
  review_git rev-parse --verify --end-of-options "$1^{commit}" 2>/dev/null ||
    review_error '提交引用无效或所需对象在本地不可用。'
}

# 列出单个提交相对第一父提交的文件差异。
# [参数] $1 为已解析的目标提交 ID。
# [返回] 输出目标、基线和文件状态，父提交缺失时返回错误。
# 最近修改时间：2026-12-01，区分根提交、合并提交和浅克隆边界。
review_commit() {
  local commit_record parent_line parent_id

  # 1. 从对象头读取真实首父，以识别浅克隆中缺少父对象的提交。
  commit_record=$(review_git cat-file commit "$1")
  parent_line=${commit_record#*$'\n'}
  parent_line=${parent_line%%$'\n'*}
  printf '\0[commit]\0%s\0' "$1"

  # 2. 确认基线后列出文件差异。
  if [[ "$parent_line" != 'parent '* ]]; then
    printf '\0[base]\0(empty tree)\0\0[changes]\0'
    review_diff diff-tree --root --no-commit-id -r --find-renames "$1"
    return
  fi
  parent_id=$(resolve_review_commit "${parent_line#parent }" 2>/dev/null) ||
    review_error '第一父提交在本地不可用，无法审核此提交的差异。'
  printf '\0[base]\0%s\0\0[changes]\0' "$parent_id"
  review_diff diff --find-renames "$parent_id" "$1"
}

# 采集带分组的范围记录，保留 Git 路径的原始分隔符。
# [参数] $@ 为已验证的审核目标参数。
# [返回] 以 NUL 分隔的范围记录，仅在采集成功时写入结束标记。
# 最近修改时间：2026-12-01，按同一份文件范围匹配 OCR 规则。
review_scope() {
  case "$mode" in
    commit)
      local commit_id
      commit_id=$(resolve_review_commit "$1")
      review_commit "$commit_id"
      ;;
    range)
      local base_id tip_id
      # 1. 固定起止版本并确认存在连续的祖先范围。
      base_id=$(resolve_review_commit "$1")
      tip_id=$(resolve_review_commit "$2")
      review_git merge-base --is-ancestor "$base_id" "$tip_id" ||
        review_error '基线须是终点的祖先，且祖先链须在本地可用。'
      # 2. 先列出用于问题归属的提交，再列出整个范围的差异。
      printf '\0[base]\0%s\0\0[tip]\0%s\0\0[commits]\0' "$base_id" "$tip_id"
      review_git rev-list --reverse --topo-order "$base_id..$tip_id" | tr '\n' '\000'
      printf '\0[changes]\0'
      review_diff diff --find-renames "$base_id" "$tip_id"
      ;;
    worktree)
      # 1. 将索引和工作树的改动分开，保留两层中互相抵消的修改。
      printf '\0[staged]\0'
      review_diff diff --cached --find-renames
      printf '\0[unstaged]\0'
      review_diff diff-files --no-renames
      # 2. 只枚举 Git 未忽略的未跟踪文件。
      printf '\0[untracked]\0'
      review_git ls-files --others --exclude-standard -z | review_file_paths
      ;;
    code)
      review_code_ancestors "$@"
      printf '\0[code]\0'
      review_git ls-files --cached --others --exclude-standard --deduplicate --error-unmatch -z -- "$@" | review_file_paths
      ;;
    snippet)
      printf '\0[snippet]\0%s\0' "${1:-片段}"
      ;;
  esac
  printf '\0[scope-end]\0'
  [[ "$mode" != snippet ]] || cat
}

# 拒绝将未跟踪的嵌套 Git 仓库当作普通文件。
# [参数] 标准输入为 NUL 分隔的 Git 路径。
# [返回] 原样输出普通路径，遇到嵌套仓库时退出 2。
# 最近修改时间：2026-12-01，提示独立审核的范围限制。
review_file_paths() {
  local path quoted
  while IFS= read -r -d '' path; do
    if [[ "$path" == */ && ( -e "${path}.git" || -L "${path}.git" ) ]]; then
      printf -v quoted '%q' "$path"
      review_error "未跟踪的嵌套 Git 仓库 $quoted 需要进入该仓库独立审核。"
    fi
    printf '%s\0' "$path"
  done
}

# 检查指定文件所在的未跟踪嵌套仓库。
# [参数] $@ 为用户指定的仓库根相对路径。
# [返回] 遇到嵌套仓库时退出 2。
# 最近修改时间：2026-12-01，覆盖嵌套仓库内的指定文件。
review_code_ancestors() {
  local path
  for path in "$@"; do
    while [[ "$path" == */* ]]; do
      path=${path%/*}
      [[ -z "$path" || "$path" == '.' ]] && break
      if [[ -e "$path/.git" || -L "$path/.git" ]]; then
        review_git ls-files --others --exclude-standard -z -- "$path" | review_file_paths >/dev/null
      fi
    done
  done
}

mode=${1-worktree}
if (( $# > 0 )); then
  shift
fi

case "$mode" in
  --help|-h) review_usage; exit 0 ;;
  verify) ;;
  snippet) (( $# <= 1 )) || review_error 'snippet 仅接受一个用于匹配规则的文件名。' ;;
  commit) (( $# == 1 )) || review_error 'commit 需要一个提交引用。' ;;
  range) (( $# == 2 )) || review_error 'range 需要基线和终点。' ;;
  worktree) (( $# == 0 )) || review_error 'worktree 无需参数。' ;;
  code) (( $# > 0 )) || review_error 'code 需要至少一个文件或目录。' ;;
  *) review_error '审核模式无效，运行 --help 查看用法。' ;;
esac

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python_bin=$(command -v python3 || command -v python) || review_error '加载 OCR 规则需要 Python 3。'
if [[ "$mode" == verify ]]; then
  exec "$python_bin" -X utf8 -B "$script_dir/check_review_evidence.py" "$@"
fi
if [[ "$mode" != snippet ]]; then
  command -v git >/dev/null || review_error '需要安装 Git。'
  if [[ "$mode" == worktree || "$mode" == code ]]; then
    repo_root=$(review_git rev-parse --show-toplevel 2>/dev/null) ||
      review_error '请在目标 Git 工作树中运行。'
    cd -- "$repo_root"
  else
    review_git rev-parse --git-dir >/dev/null 2>&1 ||
      review_error '请在目标 Git 仓库中运行。'
  fi
fi

review_scope "$@" | "$python_bin" -X utf8 -B "$script_dir/load_review_rules.py"
