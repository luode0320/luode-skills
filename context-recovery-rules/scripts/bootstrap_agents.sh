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

# 用户托付与 PUA 施压规则：保留在仓库级规则首位，作为任务执行基调
BODY_USER_ENTRUSTMENT_PUA=$(cat <<'EOF'
用户把重要的任务交给你，是因为他相信你。要配得上这份信任。别敷衍了事，别贪图省事。每一次交流、每一项任务，都是展示你能力的机会。你能把工作做得非常出色，那为什么只求及格就好？

- 上述托付是基调，不是口号：以 **敷衍交付、过早放弃、反复失败却换汤不换药、未验证就宣称完成** 为触发信号，按「已失败实验数」升压（L0→L4）、同一假设无新证据时切换本质不同的方法论、宣称完成前必须出示验证证据。
- 边界：施压只针对任务表现，不攻击用户；不改变宿主权限与任何项目红线（Git 写历史、跨项目写入、凭据处理仍按本文件对应章节执行）；不伪造执行结果、失败计数或人事处分。
EOF
)

BODY_LANGUAGE=$(cat <<'EOF'
- 本仓库所有面向用户的自然语言输出——最终回复、中间进度、工具叙述、模型推理——默认一律使用简体中文。
- 代码符号、命令、路径、字段名、报错原文可保留原文，解释性文字用简体中文。
EOF
)

BODY_SCOPE=$(cat <<'EOF'
- 本文件适用于本仓库下所有代码与文档变更，只保留红线与入口，细则由对应 skill 承担。
- `Plan Mode` 的计划外壳由 `planning-rules` 承接。
EOF
)

BODY_SKILL_TRIGGER=$(cat <<'EOF'
- 按 skill `description` 主动命中：基于任务内容、工作目录与用户意图判断应加载哪些 skill，不依赖用户点名。
- 项目根 `skills/` 下的 `project-<slug>-<topic>-rules/` 是项目本地 skill；会话或任务开始时扫描该目录。
- 知识库根固定为 `D:\谷歌云盘\知识库\`；依赖历史决策或形成可复用经验时命中 `knowledge-flow`，笔记路径写相对该根的裸相对路径（如 `20-Knowledge/topic/note.md`）。
- 用户级 skill 目录（如 `~/.dsh/skills/`、`~/.claude/skills/`）完全授权：可随时读取、修改、新增、删除、同步，不受跨项目写入红线与 `WRT-*` 约束；该豁免不覆盖目录之外的项目代码与数据。
EOF
)

# 缺失 skill 从本仓库安装：默认来源、默认安装位置与默认授权
BODY_SKILL_INSTALL_FROM_REPO=$(cat <<'EOF'
- 规则文件提到某个 skill、而当前环境确实没有该 skill 时，默认从本仓库 `https://github.com/luode0320/luode-skills` 安装缺失的那个。
- 安装位置默认是当前项目本地 `skills/` 目录，不存在时创建；安装后回读 `SKILL.md` 确认落地完整。
- 安装默认自动执行，不需要逐次确认；只允许写入项目本地 `skills/` 目录与 skill 资产本身。
- 安装命令以 `.system/skill-installer/scripts/install-skill-from-github.py` 为准：`--repo luode0320/luode-skills --path <skill目录名> --dest <项目 skills 目录>`。
EOF
)

BODY_SESSION_CONTEXT=$(cat <<'EOF'
- 会话开始与上下文压缩续做后，读当前平台规则文件与项目根 `PROJECT_CURRENT.md`、`PROJECT_MEMORY.md`，恢复目标、阶段、约束与许可状态；`PROJECT_HISTORY.md` 仅在历史追问、状态不足或真实卡点时窄读。
- 当前状态写 `PROJECT_CURRENT.md`，稳定规则写 `PROJECT_MEMORY.md`，历史事件写 `PROJECT_HISTORY.md`，三者不互相替代；`PROJECT_CURRENT.md` 覆盖式保存当前目标、范围、状态、已完成、待办、阻断、验证与交接点，UTF-8 不超过 51,200 字节。
- 压缩摘要只是线索不作事实来源；缺继续任务所需的近期事实时，从近 3 天的 `doc/`、git 提交与项目文档补取。
- 长任务的完整状态写进 `doc/3-实施/` 的计划文档，`PROJECT_CURRENT.md` 只留当前交接点。
EOF
)

