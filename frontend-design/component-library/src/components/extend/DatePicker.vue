<script setup lang="ts">
/* 日期选择：用原生 Date 自绘月历网格，支持上下月切换、选日、今天与选中高亮。
   对外输出 YYYY-MM-DD 字符串；format 仅用于触发器上的显示文案。 */
import { computed, nextTick, onBeforeUnmount, ref } from 'vue'
import type { ControlSize } from '@/utils/controlSize'
import Icon from '@/components/Icon.vue'
import { overlayMenuEnter, overlayMenuLeave } from '@/composables/morph'
import { floatingLayerFor } from '@/composables/focus'
import { isDateDisabled } from '@/utils/dateGuard'

const props = withDefaults(defineProps<{
  modelValue?: string
  placeholder?: string
  disabled?: boolean
  clearable?: boolean
  format?: string
  /** 控件档位：触发器高度与字号随档位收放，四档全走 --control-h-* */
  size?: ControlSize
  /** 校验不通过：触发器加红描边，与 Select / TextInput 的 invalid 同一套语义 */
  invalid?: boolean
  /** 只读：可以打开面板查看与翻月，但不写回值 */
  readonly?: boolean
  /** 单日禁用：返回 true 的日期在面板里置灰且不可选，用来做「只能选工作日 / 不能选过去」 */
  disabledDate?: (date: Date) => boolean
  /** 最早可选日期（含）：YYYY-MM-DD，与 disabledDate 一起决定哪些日子可选 */
  minDate?: string
  /** 最晚可选日期（含）：YYYY-MM-DD */
  maxDate?: string
}>(), {
  placeholder: '请选择日期',
  format: 'YYYY-MM-DD',
  size: 'md',
})

const emit = defineEmits<{ (e: 'update:modelValue', value: string): void }>()

const WEEK = ['日', '一', '二', '三', '四', '五', '六']

const trigger = ref<HTMLElement | null>(null)
const menu = ref<HTMLElement | null>(null)
const open = ref(false)
const pos = ref({ top: 0, left: 0 })
/* 视图所在月份：只关心年月，日固定为 1 */
const view = ref(new Date())

