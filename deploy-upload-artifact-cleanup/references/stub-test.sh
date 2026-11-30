#!/bin/bash
# 部署上传产物回收的通用桩测：用假 docker / curl 跑「真实远端脚本」，不连任何服务器。
#
# 前置：先用同目录的 extract-workflow-scripts.py 把 workflow 里的 script 抽成文件
#   python references/extract-workflow-scripts.py .github/workflows/deploy.yml deploy ./stub
#
# 用法：
#   STUB_PREFIX=sanar \
#   STUB_DEPLOY_SH=./stub/step5.sh \
#   STUB_CLEANUP_SH_SUCCESS=./stub/step6-success.sh \
#   STUB_CLEANUP_SH_FAILURE=./stub/step6-failure.sh \
#   bash references/stub-test.sh
#
# 可选环境变量：
#   STUB_UPLOAD_SUBDIR  上传落暂存子目录时填它（例如 incoming），夹具会一起铺进去
#   STUB_RUNNING        探活返回值（默认 true）；给 false 即触发「容器起不来」分支
#   STUB_WORK           临时目录的父目录（默认 ${TMPDIR:-/tmp}）
#
# 断言覆盖：失败路径删包、变异对照、全绿路径、收尾成功/失败两态、半截文件后缀、
# 守卫有效性（同名目录不得静默通过）、邻居产物与数据目录不被误删、POSIX(sh) 兼容、
# 探活失败回滚且不留包、历史备份副本回收。
set -u

: "${STUB_PREFIX:?需要 STUB_PREFIX（产物前缀，例如 sanar）}"
: "${STUB_DEPLOY_SH:?需要 STUB_DEPLOY_SH（抽出的部署脚本）}"
: "${STUB_CLEANUP_SH_SUCCESS:?需要 STUB_CLEANUP_SH_SUCCESS（收尾步骤 success 版）}"
: "${STUB_CLEANUP_SH_FAILURE:?需要 STUB_CLEANUP_SH_FAILURE（收尾步骤 failure 版）}"

WORK="$(mktemp -d "${STUB_WORK:-${TMPDIR:-/tmp}}/deploy-cleanup-stub.XXXXXXXX")" || exit 2
trap 'rm -rf "$WORK"' EXIT
# 归一成 POSIX 路径再进 PATH：Windows 形态的 `C:/x/y` 放进 PATH 会被冒号切成
# `C` 和 `/x/y` 两段，于是桩 docker 永远 command not found（rc=127，看起来
# 像脚本自己的错）。
WORK="$(cd "$WORK" && pwd -P)" || { echo "bad STUB_WORK: $WORK"; exit 2; }
BIN="$WORK/bin"
mkdir -p "$BIN"

# 假 docker：记录调用；load 是否失败由 STUB_LOAD_FAIL 控制
cat > "$BIN/docker" <<'EOS'
#!/bin/sh
echo "docker $*" >> "$STUB_LOG"
if [ "$1" = "load" ] && [ -n "${STUB_LOAD_FAIL:-}" ]; then
  echo "stub: load failed" >&2
  exit 1
fi
# `docker inspect -f '{{.State.Running}}'`：必须回 true/false 而不是空串，
# 否则「容器没起来」的分支恒为真，全绿路径也跟着假失败。
if [ "$1" = "inspect" ]; then
  echo "${STUB_RUNNING:-true}"
  exit 0
fi
exit 0
EOS
chmod +x "$BIN/docker"

# 假探活：两个常见客户端都放行，让部署脚本能走到收尾而不是卡在轮询
for c in curl wget; do
  cat > "$BIN/$c" <<'EOS'
#!/bin/sh
exit 0
EOS
  chmod +x "$BIN/$c"
done

export PATH="$BIN:$PATH"
export STUB_LOG="$WORK/docker-calls.log"

