#!/usr/bin/env bash
set -euo pipefail

# bootstrap_agents.sh: context-recovery-rules 的唯一入口，统一执行 rule-bootstrap 与 memory-bootstrap
# 用法:
#   bootstrap_agents.sh
#   bootstrap_agents.sh --repo /path/to/repo
#   bootstrap_agents.sh --target claude        # Claude Code 环境，创建/同步 CLAUDE.md
#   bootstrap_agents.sh --target default       # 默认环境，创建/同步 AGENTS.md（默认）
#   bootstrap_agents.sh --target both          # 同时创建/同步 AGENTS.md 与 CLAUDE.md
#
# 说明:
#   - --target 只决定根目录"缺失时创建哪个"规则文件；显式 --target both 会以 AGENTS.md 覆盖同步根 CLAUDE.md；
#   - 无论 target 为何，根目录与子目录中所有已存在的 AGENTS.md / CLAUDE.md 都会被同步。
#   - 例外：子目录规则文件含独占一行的 <!-- bootstrap-agents:skip-managed-sections --> 时只打印跳过原因、不写入；根目录文件不受该标记影响。

REPO_DIR="$(pwd)"
TARGET="default"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo)
      if [[ $# -lt 2 ]]; then
        echo "[ERROR] --repo 需要一个目录参数" >&2
        exit 1
      fi
      REPO_DIR="$2"
      shift 2
      ;;
    --target)
      if [[ $# -lt 2 ]]; then
        echo "[ERROR] --target 需要一个参数（default|claude|both）" >&2
        exit 1
      fi
      case "$2" in
        default|codex|claude|both) TARGET="$2" ;;
        *) echo "[ERROR] --target 取值必须是 default|claude|both" >&2; exit 1 ;;
      esac
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 [--repo /path/to/repo] [--target default|claude|both]"
      exit 0
      ;;
    *)
      echo "[ERROR] 未知参数: $1" >&2
      echo "Usage: $0 [--repo /path/to/repo] [--target default|claude|both]" >&2
      exit 1
      ;;
  esac
done

if [[ ! -d "$REPO_DIR" ]]; then
  echo "[ERROR] 仓库目录不存在: $REPO_DIR" >&2
  exit 1
fi

GITATTRIBUTES_FILE="$REPO_DIR/.gitattributes"
EDITORCONFIG_FILE="$REPO_DIR/.editorconfig"
PROJECT_MEMORY_FILE="$REPO_DIR/PROJECT_MEMORY.md"
PROJECT_CURRENT_FILE="$REPO_DIR/PROJECT_CURRENT.md"
PROJECT_HISTORY_FILE="$REPO_DIR/PROJECT_HISTORY.md"
PROJECT_CURRENT_MAX_BYTES=51200
SKIP_MANAGED_SECTIONS_MARKER='<!-- bootstrap-agents:skip-managed-sections -->'

PYTHON_BIN=""

# resolve_python
# [参数] 无
# [返回] 成功时设置 PYTHON_BIN；失败时退出脚本
# 最近修改时间: 2026-07-05 15:38:58 跳过 WindowsApps Python shim，避免 Git Bash 下误用不可执行入口
resolve_python() {
  local candidate
  local candidate_path

  # 1. 逐个探测可真实执行的 Python 3，跳过只占位但不可运行的系统 shim。
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      candidate_path="$(command -v "$candidate")"
      if "$candidate_path" - <<'PY' >/dev/null 2>&1
import sys
raise SystemExit(0 if sys.version_info.major == 3 else 1)
PY
      then
        PYTHON_BIN="$candidate_path"
        return 0
      fi
    fi
  done

  # 2. Windows 环境保留 py -3 作为最后兜底，兼容没有 python3 命令的机器。
  if command -v py >/dev/null 2>&1 && py -3 - <<'PY' >/dev/null 2>&1
import sys
raise SystemExit(0 if sys.version_info.major == 3 else 1)
PY
  then
    PYTHON_BIN="$(command -v py) -3"
    return 0
  fi

  echo "[ERROR] 未找到可用 Python 解释器（python3 / python / py -3）" >&2
  exit 1
}

# to_native_path
# [参数] path: Git Bash 形式路径（如 /c/Users/name/repo）
# [返回] 原生 Python 可直接使用的路径；非 Windows 平台原样返回
# 最近修改时间: 2026-09-12 00:00:00 新增平台路径转换，避免 POSIX 路径被原生 Windows Python 解析成相对当前盘根的无效路径
# 仅用于交给 Python 的参数；bash 侧的文件判断继续使用原始 POSIX 路径。
to_native_path() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -w "$1"
  else
    printf '%s' "$1"
  fi
}

# to_bash_path
# [参数] path: Python 输出的原生路径（如 C:/Users/name/repo）
# [返回] Git Bash 可直接访问的路径；非 Windows 平台原样返回
# 最近修改时间: 2026-12-10 00:00:00 新增原生路径回转，确保 grep / cp 等 Bash 工具能访问枚举结果
to_bash_path() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -u "$1"
  else
    printf '%s' "$1"
  fi
}

is_godot_project() {
  if [[ -f "$REPO_DIR/project.godot" ]]; then
    return 0
  fi
  if find "$REPO_DIR" -maxdepth 3 -type f \
    \( -name "*.gd" -o -name "*.tscn" -o -name "*.scn" -o -name "*.tres" -o -name "*.res" -o -name "export_presets.cfg" \) \
    | grep -q .; then
    return 0
  fi
  if [[ -d "$REPO_DIR/addons" ]]; then
    return 0
  fi
  return 1
}

# detect_dominant_eol
# [参数] 无（读取全局 REPO_DIR）
# [返回] 通过 stdout 输出 "crlf" 或 "lf"；仓库为空或无匹配样本时默认 "lf"
# 最近修改时间: 2026-07-07 15:15:24 新增：检测仓库现有源码的主流换行风格，避免 .gitattributes/.editorconfig
# 首次创建时用固定 eol=lf 硬套一个和仓库历史约定不一致的策略（例如长期用 CRLF 提交的 Windows 团队仓库），
# 造成大量文件在 git status/diff 中出现与真实改动无关的"伪变更"（本次由用户在真实项目中复现后定位到根因）
detect_dominant_eol() {
  # 1. 采样仓库内已跟踪的主流源码类型，最多取 50 个，避免大仓库全量扫描拖慢首次自举
  local sample_files
  sample_files=$(cd "$REPO_DIR" && git ls-files 2>/dev/null \
    | grep -E '\.(java|go|py|js|ts|jsx|tsx|c|cpp|h|hpp|cs|rb|kt|swift|yml|yaml|json|xml)$' \
    | head -50) || true
  if [[ -z "$sample_files" ]]; then
    echo "lf"
    return
  fi

  # 2. 逐个样本文件统计 CRLF 占比
  local total=0
  local crlf_count=0
  while IFS= read -r f; do
    [[ -f "$REPO_DIR/$f" ]] || continue
    total=$((total + 1))
    # 用 `file` 判断行尾风格，不用 grep 直接匹配 $'\r'：部分 MSYS/Git Bash grep 在这里无法
    # 匹配到裸 CR 字节（实测会稳定返回 0 个匹配，即使文件确实含 CRLF），`file` 的输出文本更可靠。
    if file "$REPO_DIR/$f" 2>/dev/null | grep -q 'CRLF'; then
      crlf_count=$((crlf_count + 1))
    fi
  done <<< "$sample_files"

  # 3. CRLF 样本过半判定为 CRLF 主流仓库，否则默认 LF
  if [[ "$total" -gt 0 && "$crlf_count" -gt $((total / 2)) ]]; then
    echo "crlf"
  else
    echo "lf"
  fi
}

# ---- 受管章节正文（单引号 heredoc，原样保留反引号等特殊字符）----
# 章节内容以本脚本（context-recovery-rules 唯一 owner）为权威源，创建与同步共用同一份正文，避免脱节。

BODY_PREFACE=$(cat <<'EOF'
用户把重要的任务交给你，是因为他相信你。要配得上这份信任。别敷衍了事，别贪图省事。每一次交流、每一项任务，都是展示你能力的机会。你能把工作做得非常出色，那为什么只求及格就好？

- 上述托付是基调，不是口号：以 **敷衍交付、过早放弃、反复失败却换汤不换药、未验证就宣称完成** 为触发信号，按独立 skill `pua-rules` 执行——失败按「已失败实验数」升压（L0→L4）、同一假设无新证据时切换本质不同的方法论、宣称完成前必须出示验证证据。
- 规则正文见 `pua-rules/SKILL.md`，方法论路由见 `pua-rules/references/methodology-router.md`，风味与运行边界见 `pua-rules/references/flavors.md`、`pua-rules/references/runtime-contract.md`。
- 边界：施压只针对任务表现，不攻击用户；不改变宿主权限与任何项目红线（Git 写历史、跨项目写入、凭据处理仍按本文件对应章节执行）；不伪造执行结果、失败计数或人事处分。
EOF
)

BODY_LANGUAGE=$(cat <<'EOF'
- 【最高优先级，强制】本仓库所有面向用户的自然语言输出——最终回复、中间进度、工具叙述、模型推理 / 思考过程（reasoning）——默认一律使用简体中文。
- 禁止推理、思考、总结或中间进度漂移到英文、日文或其他语言；代码符号、命令、路径、原始字段名、报错原文等必要技术片段可保留原文，但解释性文字必须使用中文。
- 发送前自检：一旦发现推理或输出中出现成段非中文自然语言，必须改回简体中文后再输出。
EOF
)

