<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import type { ControlSize } from '@/utils/controlSize'
import Icon from '@/components/Icon.vue'
import { overlayMenuEnter, overlayMenuLeave } from '@/composables/morph'
import { floatingLayerFor } from '@/composables/focus'

export interface SelectOption {
  label: string
  value: string | number
  /** 树形选项的缩进层级 */
  depth?: number
  /** 选项分组：连续同组的选项只在组首渲染一次标题，标题本身不可选、不参与键盘序号 */
  group?: string
  disabled?: boolean
  hint?: string
  icon?: string
}
/** 字段名映射：对象的键名与内部结构不一致时声明，免去调用方逐条 map */
export interface SelectFieldNames {
  label?: string
  value?: string
  disabled?: string
  group?: string
}

/** 后端原始对象形状：键名由 fieldNames 决定，组件只按映射读值 */
type RawOption = Record<string, any>

type Value = string | number | null | undefined
/** 选择值的基础类型：多选时 modelValues 是该类型的数组 */
type SelectValue = string | number

const props = withDefaults(defineProps<{
  /** 单选值。多选时改用 modelValues——两条值通道分开，单选调用的类型与行为都不受影响 */
  modelValue?: Value
  /** 多选值：与 multiple 配合使用，写回走 update:modelValues */
  modelValues?: SelectValue[]
  options: Array<SelectOption | string | number>
  placeholder?: string
  filterable?: boolean
  clearable?: boolean
  disabled?: boolean
  invalid?: boolean
  emptyText?: string
  /** 选项仍在远程取数：面板显示骨架，不误报「无匹配项」 */
  loading?: boolean
  /** 多选：点选切换该项，面板不自动收起 */
  multiple?: boolean
  /** 多选时最多平铺几个标签，其余折叠成「+N」；置 0 表示全部平铺 */
  maxTagCount?: number
  /** 控件档位：四档全部走 --control-h-* 与 --fs-control-*，不接受像素入参 */
  size?: ControlSize
  /** 后端字段名映射：把对象数组直接喂进来时，按这三项读标签、值与禁用态 */
  fieldNames?: SelectFieldNames
  /** 快捷字段名：等价于 fieldNames.value，用于「对象数组 + 指定值字段」的极简写法 */
  valueKey?: string
}>(), {
  modelValue: '',
  modelValues: () => [],
  placeholder: '请选择',
  emptyText: '无匹配项',
  loading: false,
  multiple: false,
  maxTagCount: 2,
  size: 'md',
})
const emit = defineEmits<{
  (e: 'update:modelValue', value: Value): void
  (e: 'update:modelValues', value: SelectValue[]): void
}>()

const trigger = ref<HTMLElement | null>(null)
const menu = ref<HTMLElement | null>(null)
const searchInput = ref<HTMLInputElement | null>(null)
const open = ref(false)
const keyword = ref('')
const activeIndex = ref(-1)
const pos = ref({ top: 0, left: 0, width: 0 })
const listId = `sel-${Math.random().toString(36).slice(2, 8)}`

/**
 * 选项归一：字符串 / 数字直接当值；对象按 fieldNames 或原生键名读。
 * [参数] 无
 * [返回] 内部统一结构，后续选中、过滤、分组都只认这一份
 * 最近修改时间：2026-12-10 21:20:00；改动原因：补后端字段名映射，对象数组不必先逐条 map。
 */
const normalized = computed<SelectOption[]>(() => props.options.map(o => {
  if (typeof o !== 'object' || o === null) return { label: String(o), value: o as SelectValue }
  const raw = o as RawOption
  const keys = {
    label: props.fieldNames?.label,
    value: props.fieldNames?.value ?? props.valueKey,
    disabled: props.fieldNames?.disabled,
    group: props.fieldNames?.group,
  }
  // 没有映射时按内部原生键名读，行为与补映射之前完全一致
  if (!keys.label && !keys.value && !keys.disabled && !keys.group) return raw as SelectOption
  const value = keys.value ? raw[keys.value] : raw.value
  return {
    ...raw,
    label: String(keys.label ? raw[keys.label] : raw.label ?? value ?? ''),
    value: value as SelectValue,
    disabled: keys.disabled ? Boolean(raw[keys.disabled]) : raw.disabled,
    group: keys.group ? raw[keys.group] : raw.group,
  }
}))

/** 当前选中值统一成数组：多选读 modelValues，单选读 modelValue，判断逻辑只有一套 */
const selected = computed<SelectValue[]>(() => {
  if (props.multiple) return (props.modelValues ?? []).filter((v): v is SelectValue => v != null)
  const raw = props.modelValue
  return raw == null ? [] : [raw as SelectValue]
})
const selectedOptions = computed(() =>
  selected.value.map(v => normalized.value.find(o => o.value === v)).filter((o): o is SelectOption => !!o))
const current = computed(() => selectedOptions.value[0])
/** 多选标签平铺上限；maxTagCount 为 0 时不折叠 */
const shownTags = computed(() =>
  props.maxTagCount > 0 ? selectedOptions.value.slice(0, props.maxTagCount) : selectedOptions.value)