/** [参数] date 目标日期 [返回] YYYY-MM-DD 字符串 */
function toIso(date: Date): string {
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${date.getFullYear()}-${m}-${d}`
}

/** [参数] value YYYY-MM-DD 串 [返回] 对应 Date，非法时返回 null */
function parse(value?: string): Date | null {
  if (!value) return null
  const [y, m, d] = value.split('-').map(Number)
  if (!y || !m || !d) return null
  const date = new Date(y, m - 1, d)
  return Number.isNaN(date.getTime()) ? null : date
}

const today = new Date()

/** [返回] 触发器上显示的日期文案 */
const display = computed(() => {
  const date = parse(props.modelValue)
  if (!date) return ''
  const map: Record<string, string> = {
    YYYY: String(date.getFullYear()),
    MM: String(date.getMonth() + 1).padStart(2, '0'),
    DD: String(date.getDate()).padStart(2, '0'),
  }
  return props.format.replace(/YYYY|MM|DD/g, token => map[token] ?? token)
})

/** [返回] 当前月的 6×7 日期网格，非本月单元格为 null */
const cells = computed(() => {
  const year = view.value.getFullYear()
  const month = view.value.getMonth()
  const first = new Date(year, month, 1)
  const start = first.getDay()
  const days = new Date(year, month + 1, 0).getDate()
  const out: Array<Date | null> = []
  for (let i = 0; i < start; i += 1) out.push(null)
  for (let d = 1; d <= days; d += 1) out.push(new Date(year, month, d))
  while (out.length % 7 !== 0) out.push(null)
  return out
})

/** [参数] step 月份偏移，-1 上月 / 1 下月 [返回] 无 */
function shiftMonth(step: number) {
  view.value = new Date(view.value.getFullYear(), view.value.getMonth() + step, 1)
}

/** [参数] date 待判定的日期 [返回] 是否不可选：disabledDate / minDate / maxDate 任一命中即禁用 */
function isDisabledDate(date: Date): boolean {
  return isDateDisabled(date, { minDate: props.minDate, maxDate: props.maxDate, disabledDate: props.disabledDate })
}

/** [参数] date 被点中的日期 [返回] 无：只读时只看不写，面板保持打开便于继续浏览 */
function pick(date: Date) {
  if (props.readonly || isDisabledDate(date)) return
  emit('update:modelValue', toIso(date))
  hide(true)
}

/** [返回] 无 */
function place() {
  const rect = trigger.value?.getBoundingClientRect()
  if (!rect) return
  const height = menu.value?.offsetHeight ?? 320
  const below = window.innerHeight - rect.bottom
  const top = below < height + 12 && rect.top > height + 12 ? rect.top - height - 6 : rect.bottom + 6
  const left = Math.max(8, Math.min(rect.left, window.innerWidth - 296))
  pos.value = { top, left }
}

/** [返回] 无 */
function bind() {
  document.addEventListener('pointerdown', onOutside, true)
  window.addEventListener('scroll', place, true)
  window.addEventListener('resize', place)
}

/** [返回] 无 */
function unbind() {
  document.removeEventListener('pointerdown', onOutside, true)
  window.removeEventListener('scroll', place, true)
  window.removeEventListener('resize', place)
}

/** [返回] 无 */
async function openMenu() {
  if (props.disabled || open.value) return
  view.value = parse(props.modelValue) ?? new Date()
  open.value = true
  place()
  bind()
  await nextTick()
  place()
}

/** [参数] refocus 关闭后是否把焦点还给触发器 [返回] 无 */
function hide(refocus = false) {
  if (!open.value) return
  open.value = false
  unbind()
  if (refocus) trigger.value?.focus()
}

/** [参数] event 指针事件 [返回] 无 */
function onOutside(event: PointerEvent) {
  const target = event.target as Node
  if (trigger.value?.contains(target) || menu.value?.contains(target)) return
  hide()
}

/** [返回] 无 */
function clear() {
  if (props.readonly) return
  emit('update:modelValue', '')
  trigger.value?.focus()
}

onBeforeUnmount(() => hide())
</script>

<template>
  <button
    ref="trigger"
    type="button"
    :class="['input-shell', 'x-date', size !== 'md' && `is-${size}`, invalid && 'is-invalid', readonly && 'is-readonly', disabled && 'is-disabled']"
    :disabled="disabled"
    aria-haspopup="dialog"
    :aria-expanded="open"
    @click="open ? hide(true) : openMenu()"
  >
    <Icon name="clock" :size="15" />
    <span :class="['x-date-value', !display && 'is-placeholder']">{{ display || placeholder }}</span>
    <span
      v-if="clearable && display && !disabled && !readonly"
      class="input-clear"
      role="button"
      aria-label="清空"
      @click.stop="clear"
    ><Icon name="x" :size="14" /></span>
    <Icon v-else class="x-date-caret" name="chevronDown" :size="15" />
  </button>
  <Teleport to="body">
    <Transition :css="false" @enter="overlayMenuEnter" @leave="overlayMenuLeave">
      <div
        v-if="open"
        ref="menu"
        class="x-date-menu m-float"
        :style="{ top: `${pos.top}px`, left: `${pos.left}px`, zIndex: floatingLayerFor(trigger) }"
      >
        <div class="x-date-head">
          <button type="button" class="x-date-nav" aria-label="上一月" @click="shiftMonth(-1)"><Icon name="chevronLeft" :size="15" /></button>
          <span class="x-date-title">{{ view.getFullYear() }} 年 {{ view.getMonth() + 1 }} 月</span>
          <button type="button" class="x-date-nav" aria-label="下一月" @click="shiftMonth(1)"><Icon name="chevronRight" :size="15" /></button>
        </div>
        <div class="x-date-week">
          <span v-for="w in WEEK" :key="w">{{ w }}</span>
        </div>
        <div class="x-date-grid">
          <button
            v-for="(cell, i) in cells"
            :key="i"
            type="button"
            :disabled="!cell || isDisabledDate(cell)"
            :class="[
              'x-date-cell',
              cell && toIso(cell) === modelValue && 'is-selected',
              cell && toIso(cell) === toIso(today) && 'is-today',
              cell && isDisabledDate(cell) && 'is-disabled',
            ]"
            @click="cell && pick(cell)"
          >{{ cell ? cell.getDate() : '' }}</button>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.x-date { width: 100%; cursor: pointer; text-align: left; color: var(--ink); }
/* 档位：触发器高度读 --control-h，字号读 --fs-control-*；md 是基线（上游 --control-h 36px）。
   面板宽度随档位微调，否则 lg 档的格子在 272px 里会挤成竖条。 */
.x-date.is-xs { --control-h: var(--control-h-xs); font-size: var(--fs-control-xs); }
.x-date.is-sm { --control-h: var(--control-h-sm); font-size: var(--fs-control-sm); }
.x-date.is-lg { --control-h: var(--control-h-lg); font-size: var(--fs-control-lg); }

/* 只读：仍可打开查看，但描边与光标不再暗示「可改」 */
.x-date.is-readonly { cursor: default; }
.x-date.is-readonly .x-date-caret { opacity: .5; }
.x-date-value { flex: 1; min-width: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: var(--fs-body); }
.x-date-value.is-placeholder { color: var(--ink-faint); }
/* 档位字号必须写在 .x-date-value 之后：它上面那条把字号写死成 --fs-body，
   先写的档位规则会被同优先级更靠后的声明覆盖，档位只改得动高度、改不动字。 */
.x-date.is-xs .x-date-value { font-size: var(--fs-control-xs); }
.x-date.is-sm .x-date-value { font-size: var(--fs-control-sm); }
.x-date.is-lg .x-date-value { font-size: var(--fs-control-lg); }
.x-date-caret { color: var(--ink-soft); flex: none; }
.x-date-menu { position: fixed; z-index: 120; width: 272px; padding: 10px; border-radius: var(--r-md); }
.x-date-head { display: flex; align-items: center; justify-content: space-between; padding: 0 2px 8px; }
.x-date-title { font-size: var(--fs-body); font-weight: 620; color: var(--ink); }
.x-date-nav {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border: 0;
  border-radius: var(--r-xs);
  background: transparent;
  color: var(--ink-soft);
  cursor: pointer;
  transition: background .15s var(--ease-reveal), color .15s var(--ease-reveal);
}
.x-date-nav:hover { background: var(--hover-bg); color: var(--ink); }
.x-date-week { display: grid; grid-template-columns: repeat(7, 1fr); padding-bottom: 4px; }
.x-date-week span { text-align: center; font-size: var(--fs-caption); color: var(--ink-faint); }
.x-date-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; }
.x-date-cell {
  height: 32px;
  border: 0;
  border-radius: var(--r-xs);
  background: transparent;
  color: var(--ink);
  font-size: var(--fs-body);
  font-variant-numeric: tabular-nums;
  cursor: pointer;
  transition: background .15s var(--ease-reveal), color .15s var(--ease-reveal);
}
.x-date-cell:hover:not(:disabled) { background: var(--hover-bg); }
.x-date-cell:disabled { cursor: default; }
/* 不可选日期：置灰并划掉，hover 不再点亮，避免被误当成可选 */
.x-date-cell.is-disabled { color: var(--ink-faint); opacity: .55; text-decoration: line-through; }
.x-date-cell.is-disabled:hover { background: transparent; }
.x-date-cell.is-today { color: var(--blue); font-weight: 640; }
.x-date-cell.is-selected { background: var(--blue); color: var(--plate-ink); font-weight: 640; box-shadow: var(--e-accent); }
</style>