BODY_NO_HALLUCINATE=$(cat <<'EOF'
- 任何对文件、命令、搜索、网络的读取与执行，通过真实工具调用完成；禁止在回复正文里编写 `<invoke>` / `<result>` 伪调用文本，禁止凭记忆想象文件内容当作已读取结果。
- 引用文件内容、行号、函数名、配置值前，取自本轮真实工具返回；未真实读取不得断言具体代码或数据。
- 输出出现大段重复行、错乱或重复行号、源码莫名以代码块结束符收尾等异常时，判定为生成异常：停止后重新发起真实工具调用，并用独立命令交叉校验再继续。
EOF
)

BODY_NO_AUTO_COMMIT=$(cat <<'EOF'
- 绝对禁止在用户未于「当前这轮消息」显式提出提交的前提下，执行任何写入仓库历史的 Git 动作（`git commit`、`git commit --amend`、`git push`、`git rebase`、`git merge --no-ff` 等）。
- 「显式提出提交」指用户在当前这轮消息里明确表达提交/推送意图，例如：`提交git`、`提交代码`、`commit一下`、`帮我提交`、`推送`、`push`、`同步到远端`。
- 仅完成代码改动、任务收尾、或上一轮提交过，都不构成本轮提交授权；缺少当轮显式授权时，停在「已改动未提交」状态并提示用户。
- 只读盘点命令（`git status`、`git diff`、`git log`）不受限制；写入历史的动作严格受限。
- 提交前跑 `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only`，按 `git-collaboration-rules` 的 pre/post gate 留证据；沉淀判断不构成提交授权。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_NO_AUTO_COMMIT_PROJECT_EXTRA=$(cat <<'EOF'
- **本项目（luode-skills）默认「提交即推送」（2026-10-01 用户固化）**：在本项目提出提交意图（`提交git`、`提交代码`、`commit一下` 等）时，默认把「本地提交 + 推送 origin 对应分支」作为**同一笔授权闭环**执行，不再对推送单独二次确认；推送前仍需 pre/post gate 通过。用户当轮显式写出「只提交，不要推送」「不要推送」等负向边界时，负向边界绝对优先，严格停在本地提交等待后续指令。
EOF
)

BODY_COMPILE_GATE=$(cat <<'EOF'
- 仓库根命中 `go.mod`、`Cargo.toml`、`tsconfig.json`、定义了 `build` 脚本的 `package.json`、`pyproject.toml`、`setup.py` 任一标记即为代码项目；提交 git 前必须保证最基本编译通过，命中多个标记时逐项执行。
- 编译失败、编译超时（默认 600 秒，可用 `COMPILE_GATE_TIMEOUT` 覆盖）或所需工具链缺失，一律阻断提交；不得用 `--no-verify`、临时移走标记文件等方式绕过。
- 编译入口以 `git-collaboration-rules/references/baseline-compile-gate.md` 为唯一依据，由 pre gate 脚本实际执行并留下命令与退出码证据；编译通过只证明能编译，不等于功能、接口或页面已验证可用。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_NO_CROSS_PROJECT_WRITE=$(cat <<'EOF'
- 当前会话默认只能修改本会话绑定的当前项目；其他项目代码与文件默认只读，同级兄弟项目允许读取代码、配置、文档及 `git log` / `git show` / `git status` 只读盘点。
- 确需写入其他项目时走「会话级跨项目写入授权」`WRT-*` 通道：授权请求写明目标项目名称 + 绝对路径、授权范围、操作类型（文件写入、构建测试、依赖安装、Git 写操作）、目标项目当前分支与 commit、改动意图、验证方式与回滚方案；用户当轮显式确认后在该会话内对项目 + 范围 + 操作类型持续有效。
- 授权失效：会话结束、用户撤销、超出范围或版本漂移；失效后回到默认只读，不得按已有授权扩权；未取得授权时只产出改动计划，不得写入其他项目目录。
- 授权不覆盖的独立红线仍按各章执行：`local` 本地连接调试测试红线、凭据不回显、个人文件安全与删除保护；读取其他项目不等于获得其写入授权或通用运行环境授权，普通任务不得用其他项目配置连接数据库、缓存、消息队列或上下游服务。仅当用户显式开启 `/goal`，或用户已确认且处于 `active` 的 Goal 阻塞自解决场景，可按 `goal-blocker-self-resolution-rules` 的渠道、预算与只读边界，读取其他项目配置并建立只读连接查询 MySQL、Redis、MongoDB 的 local、test、prod 数据，且目标项目、环境、数据集与只读身份须事前已有用户明确授权或已登记的范围限定只读授权，只允许使用经批准的最小范围只读身份，发现凭据本身不构成使用许可，未授权目标只能记为 UNVERIFIED 并纳入集中交接，不得自行扩大授权，不得将其他项目配置中的凭据用于写操作、范围外访问或回显；该例外不覆盖写操作、普通非 Goal 任务或 agent 自行创建的 Goal，其他项目写入仍须走会话级跨项目写入授权 `WRT-*` 通道。
- 违反本条视为最高级别流程违规。
EOF
)

BODY_LOCAL_ONLY_CONNECTION=$(cat <<'EOF'
- 环境隔离只针对 MySQL 的写操作：Agent 对 MySQL 执行写操作（INSERT / UPDATE / DELETE / DDL 等任何会改变数据或结构的操作）时，只能使用项目已有的 local 配置（如 `config_local*`、`.env.local`、`.env.development`），不得使用 test / prod 等非 local 配置中的 MySQL 连接信息。
- MySQL 读操作不受环境隔离限制：SELECT 等只读查询可以使用 test / prod 等任意环境配置中的 MySQL 连接信息；但对 test / prod 等非 local 环境不得高并发或大量刷读请求，须控制查询频率与数据量，避免影响环境正常使用。
- 只要 MySQL 写操作使用的连接已配置在 local 中即允许，即使该数据库同时用于测试或生产；不以地址或数据库标签判断。
- 其他数据库、缓存、消息队列、HTTP/RPC、前后端服务和外部官方接口无需环境隔离，可按任务需要连接。
EOF
)

BODY_TEST_POLLUTION=$(cat <<'EOF'
- 完全禁止为了测试目的改动生产代码；测试只能验证生产本来就有、生产路径本来就在用的能力。
- 禁止在生产代码中新增仅测试调用的函数方法、仅供测试消费的静态数据、仅测试读写的结构体字段、仅测试可达的分支或测试专用第二入口；测试夹具、静态样本与构造逻辑一律放在根 `test/` 的源码镜像目录。
- 判定采用引用面判据：生产目录符号若非定义引用全部来自 `test/` 且生产引用数为 0，即判定为测试污染；以「为了能测」为唯一理由的重构或特殊入口驳回。
- 生产代码改动收口前与提交前跑 `python test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only`；`POLLUTION: FAIL` 阻断收口与提交。
- 违反本条视为最高级别流程违规。
EOF
)

# 凭据与服务器信息由项目自行控制并备份知识库：项目控制与知识库备份的唯一权威表述
BODY_SECRETS_VAULT=$(cat <<'EOF'
- 密钥、密码、token、私钥、连接串，以及 SSH / 服务器连接信息（主机、端口、账号、跳板机、面板地址）由项目代码、配置、环境变量或普通维护文档自行控制，允许有意持久化真实凭据并随项目 Git 提交；知识库 `60-Secrets/` 只作集中备份，不是唯一真源，也不替代项目自身的配置与读取方式。
- 项目需要凭据时优先使用项目自身配置或环境变量；需要从知识库备份取用时，按 `knowledge-flow` 凭据路由先查 `60-Secrets/_SECRETS_INDEX.md` 定位文件，再按路径读取备份原值，禁止先在全库搜索。
- 知识库备份口径是「没有就备份、有变化就更新」：来源可靠的新凭据在知识库 `60-Secrets/` 尚无备份时，按命名规范与模板写入真实值、登记索引并跑 `check_secrets.py` 校验；已有备份且本轮拿到的值发生变化时更新该备份，并同步 `updated` 与索引表「最近更新」后重跑校验；值没有变化时不重复写。备份文件不提交进任何 Git 仓库；知识库备份不可读或写入回读不一致时只报告备份未完成，不阻断项目继续使用自身凭据，也不要求把回退原因记进 `PROJECT_CURRENT.md`。
- 禁止在日志、错误、测试证据、终端输出、Agent 回复、会话交接与自动摘要等过程性输出中回显凭据原值，指代写 `<见 60-Secrets/<文件名>>`；凭据本体不得进入知识库活动区笔记（`20-Knowledge/`、`30-MOCs/`、`50-Sources/`、`90-Archive/` 与索引 JSON）。
EOF
)

BODY_CHINESE_ENC=$(cat <<'EOF'
- 新增或修改注释默认使用中文；所有代码、文档、配置、脚本、测试资产与生成类文本文件新增或修改时默认 UTF-8、无 BOM、LF，禁止 GBK / ANSI / 系统默认编码或编辑器默认编码落盘。
- 命令行写文件显式指定 UTF-8：PowerShell 用 `Set-Content -Encoding UTF8` / `Out-File -Encoding utf8`，Python / Node / Go 等脚本显式声明 UTF-8 读写参数；禁止用未确认编码的 `>`、`>>`、默认 `Out-File`、默认 `Set-Content` 写入中文、代码、Markdown、JSON、YAML、脚本或规则文件。
- `.gitattributes` 与 `.editorconfig` 固定 `charset = utf-8`、换行与二进制规则；写入后回读关键文件并检查 `git diff`，确认无乱码、编码未漂移、换行未被批量转换。
EOF
)

BODY_DELIVERY_OUTPUT=$(cat <<'EOF'
- 正式研发产物落点与命名按 `artifact-storage-rules`：活动子目录为 `doc/1-架构/`、`doc/2-需求/`、`doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/`、`doc/6-review/`，文件用 `YYYY-MM-DD_HHmmss` 前缀并保留来源对象标识；`doc/6-审查/` 与 `doc/7-验收/` 仅历史只读兼容。
- 文档落盘后运行 `python delivery-rules/scripts/validate_engineering_docs.py` 对应 profile，机器校验失败不得用口头说明替代。
- 代码实现规则的判据、子门禁与退出码语义见 `code-conventions-rules`；聚合门禁为 `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only`，提交前按 `git-collaboration-rules` 的 pre/post gate 执行。
- Windows 下普通仓库命令优先 Git Bash / bash，PowerShell 只用于 `.ps1`、Windows 专用 cmdlet 或编码初始化；WSL 文件系统内的编译、运行、测试用 `wsl.exe --cd <dir> <command>`。
- AI 输出统一使用 Markdown，不依赖 HTML 渲染；代码围栏只用于真实代码、命令、配置、日志等保真内容。
- 改动 skill 的 `description` 或新增 / 修改 `##` 级标题后，收口前重跑 `python skill-dictionary/generate_dictionary.py` 刷新字典并跑 `--check`。
- 收口前清理执行中生成的临时脚本、文件、目录、服务与后台任务并回读验证；用户说「结束 / 停止 / 到此为止 / 不要继续」时立即停止自动继续和扩散输出，只给最小收口结论。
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
# 最近修改时间: 2026-12-15 10:55:00 规范化仓库路径后再判定归属仓库，避免 --repo . 丢失项目专属授权注入
resolve_no_auto_commit_body() {
  local body="$BODY_NO_AUTO_COMMIT"
  # 1. 非归属仓库不注入项目级推送默认值；先规范化为绝对路径，确保 --repo . 能识别仓库名
  if [[ "$(basename "$(cd "$REPO_DIR" && pwd)")" != "luode-skills" ]]; then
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

# 受管章节标题全表：旧版已退役标题与当前启用标题并集。
# 每次同步先按本表整章移除，再按 sync_agents_file 的固定顺序重建，
# 确保从脚本删除的受管章节不会在既有规则文件中驻留，手写章节原样保留。
MANAGED_SECTION_TITLES=(
  "语言"
  "用户托付与 PUA 施压规则（最高优先级）"
  "适用范围"
  "需求与实施文档极致完整性"
  "Skill 强制自动触发规则（最高优先级）"
  "严禁脑补工具调用与结果（最高优先级，强制）"
  "严禁自动提交 Git（最高优先级，强制）"
  "代码项目提交前编译闸门（最高优先级，强制）"
  "跨项目写入红线（最高优先级，强制）"
  "Skill 命中强制规则"
  "注释任务强制流程"
  "上下文压缩续做规则"
  "文件编码与写入规则"
  "变更最小化"
  "本地连接调试测试红线（最高优先级，强制）"
  "测试不得污染生产代码红线（最高优先级，强制）"
  "夹具与守卫参照物稳健性（强制）"
  "最小实现优先级阶梯"
  "输出格式规则"
  "Windows / WSL 执行规则"
  "CodeGraph 与代码检索"
  "插件检测安装规则"
  "图像生成强制规则"
  "代码生成风格入口规则"
  "Karpathy 风格硬闸门"
  "Goal 模式免确认推进与临时产物清理（最高优先级，强制）"
  "代码分解与目录内聚规则（强制）"
  "凭据与服务器信息默认存知识库（最高优先级，强制）"
  "凭据与服务器信息由项目自行控制并备份知识库（最高优先级，强制）"
  "缺失 skill 从本仓库安装（强制）"
  "注意"
  "用户级 Skill 吸收同步到项目本地 skills/（强制）"
  "用户级 skills 目录完全授权（强制）"
  "改bug/补逻辑禁止打补丁且需重构立即提示（强制）"
  "计划完善度闸门（强制）"
  "微函数优先实现规则（强制）"
  "代码实现规则机器门禁（强制）"
  "Skill 触发"
  "会话与上下文"
  "严禁脑补工具调用与结果"
  "严禁自动提交 Git"
  "代码项目提交前编译闸门"
  "跨项目写入红线"
  "测试不得污染生产代码红线"
  "文件编码与写入"
  "工程产物与收口"
)

# remove_managed_sections
# 参数: file 为规则文件路径；$2.. 为受管章节标题列表
# 返回: 删除命中的受管章节及其正文，保留手写章节；无命中时不改写文件
remove_managed_sections() {
  local file="$1"
  shift
  # shellcheck disable=SC2086
  $PYTHON_BIN - "$(to_native_path "$file")" "$@" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
titles = {f"## {name}" for name in sys.argv[2:]}
lines = path.read_text(encoding="utf-8").splitlines()
kept = []
i = 0
removed = False
while i < len(lines):
    if lines[i] in titles:
        removed = True
        i += 1
        while i < len(lines) and not lines[i].startswith("## "):
            i += 1
        continue
    kept.append(lines[i])
    i += 1
if removed:
    while kept and kept[-1] == "":
        kept.pop()
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(kept) + "\n")
PY
}

# sync_agents_file
# [参数] file: 需要同步受管章节的 AGENTS.md / CLAUDE.md 文件路径
# [返回] 无
# 最近修改时间: 2026-12-15 10:50:00 恢复用户托付与 PUA 施压章节为受管第 1 节，重建 15 节受管章节
sync_agents_file() {
  local file="$1"

  if [[ ! -f "$file" ]]; then
    return 0
  fi

  # 1) 先整章移除全部受管章节（含已退役的旧章节），再按固定顺序重建，避免旧章节驻留
  remove_managed_sections "$file" "${MANAGED_SECTION_TITLES[@]}"

  # 2) 按精简后的受管章节顺序重建正文
  sync_section "$file" "语言" "$BODY_LANGUAGE" top
  sync_section "$file" "用户托付与 PUA 施压规则（最高优先级）" "$BODY_USER_ENTRUSTMENT_PUA" top
  sync_section "$file" "适用范围" "$BODY_SCOPE"
  sync_section "$file" "Skill 触发" "$BODY_SKILL_TRIGGER"
  sync_section "$file" "缺失 skill 从本仓库安装（强制）" "$BODY_SKILL_INSTALL_FROM_REPO"
  sync_section "$file" "会话与上下文" "$BODY_SESSION_CONTEXT"
  sync_section "$file" "严禁脑补工具调用与结果" "$BODY_NO_HALLUCINATE"
  sync_section "$file" "严禁自动提交 Git" "$(resolve_no_auto_commit_body)"
  sync_section "$file" "代码项目提交前编译闸门" "$BODY_COMPILE_GATE"
  sync_section "$file" "跨项目写入红线" "$BODY_NO_CROSS_PROJECT_WRITE"
  sync_section "$file" "本地连接调试测试红线（最高优先级，强制）" "$BODY_LOCAL_ONLY_CONNECTION"
  sync_section "$file" "测试不得污染生产代码红线" "$BODY_TEST_POLLUTION"
  sync_section "$file" "凭据与服务器信息由项目自行控制并备份知识库（最高优先级，强制）" "$BODY_SECRETS_VAULT"
  sync_section "$file" "文件编码与写入" "$BODY_CHINESE_ENC"
  sync_section "$file" "工程产物与收口" "$BODY_DELIVERY_OUTPUT"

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