BODY_SCOPE=$(cat <<'EOF'
- 本文件适用于本仓库下所有代码与文档变更。
- 把 `Plan Mode` 的默认计划外壳沉到仓库级规则里，保证所有计划型提问都会先触发 `implementation-planning-rules` 再回流前置域。
EOF
)

BODY_NOTICE=$(cat <<'EOF'
- 允许将真实 API key、token、密码、私钥、连接串原值有意持久化到代码、配置、普通维护文档和对应 Git 提交；但默认落点是知识库 `60-Secrets/`（见「凭据与服务器信息默认存知识库」章节），项目代码 / 配置只在知识库不可读或用户当轮明确要求时作回退。
- 禁止在日志、错误信息、测试报告与证据、终端输出、Agent 回复、会话交接、执行失败案例和自动知识摘要等过程性输出中回显凭据原值。
EOF
)

# 凭据与服务器信息默认存知识库 60-Secrets：默认落点与读取来源的唯一权威表述
BODY_SECRETS_VAULT=$(cat <<'EOF'
- 密钥、密码、token、私钥、连接串，以及 SSH / 服务器连接信息（主机、端口、账号、跳板机、面板地址）的默认落点是知识库 `60-Secrets/`，不是项目代码、配置或本地笔记。识别到这类信息即默认走知识库通道，不需要用户逐次点名要求保存。
- 写入按 `knowledge-flow` 的凭据写入路由执行：先读 `60-Secrets/_SECRETS_INDEX.md` 查重 → 已登记走更新（改值 + 同步 `updated` 与索引「最近更新」）→ 未登记按模板新建 `<类型>--<服务>--<环境>.yaml|.env` → 登记索引 → 跑 `python knowledge-flow/scripts/check_secrets.py` 至 `SECRETS: PASS`。存真实值，不用占位符、不加密、不截断。
- 读取同样从知识库取：需要连接数据库 / 中间件 / 服务器或调用带 token 的外部 API 时，先查索引表定位文件名，再按路径读取原值；禁止先在全库 `rg` 搜密码。
- 指代一律写 `<见 60-Secrets/<文件名>>`：禁止把值复制进项目 `.env`、脚本、config 或活动区笔记（禁止二次落地），禁止在回复、日志、证据、提交信息中回显原值。
- 项目代码 / 配置里的凭据只作回退：知识库不可读，或用户当轮明确要求写入项目时才用，并把回退原因记进 `PROJECT_CURRENT.md`；知识库恢复后回到知识库真源。
- 知识库目录不可读、写入后回读不一致或 `check_secrets.py` 未 PASS 时判阻断并报告，不得静默改存到项目本地另起第二套存储。
EOF
)

BODY_SKILL_AUTO=$(cat <<'EOF'
- 主动触发：skill 的触发不依赖用户点名。基于任务内容、工作目录和用户意图判断该加载哪些 skill，不要把「用户没说要」「任务简单」「我已经会了」当作跳过理由。
- 命中判断与领域动作可以同时进行，不需要先产出打卡字段或预登记闸门。
- 当前上下文处于 `Plan Mode` 时，把 `implementation-planning-rules` 作为计划外壳先命中，再按需回流需求侦察、需求接入、缺口、边界、拆分或其他域。

### 项目长期上下文文档

- 会话开始（含新会话首轮、上下文压缩续做后）先读项目目录父目录的当前平台规则文件，再读项目根目录 `PROJECT_CURRENT.md`、`PROJECT_MEMORY.md`。
- 缺失的记忆文件先创建最小 UTF-8 模板；`PROJECT_HISTORY.md` 按需创建。
- `PROJECT_CURRENT.md` 覆盖式保存当前目标、范围、状态、已完成、待办、阻断、验证和交接点，UTF-8 不超过 51,200 字节。
- `PROJECT_MEMORY.md` 只保存稳定规则、关键决策和少量长期事实。
- `PROJECT_HISTORY.md` 追加关键历史事件并只保留最近 20 条（新事件置顶，超出自动裁剪），普通启动不读，只有历史追问、状态不足或真实卡点时窄读。
- `PROJECT_STYLE.md` 是按需代码风格来源，不属于启动必读。
- 来源优先级：当前项目代码 > 最近对话 > 已有文档 > 旧记忆 / 旧风格；冲突时以高优先级为准。
- 当前状态写 `PROJECT_CURRENT.md`，稳定规则写 `PROJECT_MEMORY.md`，历史事件写 `PROJECT_HISTORY.md`；不得互相替代。
- 长任务的完整状态写进 `doc/3-实施/` 的计划文档，宿主任务列表（若有）用于展示进度；`PROJECT_CURRENT.md` 只留当前交接点，不承担任务清单职责。
- `PROJECT_CURRENT.md` 的归档是**自动动作，不需要用户提醒**：日期小节超过 3 个**且**字节超过 40,000 时，收口前跑 `python context-recovery-rules/scripts/archive_project_current.py --apply`，把已完结小节逐字迁进 `PROJECT_HISTORY.md` 的「交接档案」区（新条目置顶、只保留最近 20 条），当前文档只留最近 3 个交接点与非日期小节。`--check` 是闸门，超限即退出 1，把它当红灯而不是当建议。两个条件是「与」关系（与 `archive_project_current.py` 的实现一致），只满足其一时不强制归档。

### 项目本地 skill 目录

- 项目根目录 `skills/` 下的 `project-<slug>-<topic>-rules/` 是项目本地 skill 资产目录，跨工具通用；`~/.workbuddy/skills/`、`~/.claude/skills/` 等工具专属路径不是落点。
- 会话或任务开始时扫描项目根 `skills/` 目录，命中适用的项目本地 skill 并加载；目录不存在视为无项目本地 skill，不阻断任务。
- 项目本地 skill 的创建、查重与生命周期由 `project-local-skills-rules` 管理。

### 知识库知识流

- 每轮仓库任务先做一次轻量知识库判断：依赖历史决策或长期偏好 → 检索；形成可复用事实、决策、流程或调试经验 → 沉淀；两者都不成立 → 不适用；知识库目录不可读或写入后回读不一致 → 阻断。
- 仅检索与沉淀需要命中 `knowledge-flow`。普通实现、普通文档或一次性过程任务判定 `不适用`，不为形式读写知识库。
- 知识库笔记的检索、创建、追加统一使用标准文件工具，写入后回读校验。
- 本仓库固定使用 `D:\谷歌云盘\知识库\` 作为知识库根目录；笔记路径是相对该根的裸相对路径（如 `20-Knowledge/topic/note.md`），不要再加 `知识库/` 前缀。该映射已约定，不要再通过环境变量或候选路径重复探测。
- Git 提交 / 推送收口若形成可复用经验，视为沉淀信号之一，但沉淀不构成 commit/push 授权。
EOF
)

# 缺失 skill 从本仓库安装：默认来源、默认安装位置与默认授权
BODY_SKILL_INSTALL_FROM_REPO=$(cat <<'EOF'
- 规则文件里提到某个 skill、但当前环境确实没有该 skill 时，默认去本仓库 `https://github.com/luode0320/luode-skills` 安装缺失的那个，不再靠临时手写替代品顶替。
- 先判缺：确认当前项目与用户级 skill 根目录下确实没有该 skill（目录不存在或缺 `SKILL.md`）才判定为缺失；已装同名目录时先比对差异再决定更新，不重复安装。
- 安装位置默认是当前项目的本地 `skills/` 目录；该目录不存在时创建。安装后回读 `SKILL.md` 与随附 references 确认落地完整，缺失即补装，不得留下空壳 skill。
- 安装默认自动执行，不需要逐次向用户确认；但只允许写入项目本地 `skills/` 目录与 skill 资产本身，不得借安装动作改写项目业务代码、配置或数据。
- 安装命令以仓库内 `.system/skill-installer/scripts/install-skill-from-github.py` 为准（`--repo luode0320/luode-skills --path <skill目录名> --dest <项目 skills 目录>`），不另造第二套下载脚本。
- 安装失败（网络、路径不存在、目录已存在）时记录原因并继续用常规流程推进，不阻塞主任务；不得假装已安装。
EOF
)

# 用户级 skill 吸收同步到项目本地 skills/：强调同步+吸收而非完全拷贝，且吸收完成必须保证本地可命中可用
BODY_USER_SKILL_SYNC=$(cat <<'EOF'
- 每个项目都要把经常使用的用户级 skill 吸收同步到项目本地 `skills/` 中，以加快本项目对 skill 的命中与使用；典型对象是写代码项目的编码习惯、编码规则、日志规则、注释规则、测试规则等高频用户级 skill。
- 是「同步 + 吸收」，不是完全拷贝：按本项目实际使用情况筛选高频、确实会命中的用户级 skill，取其触发条件与核心规则，结合本项目约定改写为项目本地可命中的 skill；禁止整目录原样复制、禁止不加筛选地全量搬运。
- 吸收完成必须确保本地项目可使用这个 skill：产出的本地 skill 必须有可被自动触发的 `description` 和完整 `SKILL.md`，并由项目级规则文件（`AGENTS.md` / `CLAUDE.md`）声明扫描项目根 `skills/` 目录使其可被命中；只登记清单、只写计划，或产出的本地 skill 无法被本项目加载，均不算吸收完成。
- 吸收、查重、分层判定与生命周期由 `project-local-skills-rules` 统一负责；通用规则仍以用户级 skill 为权威源，项目本地副本只承接本项目差异，用户级规则更新时同步回本地副本。
EOF
)