PASS=0
FAIL=0
check() { # check <描述> <期望> <实际>
  if [ "$2" = "$3" ]; then
    PASS=$((PASS + 1)); echo "  ok   $1"
  else
    FAIL=$((FAIL + 1)); echo "  FAIL $1 (期望=$2 实际=$3)"
  fi
}
leftovers() { # leftovers <目录>：前缀残留（tar / 半截 / 临时），递归两层（暂存子目录也算）
  find "$1" -maxdepth 2 \( -name "${STUB_PREFIX}.tar" -o -name "${STUB_PREFIX}.tar.part" -o -name "${STUB_PREFIX}.tar.tmp" \) -print 2>/dev/null | grep -c . || true
}
yesno() { [ "$1" = "yes" ] && echo yes || echo no; }
has() { [ -e "$1" ] && echo yes || echo no; }
fresh() { # fresh <目录>
  rm -rf "$1"; mkdir -p "$1/uploads" "$1/logs" "$1/data"
}
seed() { # seed <目录>：本次包 + 历史包 + 半截包 + 邻居产物 + 数据文件
  # 上传落在暂存子目录的形态（incoming/ 之类）要一起铺，否则部署脚本第一句
  # `[ ! -s "${APP_DIR}/incoming/x.tar" ]` 就退出，桩测跑的不是主路径。
  if [ -n "${STUB_UPLOAD_SUBDIR:-}" ]; then
    mkdir -p "$1/$STUB_UPLOAD_SUBDIR"
    printf 'fake-tar' > "$1/$STUB_UPLOAD_SUBDIR/${STUB_PREFIX}.tar"
  fi
  printf 'fake-tar' > "$1/${STUB_PREFIX}.tar"
  printf 'fake' > "$1/${STUB_PREFIX}-20261101.tar"
  printf 'half' > "$1/${STUB_PREFIX}.tar.part"
  printf 'half' > "$1/${STUB_PREFIX}.tar.tmp"
  printf 'neighbor' > "$1/other-project.tar"
  printf 'data' > "$1/uploads/user-file.bin"
}

echo "== 1. 部署脚本：docker load 失败必须删包并 exit 1 =="
export STUB_APP_DIR="$WORK/app1"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
STUB_LOAD_FAIL=1 bash "$STUB_DEPLOY_SH" > "$WORK/out1.log" 2>&1
check "load 失败退出码为 1" "1" "$?"
check "本次包已删" "no" "$(has "$D/${STUB_PREFIX}.tar")"
check "同前缀邻居包保留" "yes" "$(has "$D/${STUB_PREFIX}-20261101.tar")"
check "半截包已删" "no" "$(has "$D/${STUB_PREFIX}.tar.part")"
check "邻居产物保留" "yes" "$(has "$D/other-project.tar")"
check "uploads 目录保留" "yes" "$([ -d "$D/uploads" ] && echo yes || echo no)"
check "uploads 内文件保留" "yes" "$(has "$D/uploads/user-file.bin")"

echo "== 2. 变异对照：删掉 trap 行，同一失败场景必须残留 =="
export STUB_APP_DIR="$WORK/app2"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
sed 's/^\([[:space:]]*\)trap /\1# trap (mutation) /' "$STUB_DEPLOY_SH" > "$WORK/deploy_no_trap.sh"
STUB_LOAD_FAIL=1 bash "$WORK/deploy_no_trap.sh" > "$WORK/out2.log" 2>&1
check "去掉 trap 退出码仍为 1" "1" "$?"
check "去掉 trap 后本次包残留（证明断言绑在 trap 上）" "yes" "$(has "$D/${STUB_PREFIX}.tar")"

echo "== 3. 部署脚本：全绿路径不残留 =="
export STUB_APP_DIR="$WORK/app3"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
: > "$STUB_LOG"
bash "$STUB_DEPLOY_SH" > "$WORK/out3.log" 2>&1
check "全绿路径退出码为 0" "0" "$?"
check "全绿路径后前缀残留数为 0" "0" "$(leftovers "$D")"
check "全绿路径调用过 image prune" "yes" "$(yesno "$([ "$(grep -c '^docker image prune' "$STUB_LOG")" -ge 1 ] && echo yes)")"