const hiddenTagCount = computed(() =>
  props.maxTagCount > 0 ? Math.max(0, selectedOptions.value.length - props.maxTagCount) : 0)

/** [参数] value 选项值 [返回] 该项是否已选 */
function isSelected(value: SelectValue) {
  return selected.value.includes(value)
}

const visible = computed(() => {
  const key = keyword.value.trim().toLowerCase()
  return key ? normalized.value.filter(o => o.label.toLowerCase().includes(key)) : normalized.value
})

/* 渲染行 = 分组标题行 + 选项行。分组标题只在「连续同组的第一项」前出现，
   因此过滤后仍能保证标题紧贴它管的那一段选项；index 记的是该选项在 visible
   里的位置，键盘 activeIndex 与 hover 高亮都按这个序号对齐，标题不占序号。 */
type SelectRow =
  | { kind: 'group'; label: string; key: string }
  | { kind: 'option'; option: SelectOption; index: number }

const rows = computed<SelectRow[]>(() => {
  const out: SelectRow[] = []
  visible.value.forEach((option, index) => {
    const group = option.group?.trim()
    if (group) {
      const prev = out[out.length - 1]
      const prevGroup = prev?.kind === 'group' ? prev.label : prev?.option.group?.trim() ?? ''
      if (group !== prevGroup) out.push({ kind: 'group', label: group, key: `g-${index}-${group}` })
    }
    out.push({ kind: 'option', option, index })
  })
  return out
})

function place() {
  const rect = trigger.value?.getBoundingClientRect()
  if (!rect) return
  const menuHeight = menu.value?.offsetHeight ?? 260
  const below = window.innerHeight - rect.bottom
  const top = below < menuHeight + 12 && rect.top > menuHeight + 12 ? rect.top - menuHeight - 6 : rect.bottom + 6
  const width = Math.max(rect.width, 160)
  const left = Math.min(rect.left, window.innerWidth - width - 8)
  pos.value = { top, left, width }
}

async function show() {
  if (props.disabled || open.value) return
  keyword.value = ''
  open.value = true
  activeIndex.value = Math.max(0, visible.value.findIndex(o => o.value === current.value?.value))
  place()
  await nextTick()
  place()
  if (props.filterable) searchInput.value?.focus()
  scrollActiveIntoView()
  document.addEventListener('pointerdown', onOutside, true)
  window.addEventListener('scroll', place, true)
  window.addEventListener('resize', place)
}

function hide(refocus = false) {
  if (!open.value) return
  open.value = false
  document.removeEventListener('pointerdown', onOutside, true)
  window.removeEventListener('scroll', place, true)
  window.removeEventListener('resize', place)
  if (refocus) trigger.value?.focus()
}

/** 单选写回 modelValue 并收起；多选切换该项到 modelValues、面板保持打开以便连续勾选 */
function pick(option: SelectOption) {
  if (option.disabled) return
  if (props.multiple) {
    const next = selected.value.includes(option.value)
      ? selected.value.filter(v => v !== option.value)
      : [...selected.value, option.value]
    emit('update:modelValues', next)
    return
  }
  emit('update:modelValue', option.value)
  hide(true)
}

/** [参数] value 待移除的标签值 [说明] 多选标签上的单个移除，不触发面板开合 */
function removeTag(value: SelectValue) {
  if (props.disabled) return
  emit('update:modelValues', selected.value.filter(v => v !== value))
}

/** 清空：多选写空数组，单选沿用原有空值约定（数字型给 null，其余给空串） */
function clearAll() {
  if (props.multiple) {
    emit('update:modelValues', [])
    return
  }
  emit('update:modelValue', typeof props.modelValue === 'number' ? null : '')
}

function onOutside(event: PointerEvent) {
  const target = event.target as Node
  if (trigger.value?.contains(target) || menu.value?.contains(target)) return
  hide()
}

function move(step: number) {
  const list = visible.value
  if (!list.length) return
  let index = activeIndex.value
  for (let i = 0; i < list.length; i += 1) {
    index = (index + step + list.length) % list.length
    if (!list[index].disabled) break
  }
  activeIndex.value = index
  scrollActiveIntoView()
}

function scrollActiveIntoView() {
  nextTick(() => menu.value?.querySelector('.select-option.is-active')?.scrollIntoView({ block: 'nearest' }))
}

function onKey(event: KeyboardEvent) {
  if (!open.value) {
    if (['ArrowDown', 'ArrowUp', 'Enter', ' '].includes(event.key)) {
      event.preventDefault()
      show()
    }
    return
  }
  if (event.key === 'ArrowDown') { event.preventDefault(); move(1) }
  else if (event.key === 'ArrowUp') { event.preventDefault(); move(-1) }
  else if (event.key === 'Enter') {
    event.preventDefault()
    const option = visible.value[activeIndex.value]
    if (option) pick(option)
  } else if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); hide(true) }
  else if (event.key === 'Tab') hide(true)
}