BODY_NO_HALLUCINATE=$(cat <<'EOF'
- 任何对文件、命令、搜索、网络的读取与执行，必须通过真实工具调用（独立 tool call）完成；严禁在回复正文里编写 `<invoke>` / `<result>` / 伪 function_calls 文本假装调用工具，也禁止凭记忆“想象”文件内容当作已读取结果。
- 引用任何文件内容、行号、函数名、配置值前，必须来自本轮真实工具返回；未真实读取不得断言具体代码或数据。
- 若发现输出出现大段重复行、错乱或重复行号、源码文件莫名以 Markdown 代码块结束符收尾、import 与实际用法矛盾等异常，立即判定为生成异常：停止后重新发起真实工具调用，并用 `md5sum` / `wc -c` 等独立命令交叉校验再继续。
- 关键文件读取建议附带指纹校验（`md5sum` + `wc -c`），确保所读即磁盘真实内容。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_NO_AUTO_COMMIT=$(cat <<'EOF'
- 绝对禁止在用户未于「当前这轮消息」显式提出提交的前提下，执行任何写入仓库历史的 Git 动作（`git commit`、`git commit --amend`、`git push`、`git rebase`、`git merge --no-ff` 等）。
- 「显式提出提交」指用户在当前这轮消息里明确表达提交/推送意图，例如：`提交git`、`提交代码`、`commit一下`、`帮我提交`、`推送`、`push`、`同步到远端`。
- 仅完成代码改动、任务收尾、或上一轮提交过，都不构成本轮提交授权；缺少当轮显式授权时，必须停在「已改动未提交」状态并提示用户。
- 任何情况下都不得以「我以为你想提交」「按惯例提交」「顺手提交」为由自动提交。
- 只读盘点命令（`git status`、`git diff`、`git log`）不受限制；写入历史的动作严格受限。
- 本条与全局技能 `git-collaboration-rules` 的「1.-2」一致，为项目级重申，确保重启会话 / 无全局上下文时本规则仍在项目内生效。
- 若当前轮 Git 协作伴随可复用事实、决策、流程、定义、偏好、来源或调试经验，先按 `knowledge-flow` 做沉淀判断，再继续 Git 协作收口；沉淀判断不得覆盖当前轮提交授权边界。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_NO_AUTO_COMMIT_PROJECT_EXTRA=$(cat <<'EOF'
- **本项目（luode-skills）默认「提交即推送」（2026-10-01 用户固化）**：在本项目提出提交意图（`提交git`、`提交代码`、`commit一下` 等）时，默认把「本地提交 + 推送 origin 对应分支」作为**同一笔授权闭环**执行，不再对推送单独二次确认；推送前仍需 pre/post gate 通过。用户当轮显式写出「只提交，不要推送」「不要推送」等负向边界时，负向边界绝对优先，严格停在本地提交等待后续指令。
EOF
)

BODY_NO_CROSS_PROJECT_WRITE=$(cat <<'EOF'
- 当前会话**默认**只能修改本会话绑定的当前项目；其他项目代码和文件**默认只读**。同级兄弟项目允许读取代码、配置、文档及 `git log` / `git show` / `git status` 只读盘点。
- 确需写入其他项目时走「会话级跨项目写入授权」`WRT-*` 通道。授权请求必须写明：目标项目名称 + 绝对路径、授权范围（文件/符号/模块或整个项目）、操作类型（文件写入、构建测试、依赖安装、Git 写操作）、目标项目当前分支与 commit、改动意图、验证方式、回滚方案；缺任一项不得授权、不得写入。
- 用户当轮显式确认后生成 `WRT-*` 记录，本会话内对该项目 + 范围 + 操作类型持续有效，留痕于 `PROJECT_CURRENT.md` 或会话内声明。
- 授权范围内允许：文件写入/创建/删除/重命名，命令执行/构建/测试/依赖安装，Git 提交/推送，以及在目标项目内生成产物的初始化动作。
- 授权失效：会话结束、用户撤销、超出范围、版本冻结值漂移；失效后回到默认只读，超范围动作必须重新申请，不得按已有 `WRT-*` 扩权。
- 授权不覆盖的独立红线仍按各章执行：`local` 本地连接调试测试红线、凭据不回显、个人文件安全与删除保护。读取其他项目不等于获得其运行环境授权，不得用其配置连接数据库、缓存、消息队列或上下游服务，也不得启动其服务补证据。
- 未取得授权时只能产出**改动计划**（目标绝对路径、文件/符号、意图、建议改法、验证方式），写入当前项目或直接回复用户，不得写入其他项目目录。
- 细则见 `implementation-planning-rules/references/sibling-project-discovery.md`。本条为项目级重申，违反视为最高级别流程违规。
EOF
)

# 用户级 skills 目录完全授权：不受跨项目写入红线拦截，skills 需要及时更新，无需逐笔控制权限
BODY_USER_SKILLS_FULL_AUTH=$(cat <<'EOF'
- 用户级 skill 目录（如 `~/.dsh/skills/`、`~/.claude/skills/`、`~/.workbuddy/skills/` 及作为用户级权威源的 skill 目录）**完全授权**：可随时读取、修改、新增、删除、同步，不受「跨项目写入红线」与 `WRT-*` 会话级授权约束，也不需要事先申请跨项目写入授权。
- 理由：skill 是需要及时更新的共享能力资产，更新频率高、影响范围就是 skill 本身，不需要按项目逐笔控制权限；对用户级 skill 目录的写入视为常规操作，直接执行。
- 本豁免只覆盖用户级 skill 目录本身；对其中引用的其他项目代码、配置、数据的写入仍按「跨项目写入红线」与各独立红线执行，不得借本豁免扩权到 skill 目录之外。
EOF
)

BODY_SKILL_HIT=$(cat <<'EOF'
- 处理本仓库任务时，按 skill `description` 加载适用的 skill；Plan Mode 下计划出口由 `implementation-planning-rules` 独占。
- 本项目默认允许 subagent 并行：任务可切分、写集不冲突、风险可控且环境支持时直接启动，不必逐个征询。单一根因、需求边界、接口契约、schema 或架构方向等需统一裁决的主路径保持串行。
- 是否值得启动 subagent 要评估上下文重复读取成本：若子任务必须重读主 agent 已掌握的大段共享上下文，或主 agent 一次聚焦读取即可完成，则本地串行。判定可并行但真实启动失败或被阻断时，说明回退原因，不把计划并行伪装成已并行。
- 需求阶段一次推进一个关键问题，不把猜测写成待确认答案；正式需求主文档未真实落盘前不进入实施规划与正式编码。
- 用户明确要求计划或方案时先命中计划规则；前置条件未齐备时输出受限计划 / 阻断计划。
- 计划正文遵守 `implementation-planning-rules` 的结构与字段，不因宿主使用 `<proposed_plan>` 等包裹层而降级为通用摘要式计划。
- 用户说「开始实施 / 直接做 / 继续做完 / 按方案执行」等开工指令时，先确认已有执行计划或当场给出计划、完成条件、停止条件和最大推进边界，再进入实现。
- 活动质量回归只保留测试后的 `code-style-consistency-rules` `6-review`；`6-review` 只检查写法、位置、格式、注释、日志、可读性和目录归位，不判断业务正确性、需求覆盖或发布放行。
- 工具、命令、API、浏览器、MCP、安装器或验证入口出现非预期失败，或退出码为 0 但产物不达标时，先命中 `execution-failure-learning-rules` 分类恢复，不无变化重试。
- 本轮新增或修改 skill 资产（`SKILL.md`、`references`、`scripts`、`agents`）时，收口前命中 `code-change-finalization-gate-rules`；改动 `description`、触发条件或职责边界时追加 `skill-absorption-rules`。
- 改动 `description` 或新增 / 修改 `##` 级标题后，收口前重跑 `skill-dictionary/generate_dictionary.py` 刷新 `data.js` 与 `字典.md`。
- 巡检 skill 的 description 质量（长度 / 触发覆盖 / 边界覆盖）时运行 `python code-change-finalization-gate-rules/scripts/description_audit.py`；脚本只读扫描并输出候选清单，是否修改仍逐个读正文确认。
- 改判据或拆分层后先跑 `python code-change-finalization-gate-rules/scripts/description_audit.py --selftest`，确认解析与排除口径的回归用例全绿；排除口径只看 skill 目录名，仓库路径含 `__skillhub` 不得连带排除本地 skill。
- 用户说「结束 / 停止 / 到此为止 / 不要继续」时立即停止自动继续和扩散输出，只给最小收口结论；原始目标已完成时直接结束，不输出「下一步建议」「等待用户新指令」等占位文案。
- `autonomous-execution-rules` 的自动继续只覆盖「完成原始用户目标仍必需的动作」，不把「进一步优化」「未来迭代建议」升级成新目标。
- 当前运行环境存在 goal / plan / task 状态收口机制且目标已完成时，收口前真实执行对应收口动作，只写完成文案不算结束运行时状态。
EOF
)

BODY_CODE_GENERATION_STYLE=$(cat <<'EOF'
- 本轮新增、修改、重构代码、脚本、测试支撑代码或配置型代码时，写码前命中 `code-generation-style-rules`。
- 风格优先级：用户本轮明确要求 > 当前文件稳定写法 > 同目录 / 模块写法 > `PROJECT_STYLE.md` > 通用编码类 skill。
- 优先延续已有编写写法：修改上下文风格统一时原样延续局部结构，只做必要替换；实现已有接口时先找项目中已实现该接口的样例。
- 禁止借「统一风格」扩大无关 diff、批量格式化或重排无关代码。
EOF
)

BODY_KARPATHY_HARD_GATES=$(cat <<'EOF'
- 先想清楚再写：编码前收敛关键假设、成功标准和不确定项；存在多种合理解释时先澄清或说明取舍，不静默选一个方向直接实现。
- 简单优先：只做当前目标所需能力，不加猜测性功能、未请求配置项、一次性抽象、单实现接口、无收益的 helper / wrapper / manager / factory / adapter。
- 手术式改动：只碰当前目标必需行，匹配现有风格；不顺手重构、统一格式、改注释、删历史死代码。本轮制造的未使用导入、变量、函数、孤儿文件要清理。
- 目标驱动验证：每个任务转成可验证目标——Bug 修复优先有复现/回归，新增能力优先有行为验证，重构优先有改前改后等价性。纯文档、纯注释、纯排版可写明免测理由。
- 每一行主要改动都要能追溯到当前目标或计划最小任务；无法追溯视为越界，撤回或说明后等待授权。
EOF
)

# 计划完善度闸门：开写代码前计划必须先被机器判定为 READY，防止不完善计划直接开写
BODY_PLAN_READINESS_GATE=$(cat <<'EOF'
- 写代码前必须先让计划通过完善度闸门判定为 `READY`；判定为 `NEEDS_REFINEMENT` 或 `BLOCKED` 时先补计划，禁止直接开写。闸门只认可机器判定的章节 / 字段标记与非占位内容，禁止 agent 用「已完成 / 已完善 / 应该没问题」自评替代。
- 闸门分两档：重大改动（实施周期≥2 / 最小任务≥3 / 跨≥2 模块 / 含时序或状态迁移）走全量实施文档闸门；中等改动走简化完善度清单（来源落盘 / 边界清楚 / 完成条件可测 / 决策无未决 / 反方批判）。两档都必须 READY 才准开写，非 Plan Mode 的轻量通道不豁免。
- 机器判定统一由 `implementation-planning-rules/scripts/check_plan_readiness.py` 执行，输出 READY / NEEDS_REFINEMENT / BLOCKED 三态；计划含方向级假设时，FEAS-* 必须标记为「已探针验证」，未验证即 BLOCKED。
- 本闸门与「反打补丁 / 重构立即提示」并行生效：计划 READY 不等于可以绕过根因或跳过重构提示；判据细则见 `implementation-planning-rules/references/plan-readiness-gate.md`。
EOF
)


BODY_COMMENT_TASK=$(cat <<'EOF'
- 触发词：补充注释 / 注意中文编码 / 只补注释 / 注释完善 / 加注释。
- 第一步：先声明命中的注释类 skill。
- 第二步：读取对应 `SKILL.md` 后再改代码。
- 第三步：最终回复给执行证据：改动点、UTF-8、格式化/编译/测试结果。
EOF
)

BODY_CONTEXT_COMPRESS=$(cat <<'EOF'
- 上下文压缩是有损的，压缩摘要只作线索，不作事实来源。
- 压缩后继续执行前，先重读平台规则文件（`AGENTS.md` / `CLAUDE.md`）与项目当前上下文，恢复目标、阶段、约束和「是否允许继续实现代码」的许可状态。
- 恢复只认磁盘事实源：`doc/` 下的实施与测试文档、`PROJECT_CURRENT.md`、`PROJECT_MEMORY.md`、知识库。缺少继续任务所需的近期事实时，从近 3 天的 doc、git 提交和项目文档补取。
EOF
)

BODY_CHINESE_ENC=$(cat <<'EOF'
- 新增或修改注释默认使用中文。
- 所有代码、文档、配置、脚本、测试资产和生成类文本文件，新增或修改时默认 UTF-8；禁止 GBK、ANSI、系统默认编码或编辑器默认编码落盘。
- 在 Windows、Linux、WSL、容器和远程服务器上都必须保持 UTF-8 口径一致，不因终端或系统语言切换。
- 命令行写文件必须显式指定 UTF-8：PowerShell 用 `Set-Content -Encoding UTF8` / `Out-File -Encoding utf8`；Python / Node / Go 等脚本显式声明 UTF-8 读写参数。
- 禁止用未确认编码的 `>`、`>>`、默认 `Out-File`、默认 `Set-Content` 写入中文、代码、Markdown、JSON、YAML、脚本或规则文件。
- 写入后回读关键文件并检查 `git diff`，确认无乱码、编码未漂移、换行未被批量转换。
- 仓库提交 `.editorconfig` 与 `.gitattributes` 固定 `charset = utf-8`、换行与二进制规则；发现文件被 GBK / ANSI 写入时先转回 UTF-8 再继续。
EOF
)

BODY_MIN_CHANGE=$(cat <<'EOF'
- 注释补充不改变业务逻辑。
EOF
)

# 改 bug / 修复问题 / 补逻辑：禁止以打补丁为主要流程，需重构或重新设计时必须立即提示用户
BODY_NO_PATCH_REFACTOR_PROMPT=$(cat <<'EOF'
- 改 bug、修复问题、补充逻辑时，**禁止把打补丁式修复当作主要流程**：必须针对根因、从源头消除问题，在主流程直接补齐，不得靠外围特判、双轨分流、try-catch 吞异常、对坏数据兜底等打补丁妥协绕过架构。
- 一旦判断根因修复需要重构或重新设计（超出当前修复的最小范围），**必须立即、主动提示用户「需要重构 / 重新设计」**，说明原因与影响范围，并给出干净的重构方案等待用户确认；严禁为了「少改代码」「本次先修」而 silently 退回打补丁、叠加兼容层或拖延提示。
- 提示是即时动作，不因「当前改动很小」「用户没问」而省略；反打补丁判据与落点统一见 `code-quality-rules`，Bug 域修复方案落点见 `bug-fix-proposal-rules`。
EOF
)

BODY_LOCAL_ONLY_CONNECTION=$(cat <<'EOF'
- 环境隔离只针对 MySQL：Agent 连接 MySQL 时只能使用项目已有的 local 配置（如 `config_local*`、`.env.local`、`.env.development`），不得直接使用 test / prod 等非 local 配置中的 MySQL 连接信息。
- 只要 MySQL 已配置在 local 中就允许使用，即使该数据库同时用于测试或生产；不以地址或数据库标签判断。
- 其他数据库、缓存、消息队列、HTTP/RPC、前后端服务和外部官方接口无需环境隔离，可按任务需要连接。
EOF
)


BODY_TEST_POLLUTION=$(cat <<'EOF'
- **完全禁止为了测试目的改动生产代码**。测试只能验证生产本来就有、生产路径本来就在用的能力。
- 禁止在生产代码中新增：仅测试调用的函数方法、仅供测试消费的静态数据、仅测试读写的结构体字段、仅测试可达的分支（`if isTest`、`env == "test"`、`Getenv("*TEST*")`）、与生产构造器重复的测试专用第二入口。
- 测试需要的静态参数、种子数据、固定样本、假依赖和构造逻辑，一律放在根 `test/` 的源码镜像目录，由测试侧调用生产已导出 API 落地。
- 判定采用**引用面判据**：生产目录中的符号，若全部非定义引用都来自 `test/` 且生产引用数为 0，即判定为测试污染。「将来生产也会用」不构成放行理由。被污染符号引用的静态数据按级联污染一并判定。
- 白盒测不到时按三级降级：黑盒验证 → local 真实环境端到端行为断言 → 记为「待补测风险」写入测试主文档。不测比造污染代码好。
- 生产代码重构（依赖注入、接口抽象）只能以**生产价值**立项并走正常需求流程，理由必须独立成立「即使没有测试需求也该做」，且生产行为不变、无仅测试可达入口。以「为了能测」为唯一理由的改动一律驳回。
- 生产代码改动收口前与 `git commit` 前必须跑 `python test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only`；`POLLUTION: FAIL` 阻断收口与提交，须先迁移到 `test/` 或登记豁免。
- 判据细则由 `test-strategy-rules/references/production-test-pollution.md` 唯一定义，其他 skill 只消费结论。违反本条视为最高级别流程违规。
EOF
)


BODY_MINIMAL_LADDER=$(cat <<'EOF'
- 写代码前按顺序逐级判断，停在前一级能成立的就停：
  1. 需要存在吗？纯推测性需求 → 不写，用一行说明为何跳过（YAGNI）
  2. 代码库已有？已有的 helper / util / 类型 / 模式 → 复用，不重写
  3. 标准库能做？→ 用标准库，不引入第三方
  4. 平台原生特性能覆盖？→ 用原生（如 `<input type="date">`、CSS 原生能力、DB 约束替代应用层校验），不装库
  5. 已装依赖能解？→ 用它，不加新依赖
  6. 能写成一行？→ 写一行
  7. 都不行：才写最小可工作代码
- 阶梯在理解问题后才运行，不替代阅读：先读任务和涉及的代码、追完真实流程，再爬阶梯。
- Bug 修复走根因不走症状：改前 grep 所有调用方，在共享函数加一处 guard 比每个调用方各加一处更小 diff。
- 不写未请求的抽象：没有第二实现的接口、单一产品的工厂、永不改的配置值都不提前建。
- 故意简化处标记 `deferral:` 注释写明天花板和升级路径；没有升级路径的视为会被静默忽略的风险。
- 不可砍的红线：信任边界的输入校验、防数据丢失的错误处理、安全措施、无障碍基础、硬件校准旋钮、用户显式要求的内容。
- 非平凡逻辑（分支 / 循环 / 解析 / 金额或安全路径）落地时留一个最小可运行自检，平凡一行不需要。
EOF
)

BODY_CODE_DECOMPOSITION=$(cat <<'EOF'
> 判据与例外细则见 `code-quality-rules`（代码拆分）与 `package-structure-rules`（目录树规范）。本节只锁死阈值。

- **单文件 ≤ 200 行**：超限拆为同级 diamond 文件。例外仅限纯声明式静态数据映射表、枚举字典、协议常量表（`table_*.go`、`registry_*.go`、`data_*.go`）。
- **函数 ≤ 80 行**：超限拆为职责明确的子函数。例外仅限状态机流转 / 事件派发主干 / 巨型 `switch-case`（分支必须已抽出），以及长流水线入口编排函数（实现细节已全部下沉）。混杂具体计算、SQL/JSON 解析、复杂循环的长函数属坏味道，严禁用 exemption 掩盖。
- **参数与返回值 ≤ 2 个**：≥ 3 个时改用 `XxxParams` / `XxxOptions` / `XxxResult`。例外仅限框架/三方库固定回调契约与底层极简构造函数。
- **一个同级目录只含一种业务、只做一件事**；同一业务有多个处理阶段时拆为多个同级文件。
- 突破基准线必须在代码位点加原因注释（如 `// exemption: 状态机分发主干`），并在 `6-review` 核验正当性；禁止无理由超标。
EOF
)

# 微函数优先实现：新写代码、修改、重构的默认实现形态；阈值仍由代码分解节与 code-quality-rules 拥有
BODY_MICRO_FUNCTION=$(cat <<'EOF'
> 形态判据与例外见 `micro-function-rules`；200/80/≤2 阈值由上一节与 `code-quality-rules` 唯一拥有，本节不重复定义数值。

- **默认实现形态**：新增业务函数、修改现有业务函数、重构业务逻辑时优先按微函数形态落地，不按「随手抽个函数」的方式实现。先判有无业务副作用：有副作用走微函数；纯转换、格式化、解析且无副作用才归 `common-util-rules` 工具层。
- **单元结构**：一个业务函数 = 一个文件 = 1 个无后缀入口函数 + 全部 `_vN` 版本实现函数 + 若干 `micro-function: helper` 私有辅助函数；文件名等于入口函数的蛇形名；外部只允许调用入口。
- **修改已提交实现**：禁止原地修改 `_vN` 函数体（含 bug 修复、优化、行为变更），一律新增 `_vN+1` 并把入口转发改一行指向新版本；旧版本追加 `deprecated-by: <新版本名>` 后保留。回滚同样走「新增版本复制旧实现」，不把入口改回旧版本。
- **重构**：出现第二个调用方时用克隆模式复制为独立单元各自演进，禁止在原共享函数里加分支、flag 或参数开关；真正无业务语义的公共逻辑下沉到工具层。
- **文件内拆子步骤**：用 `// micro-function: helper <理由>` 声明私有辅助函数（允许副作用、不独立版本化、只能被本文件调用，被外部文件引用即 FAIL）；只有非业务且 Go 语法树可证明无副作用的纯函数才标 `micro-function: utility <理由>`。
- **收口闸门**：跑 `micro_function.py check`，版本结构、单一调用方、入口纯度、helper 边界、行数任一 FAIL 且未登记 `// exemption:` 即阻断收口；变更版本须附逐单元执行证据（见 `incremental-unit-test-gate.md`）。当前自动校验只覆盖 Go，其他语言按同一形态约定执行并人工核验，不得据「脚本没报错」推断合规。
- 不适用：纯工具函数、DTO / 实体定义、常量与声明式数据表不走微函数形态。
EOF
)

# 代码实现规则机器门禁：登记七类规则的稳定强制点与调用口径，判据仍归各自 Owner skill
BODY_CODE_RULES_GATE=$(cat <<'EOF'
> 本节只登记「代码实现规则的机器强制点」与调用口径；各规则判据仍归各自 Owner skill，本节不复制判据。

- **七类代码实现规则已具备稳定机器强制点**：注释规则（`comment-rules`）、代码风格（`code-style-consistency-rules`）、静态属性硬编码（`common-util-rules`）、代码目录落点（`package-structure-rules`）、公共工具代码复用（`common-util-rules`）、凭据落点（`knowledge-flow` + 本文件凭据章节）、微函数形态（`micro-function-rules`）。
- **统一入口**：`python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` 是唯一聚合入口；它是 `pre_commit_gate.sh` 第 9 步的内部实现，不作为第二个顶层门禁编排器暴露。
- **路径分离口径**：门禁脚本与子门禁随 Skill 分发，从**规则资产根**（脚本自身目录上溯两级）加载；增量改动与项目形态判定取自 `--root` 指定的**被检仓库根**。业务仓库不需要存在 `git-collaboration-rules/` 等规则目录，被检仓库内的同名脚本不会被加载；跨项目调用共享 Skill 只读脚本不构成跨项目写入。
- **提交前强制点**：`git-collaboration-rules/scripts/pre_commit_gate.sh` 第 9 步执行聚合门禁，失败退出码 20；聚合器脚本缺失同样按 20 阻断，不得因「脚本找不到」静默放行。
- **Git hook 强制点**：`python -B git-collaboration-rules/scripts/install_precommit_hook.py --install` 幂等安装 `pre-commit` 与 `commit-msg` 两个钩子；钩子正文写入规则资产绝对路径，跨仓库可用。`pre-commit` 跑代码规则子门禁（git 不传参），`commit-msg` 校验标题格式与 README 改动日志一致性（git 传信息文件路径）。回退只用 `--uninstall`，不提供永久全局跳过开关。
- **退出码语义**：子门禁 0=通过、1=存在违规、2=不适用或范围问题；聚合器对「扫描未完成」按失败关闭处理，真正不适用时显式输出 SKIP 原因，不静默放行。子门禁脚本缺失、Owner 路由缺失、退出码超出 0/1/2 属基础设施失败，一律按 FAIL 阻断。落点门禁的 2 需解析其 JSON `ok` 字段消歧。
- **已知限制**：硬编码门禁只判定含中文的业务字面量与 map key 硬编码，纯英文业务枚举需人工复核；微函数自动校验只覆盖 Go，其他语言按同一形态约定人工核验；落点门禁只在仓库被识别为代码项目时运行，不适用时显式输出 SKIP 原因而不是从报告中消失；凭据落点门禁排除测试资产（`test/` 目录与测试文件命名），测试目录里若真出现凭据原值不会被本门禁拦下，需人工核对；门禁通过不等于功能已验证。
- **凭据口径**：凭据落点门禁判定「是否该走知识库却没走且无回退留痕」，不把「把真实凭据写进代码」本身判为违规；门禁输出永不回显凭据原值。
EOF
)

BODY_OUTPUT_FORMAT=$(cat <<'EOF'
- AI 输出统一使用 markdown，不依赖 HTML 渲染（多数 agent 环境不渲染 HTML，会退化成噪声）。
- 视觉层级靠 markdown 语义结构（标题、分隔线、表格、引用块），不靠绝对字号；字号由渲染端决定。
- 普通说明、方案、总结、审查报告、状态回报使用普通 Markdown 段落、列表、表格或引用块；不得用无语言代码围栏、缩进代码块或 HTML 包裹自然语言。
- 代码围栏只用于真实代码、命令、配置、日志、JSON/YAML 等等宽保真内容。
- 不发送 optional commentary；必要的命中检查、阻断说明、执行证据和用户明确要求的解释不属此类。
EOF
)

BODY_WINDOWS_WSL=$(cat <<'EOF'
- Windows 下普通仓库命令优先 Git Bash / bash；PowerShell 只用于 `.ps1`、Windows 专用 cmdlet、PowerShell profile / 编码初始化或用户明确要求时。
- PowerShell 执行前将带 `-Force` 的只读检查与删除、修改、服务或进程操作分为独立工具调用；核对检查结果和目标路径后再执行已授权动作。换行或分号不是独立调用，拆分不得破坏原子性或绕过安全校验。
- 遇到 `blocked by policy` 时区分策略拒绝与系统权限错误，保留脱敏证据并停止被拒动作；不得通过拆分、换工具、换命令或提权绕过拒绝，按平台授权流程处理。
- 代码在 WSL 文件系统内且当前动作属于编译、运行、启动程序、测试、调试等执行类命令时，用 `wsl.exe --cd /home/<user>/<project> <command>`；普通搜索、读写文件、规则检查、普通 git 盘点留在 Git Bash / bash。
- 回复用户时项目内文件路径按用户当前环境可打开的形态输出；项目在 WSL 且用户从 Windows 访问时使用 `\wsl.localhost\<distro>\home\<user>\<project>\...`，命令参数与日志原文保留 Linux 路径。
- 仓库提交 `.gitattributes` 与 `.editorconfig` 固定 UTF-8 与换行策略；`*.sh` / `*.bash` 固定 `eol=lf`，不强制统一其他类型的 eol；Windows 下出现大量无关改动先检查 `core.autocrlf`。
- 完整细则与命令模板见 `windows-encoding-rules`；WSL↔Windows 工具桥命令见 `wsl-windows-bridge`。
EOF
)

BODY_CODEGRAPH=$(cat <<'EOF'
- 已安装 `codegraph` 且项目已 `codegraph init` 时，日常理解代码、定位实现、追踪调用链、分析改动影响优先用它。
- 未安装或初始化失败时用 `rg`、`find`、`read` 本地检索，不阻断任务。
- 不要在 CodeGraph 已返回足够上下文时重复全仓库 grep。
- 项目架构分析、跨模块依赖、函数调用频率等架构层任务可配套 codebase-memory-mcp 作为补充。
- 两者结果与当前代码不一致时，以当前代码为准并重新同步索引。
EOF
)


BODY_PLUGIN=$(cat <<'EOF'
- 涉及 AI 编码插件（如 Ponytail）的安装、启用、配置时，联动 `plugin-installation-rules`。
- Ponytail 为默认必装插件：会话 / 项目准备时默认安装并启用（详见 `plugin-installation-rules`）。
- 安装命令与配置一律以插件官方仓库为准，不沿用第三方博客 / 公众号转述的旧命名、旧参数。
- 通用支持 Claude Code / Codex 等环境，按当前 AI 选对应安装方式；安装或启用失败时回退到常规流程。
EOF
)

BODY_IMAGEGEN=$(cat <<'EOF'
- 生图、改图、参考图出新图、sprite、动作帧、概念图、UI 位图、贴图、透明底抠图、2D 游戏素材预览及其他位图资产任务，必须命中 `imagegen`，不等用户点名。涉及设计图、预览图、关键帧或方向图时，领域 skill 之外仍须联动 `imagegen`。
- 唯一的“原始图产生方式”是真实图像生成/编辑链路：宿主内置生图工具，或经验证可用的 `imagegen` CLI/API 通道。
- 严禁把 Pillow、SVG、HTML/CSS/canvas、脚本拼接、程序绘制、占位图、自动排版图、后处理脚本输出伪装成「已完成生图结果」或「最终素材」；CLI fallback 只是换脚本入口调用真实生成 API，不表示允许退化成脚本合成。
- 内置通道不可用时先验证 `imagegen` CLI/API；两者都不可用则明确阻断，只交付 prompt、brief、参考候选、动作规划等中间信息。后处理脚本只能在真实生成出的原始图上做去背、切帧、对齐、拼表、预览整理。
EOF
)

BODY_DOC_EXTREME_COMPLETENESS=$(cat <<'EOF'
- 文档契约由 `requirement-intake-rules/references/extreme-completeness-standard.md` 与 `implementation-planning-rules` 唯一定义：结构不删减、不适用字段写 `N/A + 原因 + 证据`、稳定 ID 双向追踪、逐任务「实现 → 真实测试 → 6-review」闭环，并保证执行者无需自行补决策。
- 文档落盘后运行 `artifact-delivery-gate-rules/scripts/validate_engineering_docs.py` 对应 profile；机器校验失败不得用口头说明替代。
- 正文用业务读者能理解的中文，先讲结论、影响、范围和完成标准；技术细节、稳定 ID、追踪矩阵与证据放入执行附录。
EOF
)

BODY_COMPILE_GATE=$(cat <<'EOF'
- 代码项目提交 git 前，必须保证最基本编译通过；这是提交前置门槛，不是可选建议。
- 判定：仓库根命中 `go.mod`、`Cargo.toml`、`tsconfig.json`、定义了 `build` 脚本的 `package.json`、`pyproject.toml`、`setup.py` 任一标记即为代码项目；一个仓库命中多个标记时逐项执行，全部通过才放行。
- 编译失败、编译超时（默认 600 秒，可用 `COMPILE_GATE_TIMEOUT` 覆盖）或所需工具链缺失，一律阻断提交；不得用 `--no-verify`、临时移走标记文件等方式绕过。
- 编译入口以 `git-collaboration-rules/references/baseline-compile-gate.md` 为唯一依据，由该 skill 的 pre gate 脚本实际执行并留下命令与退出码证据。
- 编译通过只证明“能编译”，**不得据此宣称功能、接口或页面已验证可用**；真实测试与功能验证仍由测试类 skill 负责。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_FIXTURE_ROBUSTNESS=$(cat <<'EOF'
> 判据、反例与复核口径见 `test-program-rules/references/fixture-and-guard-robustness.md`。本节只列必须守住的复核方式。

- 夹具与守卫只能依赖**当场推导的事实**，不得依赖会随时间、改名、格式升级或范围变化而漂移的快照。复核方式：把系统时间往后调一个月、把被引用的文件改名或移走、让生产数据格式升级——用例或守卫必须仍以清晰原因失败，不能静默改变判定结果。
- 具体禁止：绝对日期当「近期」用；仓库内既有文件路径当夹具输入而不做存在性前置断言；手抄生产数据结构副本而不复用生产的解析 / 校验入口；广域扫描不声明忽略口径；基线清单不与实际状态对账。
- 修正任一类问题时，同时检查同类写法是否存在于别处，不只手修报错的那一处。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_GOAL_LOOP_BOUNDARY=$(cat <<'EOF'
- 免确认推进的完整判据——计划视为已完成、分歧自行裁决、推荐方向判定顺序、低风险放行条件、仍不得突破的红线、防自我授权与退出条件——唯一见 `goal-loop-rules/SKILL.md` 的《Goal 模式免确认推进》一节。本节只重申两条不可让渡的边界，不另立判据。
- **仍不得突破的红线**：系统/平台/工具强制审批、高风险或不可逆操作、超范围扩权、`local` 本地连接红线、凭据不回显、Git 写历史授权、跨项目写入边界、个人文件保护，以及发消息、发布、部署、购买等外部副作用。安全熔断机制（成本、速率、死循环、迭代上限）继续保留。任何 skill 的免确认条款都不得解释为放开上述红线。
- **临时产物必须清理**：执行中生成的临时脚本、文件、目录、服务与后台任务，用后立即清理，收口前按 `runtime-process-cleanup-rules` 回读验证。
- 用户显式改变或撤销目标、Goal 未激活、处于 Plan Mode 时，本条不适用。
EOF
)

GODOT_TOOLING_SECTION=$(cat <<'EOF'
- 本仓库命中 Godot 项目标记后，后续涉及场景、资源、脚本、运行验证或截图的任务，默认优先通过 Godot AI MCP 与 Godot 编辑器配合执行。
- 修改 Godot 场景、运行游戏、抓取截图或读取编辑器状态前，必须先确认 Godot AI MCP 已连接并且编辑器 ready。
- 若 Godot AI MCP 当前不可用，可继续处理纯文档、纯规则或不依赖编辑器运行态的代码文件，但最终回复必须说明哪些 Godot 运行态检查未完成。
EOF
)

GODOT_IMAGEGEN_SECTION=$(cat <<'EOF'
- 图像配置可有意持久化真实凭据，但不得在日志、错误、测试证据、终端输出或 Agent 回复中回显原值。
- 图像配置默认跟随当前活动图像渠道，不固定写入某个供应商 URL；推荐优先从当前进程 provider-neutral 环境变量、当前 Codex provider 配置或用户级配置读取。
- 图像配置应同时声明主通道、读取位置、优先级和回退配置，不得只写模型名。
- 图像配置示例：
  - 主通道：`api: codex-auth:active_provider_api_key`、`baseurl: codex-config:active_provider_base_url`，模型 `gpt-image-2`
  - 读取位置：当前进程 provider-neutral 环境变量、当前 Codex `model_provider` 对应的 provider 配置、Codex auth bridge
  - 优先级：当前进程环境变量 > 用户项目声明的回退配置 > 用户项目声明的主配置 > 当前 Codex provider 配置
  - 回退规则：如果用户项目已声明回退配置里的 `api` / `baseurl`，则在当前进程环境变量之后优先使用该回退配置；若未声明或不可用，再继续使用项目主配置与当前 Codex provider 配置；若这些也都不可用，则明确提示图像入口 unavailable
- 运行时通过 OpenAI-compatible 适配层调用；不支持的协议不得伪造结果，也不得回退到预置渠道 URL
- 回退规则：回退配置
  - `api: ''`
  - `baseurl: ''`
EOF
)

# 仓库现有源码的主流换行风格；只影响 .gitattributes/.editorconfig 首次创建的内容，
# 已存在的文件仍按增量 upsert 规则处理，不会被这里覆盖。
DOMINANT_EOL=$(detect_dominant_eol)

if [[ "$DOMINANT_EOL" == "crlf" ]]; then
  GITATTRIBUTES_CONTENT=$(cat <<'EOF'
* text=auto eol=crlf

*.sh text eol=lf
*.bash text eol=lf

*.png binary
*.jpg binary
*.jpeg binary
*.gif binary
*.webp binary
*.ico binary
*.pdf binary
*.zip binary
*.gz binary
EOF
)
  EDITORCONFIG_CONTENT=$(cat <<'EOF'
root = true

[*]
charset = utf-8
end_of_line = crlf
insert_final_newline = true
indent_style = space
indent_size = 2
trim_trailing_whitespace = true

[*.go]
indent_style = tab
indent_size = 4

[*.md]
trim_trailing_whitespace = false

[*.sh]
end_of_line = lf
EOF
)
else
  GITATTRIBUTES_CONTENT=$(cat <<'EOF'
* text=auto

*.sh text eol=lf
*.bash text eol=lf

*.png binary
*.jpg binary
*.jpeg binary
*.gif binary
*.webp binary
*.ico binary
*.pdf binary
*.zip binary
*.gz binary
EOF
)
  EDITORCONFIG_CONTENT=$(cat <<'EOF'
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
indent_style = space
indent_size = 2
trim_trailing_whitespace = true

[*.go]
indent_style = tab
indent_size = 4

[*.md]
trim_trailing_whitespace = false
EOF
)
fi

PROJECT_CURRENT_TEMPLATE=$(cat <<'EOF'
# 项目当前状态

## 目标与范围

- 目标：待补充
- 范围：待补充
- 非范围：待补充

## 项目概览

- 状态：初始化
- 活动会话数：0
- 更新时间：待补充

## 活动会话任务摘要

- 暂无

## 已完成

- 暂无

## 待办

- 待补充

## 阻断

- 无

## 验证

- 待补充

## 下一执行点

- 待补充

<!-- BEGIN RECENT PROJECT SESSIONS -->

## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

- 暂无

<!-- END RECENT PROJECT SESSIONS -->

EOF
)

PROJECT_HISTORY_TEMPLATE=$(cat <<'EOF'
# 项目历史事件

> 本文件追加关键历史事件并只保留最近 20 条（按日期倒序、新事件置顶、追加后自动裁剪）；普通启动默认不读取，只有历史追问、当前状态不足或真实卡点时才窄检索。

## 事件

EOF
)

# 在文件中按 "## header" 定位并 upsert 章节正文
sync_section() {
  local file="$1"
  local header="$2"
  local body="$3"
  local mode="${4:-}"

  # shellcheck disable=SC2086
  $PYTHON_BIN - "$(to_native_path "$file")" "$header" "$body" "$mode" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
header = f"## {sys.argv[2]}"
body = sys.argv[3].splitlines()
mode = sys.argv[4] if len(sys.argv) > 4 else ""

lines = path.read_text(encoding="utf-8").splitlines()

if mode == "top":
    # 先移除文件中已存在的同名章节，再插入到顶部（引言块之后、首个 ## 之前），
    # 确保无论目标文件是全新创建还是已存在，该章节都稳定落在最高优先级位。
    cleaned = []
    i = 0
    while i < len(lines):
        if lines[i] == header:
            i += 1
            while i < len(lines) and not lines[i].startswith("## "):
                i += 1
            continue
        cleaned.append(lines[i])
        i += 1
    insert_at = len(cleaned)
    for idx, text in enumerate(cleaned):
        if text.startswith("## "):
            insert_at = idx
            break
    prefix = cleaned[:insert_at]
    if prefix and prefix[-1] != "":
        prefix = prefix + [""]
    block = [header, ""] + body + [""]
    out = prefix + block + cleaned[insert_at:]
else:
    out = []
    replaced = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if line == header:
            if not replaced:
                out.append(line)
                out.append("")
                out.extend(body)
                replaced = True
            i += 1
            while i < len(lines) and not lines[i].startswith("## "):
                i += 1
            if i < len(lines):
                out.append("")
            continue
        out.append(line)
        i += 1
    if not replaced:
        if out and out[-1] != "":
            out.append("")
        out.append(header)
        out.append("")
        out.extend(body)

with path.open("w", encoding="utf-8", newline="\n") as handle:
    handle.write("\n".join(out) + "\n")
PY

  echo "[INFO] 已同步章节: ${file} -> ${header}"
}

create_rule_file() {
  local file="$1"
  printf '# AGENTS.md / CLAUDE.md\n\n' > "$file"
  cat >> "$file" <<'EOF'
> 默认 使用 `AGENTS.md`，Claude 使用 `CLAUDE.md`，内容规则相同。
EOF
  echo "[OK] 已创建: $file"
}

# 创建最小可用的 PROJECT_MEMORY.md 骨架；只建章节占位，不写业务事实。
create_project_memory_file() {
  local file="$1"
  cat > "$file" <<'EOF'
# 项目记忆

## 核心记忆

- 待补充

## 变更记录

- 2026-07-03: 由 `context-recovery-rules` 的 `memory-bootstrap` 初始化骨架
EOF
  echo "[OK] 已创建: $file"
}

# ensure_project_current_file
# [参数] file: 项目根目录的 PROJECT_CURRENT.md 路径
# [返回] 缺失时创建文件；已有文件通过 UTF-8 与 51,200 字节检查，否则返回非零并阻断
# 最近修改时间: 2026-07-11 22:30:00 新增四件套当前状态文件的幂等创建与大小闸门，防止静默截断交接信息
# 创建当前状态文件；已有文件只做大小和 UTF-8 检查，不覆盖用户内容。
ensure_project_current_file() {
  local file="$1"

  # 1. 缺失时只创建最小模板，避免覆盖项目已有当前状态。
  if [[ ! -f "$file" ]]; then
    $PYTHON_BIN - "$(to_native_path "$file")" "$PROJECT_CURRENT_TEMPLATE" <<'PY'
from pathlib import Path
import sys

with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as handle:
    handle.write(sys.argv[2].rstrip("\n") + "\n")
print(f"[OK] 已创建: {sys.argv[1]}")
PY
    return 0
  fi

  $PYTHON_BIN - "$(to_native_path "$file")" "$PROJECT_CURRENT_MAX_BYTES" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
limit = int(sys.argv[2])
data = path.read_bytes()
data.decode("utf-8")
if len(data) > limit:
    raise SystemExit(f"[ERROR] PROJECT_CURRENT.md 超过 {limit} 字节，已阻断写入，请先压缩: {path}")
print(f"[INFO] 当前状态文件已存在且未超限: {path} ({len(data)} bytes)")
PY
}

# ensure_project_history_file
# [参数] file: 项目根目录的 PROJECT_HISTORY.md 路径
# [返回] 缺失时创建文件；已有文件通过 UTF-8 检查且保持原内容不变
# 最近修改时间: 2026-07-11 22:30:00 新增四件套历史文件的幂等创建与追加保护，避免初始化覆盖事件流水
# 创建历史文件；已有文件永远不覆盖，仅验证其可按 UTF-8 读取。
ensure_project_history_file() {
  local file="$1"

  # 1. 缺失时创建追加式模板；已有历史只读校验，不做重排或覆盖。
  if [[ ! -f "$file" ]]; then
    $PYTHON_BIN - "$(to_native_path "$file")" "$PROJECT_HISTORY_TEMPLATE" <<'PY'
from pathlib import Path
import sys

with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as handle:
    handle.write(sys.argv[2])
print(f"[OK] 已创建: {sys.argv[1]}")
PY
    return 0
  fi

  $PYTHON_BIN - "$(to_native_path "$file")" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
path.read_bytes().decode("utf-8")
print(f"[INFO] 历史文件已存在，保持原内容不变: {path}")
PY
}

# 同步 PROJECT_MEMORY.md；缺失时建骨架，已有文件只做 UTF-8 校验，不重写人工内容。
sync_project_memory_file() {
  local file="$1"

  if [[ ! -f "$file" ]]; then
    create_project_memory_file "$file"
    return 0
  fi

  $PYTHON_BIN - "$(to_native_path "$file")" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
path.read_bytes().decode("utf-8")
print(f"[INFO] 记忆文件已存在且为合法 UTF-8，保持原内容不变: {path}")
PY
}

# resolve_no_auto_commit_body
# [参数] 无（读取全局 REPO_DIR）
# [返回] 归属仓库的 Git 授权受管正文，其他仓库保持通用正文
# 最近修改时间: 2026-10-29 02:04:56 恢复项目专属授权条件注入
resolve_no_auto_commit_body() {
  local body="$BODY_NO_AUTO_COMMIT"
  # 1. 非归属仓库不注入项目级推送默认值
  if [[ "$(basename "$REPO_DIR")" != "luode-skills" ]]; then
    printf '%s\n' "$body"
    return 0
  fi
  # 2. 归属仓库在收尾条款前追加项目专属授权
  while IFS= read -r line; do
    if [[ "$line" == "- 违反本条视为最高级别流程违规。" ]]; then
      printf '%s\n' "$BODY_NO_AUTO_COMMIT_PROJECT_EXTRA"
    fi
    printf '%s\n' "$line"
  done <<< "$body"
}

# sync_agents_file
# [参数] file: 需要同步受管章节的 AGENTS.md / CLAUDE.md 文件路径
# [返回] 无
# 最近修改时间: 2026-12-10 14:56:04 同步 Windows 临时目录固定清理通道
sync_agents_file() {
  local file="$1"

  if [[ ! -f "$file" ]]; then
    return 0
  fi

  sync_section "$file" "语言" "$BODY_LANGUAGE" top
  sync_section "$file" "用户托付与 PUA 施压规则（最高优先级）" "$BODY_PREFACE" top
  sync_section "$file" "适用范围" "$BODY_SCOPE"
  sync_section "$file" "需求与实施文档极致完整性" "$BODY_DOC_EXTREME_COMPLETENESS"
  sync_section "$file" "Skill 强制自动触发规则（最高优先级）" "$BODY_SKILL_AUTO"
  sync_section "$file" "严禁脑补工具调用与结果（最高优先级，强制）" "$BODY_NO_HALLUCINATE"
  sync_section "$file" "严禁自动提交 Git（最高优先级，强制）" "$(resolve_no_auto_commit_body)"
  sync_section "$file" "代码项目提交前编译闸门（最高优先级，强制）" "$BODY_COMPILE_GATE"
  sync_section "$file" "跨项目写入红线（最高优先级，强制）" "$BODY_NO_CROSS_PROJECT_WRITE"
  sync_section "$file" "Skill 命中强制规则" "$BODY_SKILL_HIT"
  sync_section "$file" "注释任务强制流程" "$BODY_COMMENT_TASK"
  sync_section "$file" "上下文压缩续做规则" "$BODY_CONTEXT_COMPRESS"
  sync_section "$file" "文件编码与写入规则" "$BODY_CHINESE_ENC"
  sync_section "$file" "变更最小化" "$BODY_MIN_CHANGE"
  sync_section "$file" "本地连接调试测试红线（最高优先级，强制）" "$BODY_LOCAL_ONLY_CONNECTION"
  sync_section "$file" "测试不得污染生产代码红线（最高优先级，强制）" "$BODY_TEST_POLLUTION"
  sync_section "$file" "夹具与守卫参照物稳健性（强制）" "$BODY_FIXTURE_ROBUSTNESS"
  sync_section "$file" "最小实现优先级阶梯" "$BODY_MINIMAL_LADDER"
  sync_section "$file" "输出格式规则" "$BODY_OUTPUT_FORMAT"
  sync_section "$file" "Windows / WSL 执行规则" "$BODY_WINDOWS_WSL"
  sync_section "$file" "CodeGraph 与代码检索" "$BODY_CODEGRAPH"
  sync_section "$file" "插件检测安装规则" "$BODY_PLUGIN"
  sync_section "$file" "图像生成强制规则" "$BODY_IMAGEGEN"
  sync_section "$file" "代码生成风格入口规则" "$BODY_CODE_GENERATION_STYLE"
  sync_section "$file" "Karpathy 风格硬闸门" "$BODY_KARPATHY_HARD_GATES"
  sync_section "$file" "Goal 模式免确认推进与临时产物清理（最高优先级，强制）" "$BODY_GOAL_LOOP_BOUNDARY"
  sync_section "$file" "代码分解与目录内聚规则（强制）" "$BODY_CODE_DECOMPOSITION"
  sync_section "$file" "凭据与服务器信息默认存知识库（最高优先级，强制）" "$BODY_SECRETS_VAULT"
  sync_section "$file" "缺失 skill 从本仓库安装（强制）" "$BODY_SKILL_INSTALL_FROM_REPO"
  sync_section "$file" "注意" "$BODY_NOTICE"
  sync_section "$file" "用户级 Skill 吸收同步到项目本地 skills/（强制）" "$BODY_USER_SKILL_SYNC"
  sync_section "$file" "用户级 skills 目录完全授权（强制）" "$BODY_USER_SKILLS_FULL_AUTH"
  sync_section "$file" "改bug/补逻辑禁止打补丁且需重构立即提示（强制）" "$BODY_NO_PATCH_REFACTOR_PROMPT"
  sync_section "$file" "计划完善度闸门（强制）" "$BODY_PLAN_READINESS_GATE"
  sync_section "$file" "微函数优先实现规则（强制）" "$BODY_MICRO_FUNCTION"
  sync_section "$file" "代码实现规则机器门禁（强制）" "$BODY_CODE_RULES_GATE"

  if is_godot_project; then
    sync_section "$file" "Godot 项目工具配置" "$GODOT_TOOLING_SECTION"
    sync_section "$file" "图像生成配置" "$GODOT_IMAGEGEN_SECTION"
  fi

  echo "[OK] 已检查并补齐: $file"
}

# has_skip_marker
# 判断规则文件是否含独占一行的跳过标记（允许首尾空白与 CRLF 行尾）
# [参数] file: 子目录中的 AGENTS.md / CLAUDE.md 文件路径
# [返回] 含跳过标记时退出码为 0，否则非 0
# 最近修改时间: 2026-10-08 11:04:29 新增, 识别子目录精简规则文件的跳过标记
has_skip_marker() {
  local file="$1"
  grep -qE "^[[:space:]]*${SKIP_MANAGED_SECTIONS_MARKER}[[:space:]]*$" "$file"
}

resolve_python
# Windows 上 Python 的 stdout 默认编码常落到系统 ANSI 代码页（如中文系统的 GBK/cp936），
# 而脚本内嵌 Python 块用 encoding="utf-8" 读写文件、却用默认编码 print() 状态信息，
# 会导致中文 [INFO]/[ERROR] 提示在终端里乱码（实测复现）；强制 UTF-8 让文件与输出编码口径一致。
export PYTHONIOENCODING=utf-8

# 1) 按 --target 创建缺失的根目录规则文件
declare -a TARGET_FILES=()
case "$TARGET" in
  default) TARGET_FILES=("$REPO_DIR/AGENTS.md") ;;
  codex)  TARGET_FILES=("$REPO_DIR/AGENTS.md") ;;
  claude) TARGET_FILES=("$REPO_DIR/CLAUDE.md") ;;
  both)   TARGET_FILES=("$REPO_DIR/AGENTS.md" "$REPO_DIR/CLAUDE.md") ;;
