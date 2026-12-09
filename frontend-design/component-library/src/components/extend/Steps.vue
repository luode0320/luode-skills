<script setup lang="ts">
/* 步骤条：横向或纵向的工序进度，已完成打勾、当前高亮、未开始置灰。
   状态由 current 单一驱动，调用方不必自己算 done/active 两套标记。 */
import { computed } from 'vue'

export interface StepItem {
  title: string
  desc?: string
  /** 该步骤不可回退：仍在进度条上显示，但不响应点击与键盘落定 */
  disabled?: boolean
}

const props = withDefaults(defineProps<{
  current: number
  items: StepItem[]
  direction?: 'horizontal' | 'vertical'
  clickable?: boolean
  /** 当前步骤仍在处理中：标记换成旋转环，表示「已到达但未完成」 */
  loading?: boolean
  /** 当前步骤的状态：error 转红（提交失败等），finish 视同已完成，默认 process */
  status?: 'process' | 'error' | 'finish'
}>(), {
  direction: 'horizontal',
  loading: false,
  status: 'process',
})

const emit = defineEmits<{ (e: 'change', index: number): void }>()

const stateOf = computed(() => props.items.map((_, i) => {
  if (i < props.current) return 'done'
  if (i > props.current) return 'wait'
  return props.status === 'error' ? 'error' : props.status === 'finish' ? 'done' : 'active'
}))

/** [参数] index 步骤序号 [返回] 该步骤是否可落定：可点、不越界、未禁用、非处理中 */
function reachable(index: number) {
  if (!props.clickable || index > props.current) return false
  if (props.items[index]?.disabled) return false
  return !(props.loading && index === props.current)
}

function pick(index: number) {
  if (reachable(index)) emit('change', index)
}
</script>

<template>
  <ol :class="['x-steps', `is-${direction}`]">
    <li
      v-for="(item, i) in items"
      :key="item.title"
      :class="[
        'x-step',
        `is-${stateOf[i]}`,
        reachable(i) && 'is-clickable',
        item.disabled && 'is-disabled',
        loading && stateOf[i] === 'active' && 'is-loading',
      ]"
      :aria-current="stateOf[i] === 'active' || stateOf[i] === 'error' ? 'step' : undefined"
      :aria-disabled="item.disabled || undefined"
      :tabindex="reachable(i) ? 0 : undefined"
      @click="pick(i)"
      @keydown.enter.prevent="pick(i)"
      @keydown.space.prevent="pick(i)"
    >
      <span class="x-step-mark">
        <span v-if="stateOf[i] === 'error'" class="x-step-bang" aria-hidden="true">!</span>
        <span v-else-if="!(loading && stateOf[i] === 'active')" class="x-step-no">{{ i + 1 }}</span>
        <span v-else class="x-step-spin" aria-hidden="true" />
        <svg class="x-step-check" viewBox="0 0 24 24" aria-hidden="true">
          <path d="m6.8 12.4 3.6 3.6 6.8-7.4" />
        </svg>
      </span>
      <span class="x-step-text">
        <span class="x-step-title">{{ item.title }}</span>
        <span v-if="item.desc" class="x-step-desc">{{ item.desc }}</span>
      </span>
    </li>
  </ol>
</template>

<style scoped>
.x-steps { display: flex; gap: 0; margin: 0; padding: 0; list-style: none; }
.x-steps.is-vertical { flex-direction: column; }
.x-step {
  position: relative;
  flex: 1;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  min-width: 0;
  padding-right: 16px;
}
.x-steps.is-vertical .x-step { flex: none; padding: 0 0 22px; }
/* 连接线：横排在标记右侧，纵排在标记下方 */
.x-step:not(:last-child)::after {
  content: '';
  position: absolute;
  background: var(--line-strong);
}
.x-steps.is-horizontal .x-step:not(:last-child)::after {
  top: 13px;
  left: 30px;
  right: 6px;
  height: 1px;
}
.x-steps.is-vertical .x-step:not(:last-child)::after {
  top: 30px;
  bottom: 4px;
  left: 13px;
  width: 1px;
}
.x-step-mark {
  position: relative;
  z-index: 1;
  flex: none;
  width: 26px;
  height: 26px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 9999px;
  border: 1px solid var(--line-strong);
  background: var(--surface-solid);
  color: var(--ink-soft);
  font-size: var(--fs-sm);
  font-weight: 640;
  font-variant-numeric: tabular-nums;
  transition: background var(--ease-premium) .28s, color var(--ease-premium) .28s, border-color var(--ease-premium) .28s;
}
.x-step.is-done .x-step-mark { background: var(--lime-soft); border-color: transparent; color: var(--leaf-text); }