watch(keyword, () => { activeIndex.value = visible.value.length ? 0 : -1 })
onBeforeUnmount(() => hide())
</script>

<template>
  <button
    ref="trigger"
    type="button"
    :class="['input-shell', 'select-trigger', size !== 'md' && `is-${size}`, invalid && 'is-invalid', disabled && 'is-disabled']"
    :disabled="disabled"
    role="combobox"
    aria-haspopup="listbox"
    :aria-expanded="open"
    :aria-controls="listId"
    @click="open ? hide() : show()"
    @keydown="onKey"
  >
    <Icon v-if="!multiple && current?.icon" :name="current.icon" :size="15" />
    <span v-if="multiple && selectedOptions.length" class="select-tags">
      <span v-for="o in shownTags" :key="String(o.value)" class="select-tag">
        <span class="select-tag-label">{{ o.label }}</span>
        <span
          v-if="!disabled"
          class="select-tag-x"
          role="button"
          tabindex="0"
          :aria-label="`移除 ${o.label}`"
          @click.stop="removeTag(o.value)"
          @keydown.enter.stop.prevent="removeTag(o.value)"
          @keydown.space.stop.prevent="removeTag(o.value)"
        ><Icon name="x" :size="11" /></span>
      </span>
      <span v-if="hiddenTagCount" class="select-tag is-more">+{{ hiddenTagCount }}</span>
    </span>
    <span v-else :class="['select-value', !current && 'is-placeholder']">{{ current ? current.label : placeholder }}</span>
    <span
      v-if="clearable && selectedOptions.length && !disabled"
      class="input-clear"
      role="button"
      aria-label="清空"
      @click.stop="clearAll"
    ><Icon name="x" :size="14" /></span>
    <Icon v-else class="select-caret" name="chevronDown" :size="15" />
  </button>
  <Teleport to="body">
    <Transition :css="false" @enter="overlayMenuEnter" @leave="overlayMenuLeave">
      <div
        v-if="open"
        ref="menu"
        class="select-menu m-float"
        :style="{ top: `${pos.top}px`, left: `${pos.left}px`, width: `${pos.width}px`, zIndex: floatingLayerFor(trigger) }"
        @keydown="onKey"
      >
        <div v-if="filterable" class="select-search">
          <span class="input-shell">
            <Icon name="search" :size="14" />
            <input ref="searchInput" v-model="keyword" placeholder="搜索" aria-label="搜索选项" />
          </span>
        </div>
        <div :id="listId" class="select-options" role="listbox" :aria-multiselectable="multiple || undefined" :aria-busy="loading || undefined">
          <div v-if="loading" class="select-loading">
            <span v-for="i in 3" :key="i" class="skeleton select-skel" :style="{ width: `${78 - i * 14}%` }" />
          </div>
          <template v-else>
            <template v-for="row in rows" :key="row.kind === 'group' ? row.key : String(row.option.value)">
              <div v-if="row.kind === 'group'" class="select-group" role="presentation">{{ row.label }}</div>
              <div
                v-else
                role="option"
                :aria-selected="isSelected(row.option.value)"
                :aria-disabled="row.option.disabled || undefined"
                :class="['select-option', row.index === activeIndex && 'is-active', isSelected(row.option.value) && 'is-selected', row.option.disabled && 'is-disabled']"
                :style="row.option.depth ? { paddingLeft: `${10 + row.option.depth * 16}px` } : undefined"
                @pointerenter="activeIndex = row.index"
                @click="pick(row.option)"
              >
                <Icon v-if="row.option.icon" :name="row.option.icon" :size="15" style="color: var(--ink-soft)" />
                <span class="opt-label">{{ row.option.label }}</span>
                <span v-if="row.option.hint" class="select-hint faint">{{ row.option.hint }}</span>
                <Icon v-if="isSelected(row.option.value)" name="check" :size="14" />
              </div>
            </template>
            <div v-if="!visible.length" class="select-empty">{{ emptyText }}</div>
          </template>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
/* 档位只改令牌与字号：触发器高度读的就是 --control-h，重声明令牌即整控件收放。
   md 是基线（上游 --control-h），不写覆盖；xs / sm / lg 各自对齐 --control-h-* 与 --fs-control-*。 */
.select-trigger.is-xs { --control-h: var(--control-h-xs); font-size: var(--fs-control-xs); }
.select-trigger.is-sm { --control-h: var(--control-h-sm); font-size: var(--fs-control-sm); }
.select-trigger.is-lg { --control-h: var(--control-h-lg); font-size: var(--fs-control-lg); }
/* 值与占位文案此前写死 --fs-body，档位切换只改得动外壳高度、改不动字，故随档位一起收放 */
.select-trigger.is-xs .select-value, .select-trigger.is-xs .select-tag { font-size: var(--fs-control-xs); }
.select-trigger.is-sm .select-value, .select-trigger.is-sm .select-tag { font-size: var(--fs-control-sm); }
.select-trigger.is-lg .select-value, .select-trigger.is-lg .select-tag { font-size: var(--fs-control-lg); }
</style>