esac

for f in "${TARGET_FILES[@]}"; do
  if [[ ! -f "$f" ]]; then
    create_rule_file "$f"
  fi
done

# 2) .gitattributes / .editorconfig
if [[ ! -f "$GITATTRIBUTES_FILE" ]]; then
  printf "%s\n" "$GITATTRIBUTES_CONTENT" > "$GITATTRIBUTES_FILE"
  echo "[OK] 已创建: $GITATTRIBUTES_FILE"
fi
if [[ ! -f "$EDITORCONFIG_FILE" ]]; then
  printf "%s\n" "$EDITORCONFIG_CONTENT" > "$EDITORCONFIG_FILE"
  echo "[OK] 已创建: $EDITORCONFIG_FILE"
fi

# 3) 确保项目记忆四件套存在且职责边界可执行
ensure_project_current_file "$PROJECT_CURRENT_FILE"
ensure_project_history_file "$PROJECT_HISTORY_FILE"
sync_project_memory_file "$PROJECT_MEMORY_FILE"

# 4) 同步根目录所有已存在的规则文件（AGENTS.md / CLAUDE.md）
for name in AGENTS.md CLAUDE.md; do
  sync_agents_file "$REPO_DIR/$name"
done

# 5) 显式要求双平台规则时，AGENTS.md 是唯一正文源，避免默认平台与 Claude Code 读取不同规则。
if [[ "$TARGET" == "both" ]] && ! cmp -s "$REPO_DIR/AGENTS.md" "$REPO_DIR/CLAUDE.md"; then
  cp "$REPO_DIR/AGENTS.md" "$REPO_DIR/CLAUDE.md"
  echo "[INFO] 已以 AGENTS.md 同步根 CLAUDE.md"
