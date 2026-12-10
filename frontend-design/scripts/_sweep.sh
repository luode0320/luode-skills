#!/usr/bin/env bash
# 全量守卫跑批：逐条执行并汇总 rc 与末行结论。
# [用途] 一次遍历所有守卫，避免逐条手工调用漏项。
# [边界] 只跑不修；失败项由调用方按输出定位；存在失败项时以非零退出，避免整批假绿。
# 最近修改时间：2026-12-10 13:05:00；改动原因：Python 路径与项目根不再写死，失败项改为非零退出。
set -o pipefail
cd "$(dirname "$0")/.." || exit 1
export PYTHONUTF8=1
OUT=/tmp/guard-sweep.txt
: > "$OUT"

# Python 解释器探测：换机器或升级解释器后不再因绝对路径失效，让渲染类守卫整段空跑成假绿。
pick_python() {
  local candidate
  for candidate in python python3; do
    if command -v "$candidate" > /dev/null 2>&1; then
      printf '%s' "$candidate"
      return 0
    fi
  done
  return 1
}
PY=$(pick_python) || { echo "FATAL: 未找到可用的 Python 解释器（python / python3）" >&2; exit 2; }

run() {
  local name="$1"; shift
  local start=$(date +%s)
  "$@" > /tmp/one.log 2>&1
  local rc=$?
  local dur=$(( $(date +%s) - start ))
  local tail_line
  tail_line=$(grep -v '^[[:space:]]*$' /tmp/one.log | tail -1 | cut -c1-160)
  printf '%-38s rc=%-3s %4ss  %s\n' "$name" "$rc" "$dur" "$tail_line" | tee -a "$OUT"
}

# ---- 静态（不需要服务） ----
run "verify_fidelity"            $PY scripts/verify_fidelity.py --offline
run "fidelity_selftest"          $PY scripts/verify_fidelity_selftest.py
run "component_inventory"        $PY scripts/test_component_inventory.py
run "contracts_selftest"         $PY scripts/check_component_contracts.py --selftest
run "contracts"                  $PY scripts/check_component_contracts.py
run "component_categories"        node  scripts/check_component_categories.mjs
run "arco_parity"                $PY scripts/check_arco_parity.py
run "arco_component_parity"      $PY scripts/check_arco_component_parity.py
run "merged_claims_selftest"     $PY scripts/check_merged_claims.py --selftest
run "merged_claims"              $PY scripts/check_merged_claims.py
run "catalog_check"              node  scripts/build_component_catalog.mjs --check
run "demo_variants_check"        node  scripts/check_demo_variants.mjs
run "demo_events_check"          node  scripts/build_demo_events.mjs --check
run "a11y_wiring_selftest"       $PY scripts/check_a11y_wiring.py --selftest
run "a11y_wiring"                $PY scripts/check_a11y_wiring.py
run "state_wiring_selftest"      $PY scripts/check_state_wiring.py --selftest
run "state_wiring"               $PY scripts/check_state_wiring.py
run "font_overrides_check"       $PY -X utf8 -B scripts/build_font_overrides.py --check
run "accent_palettes_check"      $PY -X utf8 -B scripts/build_accent_palette.py --check
run "motion_overrides_check"     $PY -X utf8 -B scripts/build_motion_overrides.py --check
run "motion_language_selftest"   $PY -X utf8 -B scripts/check_motion_language.py --selftest
run "motion_language"            $PY -X utf8 -B scripts/check_motion_language.py
run "overlay_motion"             $PY scripts/check_overlay_motion.py
run "contrast"                   $PY scripts/check_contrast.py

# ---- 渲染类（需要 dev server） ----
# 注意：这一段不能与其它 Playwright 任务并发跑。实测并发时 CPU 抢占会让
# wait_for_selector(".g-cell") 在 30s 超时，报出假的「空页」失败；单独复跑即通过。
run "admin_coverage"             node  scripts/check_admin_component_coverage.mjs
run "shadow_clipping"            node  scripts/check_shadow_clipping.mjs
run "verify_keyboard"            $PY scripts/_verify_keyboard.py
run "verify_crystallize"         $PY scripts/_verify_crystallize.py
run "corner_occlusion"           $PY scripts/check_corner_occlusion.py
run "content_padding"            $PY scripts/check_content_padding.py
run "demo_style"                 $PY scripts/check_demo_style.py
run "demo_visibility"            $PY scripts/check_demo_visibility.py
run "demo_guides"                $PY scripts/check_demo_guides.py
run "demo_event_wiring"          $PY scripts/check_demo_event_wiring.py
run "demo_health_light"          $PY scripts/check_demo_health.py
run "demo_health_dark"           $PY scripts/check_demo_health.py --theme dark
run "help_tip"                   $PY scripts/check_help_tip_interaction.py

echo "=== 失败项 ===" | tee -a "$OUT"
FAILS=$(grep "rc=[^0]" "$OUT" || true)
if [ -n "$FAILS" ]; then
  printf '%s\n' "$FAILS" | tee -a "$OUT"
  exit 1
fi
echo "（无）" | tee -a "$OUT"
exit 0