/* 数字与勾叠在同一格里：勾常驻、靠 dashoffset 一笔画出，数字淡出让位。
   原来用 v-if 二选一，勾是「凭空出现」——没有起点就没有笔顺可言。 */
.x-step-no { transition: opacity .18s var(--ease-reveal); }
.x-step.is-done .x-step-no { opacity: 0; }

.x-step-check {
  position: absolute;
  inset: 0;
  margin: auto;
  width: 15px;
  height: 15px;
  opacity: 0;
  transition: opacity .16s var(--ease-reveal) .1s;
}
.x-step.is-done .x-step-check { opacity: 1; }
.x-step-check path {
  fill: none;
  stroke: currentColor;
  stroke-width: 2.4;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 20;
  stroke-dashoffset: 20;
  transition: stroke-dashoffset .34s var(--ease-settle) .06s;
}
.x-step.is-done .x-step-check path { stroke-dashoffset: 0; }
.x-step.is-active .x-step-mark {
  background: var(--blue);
  border-color: transparent;
  color: var(--plate-ink);
  box-shadow: var(--e-accent);
}
/* 出错：与危险语义同一口径的红底红字，标记内换成叹号——颜色之外必须有第二个信号 */
.x-step.is-error .x-step-mark {
  background: var(--red-soft);
  border-color: transparent;
  color: var(--red-text);
}
.x-step.is-error .x-step-title { color: var(--red-text); }
.x-step.is-error .x-step-desc { color: var(--red-text); opacity: .78; }
.x-step-bang { font-size: var(--fs-body); font-weight: 760; line-height: 1; }
.x-step-text { display: flex; flex-direction: column; gap: 2px; min-width: 0; padding-top: 3px; }
.x-step-title { font-size: var(--fs-body); font-weight: 620; color: var(--ink-muted); }
.x-step.is-active .x-step-title { color: var(--ink); }
.x-step.is-done .x-step-title { color: var(--ink-muted); }
.x-step-desc { font-size: var(--fs-caption); color: var(--ink-faint); }
.x-step.is-clickable { cursor: pointer; }
.x-step.is-clickable:hover .x-step-title { color: var(--blue); }
/* 禁用步骤：结构与连接线照常保留，只把标记与文字降到不可操作对比度 */
.x-step.is-disabled .x-step-mark { background: var(--groove-bg); border-color: var(--line-strong); color: var(--ink-faint); }
.x-step.is-disabled .x-step-title { color: var(--ink-faint); }
.x-step.is-disabled.is-clickable { cursor: not-allowed; }
.x-step.is-disabled.is-clickable:hover .x-step-title { color: var(--ink-faint); }
/* 当前步骤处理中：环从 --line-strong 起笔、蓝色段匀速推进，与「结」语态区分开 */
.x-step-spin {
  width: 12px;
  height: 12px;
  border-radius: 9999px;
  border: 2px solid var(--line-strong);
  border-top-color: var(--plate-ink);
  animation: x-step-spin .8s linear infinite;
}
@keyframes x-step-spin { to { transform: rotate(360deg); } }
.x-step.is-clickable:focus-visible {
  outline: 2px solid var(--blue);
  outline-offset: 3px;
  border-radius: var(--r-sm);
}
/* 减少动态效果时直接停在可读终态，不留半截旋转 */
@media (prefers-reduced-motion: reduce) {
  .x-step-spin { animation: none; border-top-color: var(--line-strong); }
}
</style>