fi

# list_subdir_rule_files
# 枚举子目录中的 AGENTS.md / CLAUDE.md，跳过依赖、构建缓存与版本库目录
# [参数] 无
# [返回] 每行输出一个按路径排序的规则文件
# 最近修改时间: 2026-12-10 00:00:00 改用 Python 枚举，避免 Windows PATH 中同名 find.exe 破坏参数解析
list_subdir_rule_files() {
  # shellcheck disable=SC2086
  $PYTHON_BIN - "$(to_native_path "$REPO_DIR")" <<'PY'
import os
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
excluded_dirs = {
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "vendor",
    "dist",
    "build",
    ".next",
    "target",
    "__pycache__",
    ".codegraph",
}
matches = []
for current, dirs, files in os.walk(root):
    dirs[:] = sorted(name for name in dirs if name not in excluded_dirs)
    current_path = Path(current)
    if current_path == root:
        continue
    for name in files:
        if name in {"AGENTS.md", "CLAUDE.md"}:
            matches.append((current_path / name).as_posix())

for path in sorted(matches):
    print(path)
PY
}

# 6) 同步子目录中所有已存在的 AGENTS.md / CLAUDE.md
while IFS= read -r extra_file; do
  extra_file="$(to_bash_path "$extra_file")"
  # 1. 含跳过标记的刻意精简规则文件只提示原因，不写入
  if has_skip_marker "$extra_file"; then
    echo "[INFO] 已跳过: ${extra_file}（原因: 含跳过标记 ${SKIP_MANAGED_SECTIONS_MARKER}，声明为刻意精简的独立规则文件，不同步受管章节）"
    continue
  fi
  # 2. 其余子目录规则文件照常同步受管章节
  sync_agents_file "$extra_file"
done < <(list_subdir_rule_files)