echo "== 4. 收尾步骤：成功态清干净且不误删 =="
export STUB_APP_DIR="$WORK/app4"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
: > "$STUB_LOG"
bash "$STUB_CLEANUP_SH_SUCCESS" > "$WORK/out4.log" 2>&1
check "收尾成功态退出码为 0" "0" "$?"
check "收尾后前缀残留数为 0" "0" "$(leftovers "$D")"
check "收尾后邻居产物保留" "yes" "$(has "$D/other-project.tar")"
check "收尾后同前缀邻居包保留" "yes" "$(has "$D/${STUB_PREFIX}-20261101.tar")"
check "收尾后 uploads 保留" "yes" "$([ -d "$D/uploads" ] && echo yes || echo no)"
check "成功态调用过 image prune" "yes" "$(yesno "$([ "$(grep -c '^docker image prune' "$STUB_LOG")" -ge 1 ] && echo yes)")"

echo "== 5. 收尾步骤：失败态必须删净（prune 是否门控由脚本自己的回滚策略决定）=="
export STUB_APP_DIR="$WORK/app5"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
: > "$STUB_LOG"
bash "$STUB_CLEANUP_SH_FAILURE" > "$WORK/out5.log" 2>&1
check "收尾失败态退出码为 0（清理本身成功）" "0" "$?"
check "失败态前缀残留数为 0" "0" "$(leftovers "$D")"
check "失败态不回收悬空镜像" "0" "$(grep -c '^docker image prune' "$STUB_LOG")"

echo "== 6. 守卫有效性：同名目录不能静默通过（要么删掉、要么判红）=="
export STUB_APP_DIR="$WORK/app6"; D="$STUB_APP_DIR"; fresh "$D"
mkdir -p "$D/${STUB_PREFIX}.tar"   # 目录占位：`ls *.tar` 在这种形状上会假通过
bash "$STUB_CLEANUP_SH_SUCCESS" > "$WORK/out6.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then
  check "同名目录仍在时判红" "1" "1"
elif [ ! -e "$D/${STUB_PREFIX}.tar" ]; then
  check "同名目录被清理脚本一并删掉（rm -rf 语义）后退出码 0" "0" "0"
else
  check "同名目录仍在却 exit 0（回读判据假通过）" "guard" "silent-pass"
fi

echo "== 7. POSIX 兼容：用 sh 跑收尾步骤 =="
export STUB_APP_DIR="$WORK/app7"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
sh "$STUB_CLEANUP_SH_SUCCESS" > "$WORK/out7.log" 2>&1
check "sh 下退出码为 0" "0" "$?"
check "sh 下目标残留数为 0" "0" "$(leftovers "$D")"

echo "== 8. 容器起不来：必须回滚上一版，且不留包 =="
if grep -q 'State.Running' "$STUB_DEPLOY_SH"; then
  export STUB_APP_DIR="$WORK/app8"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
  : > "$STUB_LOG"
  STUB_RUNNING=false bash "$STUB_DEPLOY_SH" > "$WORK/out8.log" 2>&1
  rc=$?
  check "容器不健康时退出码为 1" "1" "$rc"
  check "回滚路径前缀残留数为 0" "0" "$(leftovers "$D")"
  check "回滚前把上一版留下了（docker image inspect / tag / rmi 被调用）" \
        "yes" "$(yesno "$(grep -qE '^docker (image inspect|image tag|tag)' "$STUB_LOG" && echo yes)")"
else
  echo "  skip 部署脚本没有探活分支"
fi

echo "== 9. 历史备份保留 =="
export STUB_APP_DIR="$WORK/app9"; D="$STUB_APP_DIR"; fresh "$D"; seed "$D"
mkdir -p "$D/archive"
printf 'old' > "$D/archive/${STUB_PREFIX}.tar.20260101_000000"
bash "$STUB_CLEANUP_SH_SUCCESS" > "$WORK/out9.log" 2>&1
check "清理退出码为 0" "0" "$?"
check "历史备份保留" "yes" "$(has "$D/archive/${STUB_PREFIX}.tar.20260101_000000")"

echo
echo "PASS=$PASS FAIL=$FAIL"
[ "$FAIL" -eq 0 ] || exit 1
