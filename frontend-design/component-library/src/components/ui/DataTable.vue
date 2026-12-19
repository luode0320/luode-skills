<script setup lang="ts" generic="Row extends Record<string, any>">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import Icon from '@/components/Icon.vue'
import Checkbox from './Checkbox.vue'
import EmptyState from './EmptyState.vue'
import { revealRows } from '@/composables/motion'

/* 表格外框由样式层的 .table-wrap 画，bordered=false 时只收起外框与单元格竖线，
   行分隔线保留——去掉行线会让密集数字行读串行。 */

export interface Column {
  key: string
  title: string
  width?: number
  minWidth?: number
  align?: 'left' | 'center' | 'right'
  className?: string
  /** 该列可排序：点表头在升序 / 降序 / 不排序之间循环 */
  sortable?: boolean
  /** 固定到左侧，横向滚动时吸附在表头左缘（与右侧 .col-actions 同一语义） */
  fixed?: 'left'
  /** 列宽可拖拽：拖表头右缘的把手改列宽 */
  resizable?: boolean
  /** 取值器：排序与筛选都读它，不传时按 row[key] 取 */
  value?: (row: Record<string, any>) => unknown
}

type SortOrder = 'asc' | 'desc' | null

interface SortState {
  key: string
  order: SortOrder
}

interface FlatRow { row: Row; depth: number; hasChildren: boolean }

const props = withDefaults(defineProps<{
  columns: Column[]
  data: Row[]
  rowKey?: string
  selectable?: boolean
  selected?: (string | number)[]
  loading?: boolean
  emptyText?: string
  /** 树形表格：按 children 展开，首列带缩进与展开按钮 */
  tree?: boolean
  /** 树形表格默认展开到第几层（0 = 全部收起） */
  expandDepth?: number
  minWidth?: number
  /** 描边：默认保留外框与行分隔线，false 时只留行分隔（嵌在面板里不产生双层框） */
  bordered?: boolean
  /** 排序受控值：不传由组件自持 */
  sortBy?: string
  sortOrder?: SortOrder
  /** 统一行高（虚拟滚动按它算偏移）；默认 48 与 --row-h 一致 */
  rowHeight?: number
  /** 表体可视高度（px），启用后只渲染可视区附近的行；0 表示不启用 */
  virtualHeight?: number
  /** 虚拟滚动时上下各多渲染几行，避免快速滚动出现空白 */
  overscan?: number
}>(), {
  rowKey: 'id',
  selected: () => [],
  emptyText: '暂无数据',
  expandDepth: 1,
  bordered: true,
  rowHeight: 48,
  virtualHeight: 0,
  overscan: 6,
})

const emit = defineEmits<{
  (e: 'update:selected', value: (string | number)[]): void
  (e: 'row-click', row: Row): void
  (e: 'update:sortBy', key: string): void
  (e: 'update:sortOrder', order: SortOrder): void
  (e: 'sort-change', payload: { key: string; order: SortOrder }): void
}>()

const body = ref<HTMLElement | null>(null)
const wrap = ref<HTMLElement | null>(null)
const expanded = ref(new Set<string | number>())

/* 排序：受控优先，否则自持；列未标 sortable 时忽略。 */
const sort = ref<SortState>({ key: props.sortBy ?? '', order: props.sortOrder ?? null })

/* 列宽覆盖表：拖拽后写在这里，渲染时优先于列自带的 width；不修改 props。 */
const widthOverrides = ref<Record<string, number>>({})

/* 表体滚动位置与可视高度：虚拟滚动据此算窗口。 */
const scrollTop = ref(0)
const viewportHeight = ref(0)

const columnsResolved = computed<Column[]>(() => props.columns.map(col => (
  widthOverrides.value[col.key] ? { ...col, width: widthOverrides.value[col.key] } : col
)))

/** 取一行的排序 / 筛选值：优先列自带取值器，否则按 key 取。 */
function valueOf(row: Row, col: Column): unknown {
  return col.value ? col.value(row) : row[col.key]
}

function normalize(v: unknown): string {
  if (v === null || v === undefined) return ''
  if (typeof v === 'number') return String(v)
  if (v instanceof Date) return String(v.getTime())
  return String(v)
}

function compare(a: unknown, b: unknown): number {
  const na = typeof a === 'number' ? a : Number(a)
  const nb = typeof b === 'number' ? b : Number(b)
  if (!Number.isNaN(na) && !Number.isNaN(nb)) return na - nb
  return normalize(a).localeCompare(normalize(b), 'zh-Hans-CN')
}

/** 排序后的平铺行：树形模式下只在同级内重排，保持父子关系不被拆散。 */
const sortedFlat = computed<FlatRow[]>(() => {
  const key = sort.value.key
  const order = sort.value.order
  if (!key || !order) return flatRows.value
  const col = props.columns.find(c => c.key === key)
  if (!col) return flatRows.value
  const dir = order === 'asc' ? 1 : -1
  const list = flatRows.value.slice()
  if (!props.tree) {
    return list.sort((a, b) => dir * compare(valueOf(a.row, col), valueOf(b.row, col)))
  }
  /* 树形：按深度分段排序，段内兄弟节点保序，展开层级仍由 expanded 控制。 */
  const out: FlatRow[] = []
  let segment: FlatRow[] = []
  const flush = () => {
    if (!segment.length) return
    segment.sort((a, b) => dir * compare(valueOf(a.row, col), valueOf(b.row, col)))
    out.push(...segment)
    segment = []
  }
  for (const item of list) {
    segment.push(item)
    if (!item.hasChildren || !expanded.value.has(item.row[props.rowKey])) flush()
  }
  flush()
  return out
})

/* 虚拟滚动窗口：未启用时渲染全部行。 */
const virtual = computed(() => props.virtualHeight > 0 && !props.tree)

/** 窗口在全集中的起止下标：虚拟滚动靠它算上下占位，避免用 indexOf 比对对象。 */
const windowRange = computed(() => {
  const all = sortedFlat.value
  if (!virtual.value || !all.length) return { start: 0, end: all.length }
  const h = props.rowHeight
  const start = Math.max(0, Math.floor((scrollTop.value - viewportHeight.value * 0.2) / h) - props.overscan)
  const visibleCount = Math.ceil(viewportHeight.value / h) + props.overscan * 2
  const end = Math.min(all.length, start + Math.max(visibleCount, 1))
  return { start, end }
})

const windowed = computed<FlatRow[]>(() => (virtual.value
  ? sortedFlat.value.slice(windowRange.value.start, windowRange.value.end)
  : sortedFlat.value))

const virtualPadTop = computed(() => (virtual.value ? windowRange.value.start * props.rowHeight : 0))
const virtualPadBottom = computed(() => (virtual.value
  ? Math.max(0, (sortedFlat.value.length - windowRange.value.end) * props.rowHeight)
  : 0))

function onScroll(event: Event) {
  if (!virtual.value) return
  scrollTop.value = (event.target as HTMLElement).scrollTop
}

function measureViewport() {
  viewportHeight.value = props.virtualHeight || wrap.value?.clientHeight || 0
}

watch(() => props.virtualHeight, async () => {
  await nextTick()
  measureViewport()
  if (wrap.value) wrap.value.scrollTop = 0
  scrollTop.value = 0
})

/** 点表头：升 → 降 → 取消；非 sortable 列忽略。受控时只回传，不自行改写。 */
function toggleSort(col: Column) {
  if (!col.sortable) return
  const current = sort.value
  let next: SortOrder
  if (current.key !== col.key) next = 'asc'
  else next = current.order === 'asc' ? 'desc' : current.order === 'desc' ? null : 'asc'
  sort.value = { key: next ? col.key : '', order: next }
  emit('update:sortBy', sort.value.key)
  emit('update:sortOrder', sort.value.order)
  emit('sort-change', { key: sort.value.key, order: sort.value.order })
}

function sortIcon(col: Column): string {
  if (sort.value.key !== col.key || !sort.value.order) return 'chevronDown'
  return sort.value.order === 'asc' ? 'arrowUp' : 'arrowDown'
}

watch(() => [props.sortBy, props.sortOrder] as const, ([k, o]) => {
  if (k !== undefined) sort.value = { key: k ?? '', order: o ?? null }
})

/* —— 列宽拖拽 —— */
const resizing = ref<{ key: string; startX: number; startWidth: number } | null>(null)

function startResize(event: PointerEvent, col: Column) {
  if (!col.resizable) return
  event.preventDefault()
  event.stopPropagation()
  const startWidth = widthOverrides.value[col.key] ?? col.width ?? 120
  resizing.value = { key: col.key, startX: event.clientX, startWidth }
  window.addEventListener('pointermove', onResizeMove)
  window.addEventListener('pointerup', stopResize)
}

function onResizeMove(event: PointerEvent) {
  const state = resizing.value
  if (!state) return
  const delta = event.clientX - state.startX
  const next = Math.max(60, state.startWidth + delta)
  widthOverrides.value = { ...widthOverrides.value, [state.key]: next }
}

function stopResize() {
  resizing.value = null
  window.removeEventListener('pointermove', onResizeMove)
  window.removeEventListener('pointerup', stopResize)
}

onBeforeUnmount(stopResize)

const flatRows = computed<FlatRow[]>(() => {
  if (!props.tree) return props.data.map(row => ({ row, depth: 0, hasChildren: false }))
  const list: FlatRow[] = []
  const walk = (rows: Row[], depth: number) => rows.forEach(row => {
    const children = (row.children ?? []) as Row[]
    list.push({ row, depth, hasChildren: children.length > 0 })
    if (children.length && expanded.value.has(row[props.rowKey])) walk(children, depth + 1)
  })
  walk(props.data, 0)
  return list
})

const keys = computed(() => sortedFlat.value.map(item => item.row[props.rowKey]))
const allChecked = computed(() => keys.value.length > 0 && keys.value.every(k => props.selected.includes(k)))
const someChecked = computed(() => !allChecked.value && keys.value.some(k => props.selected.includes(k)))
const colspan = computed(() => props.columns.length + (props.selectable ? 1 : 0))

function toggleAll() {
  emit('update:selected', allChecked.value ? [] : [...keys.value])
}

function toggleRow(key: string | number) {
  emit('update:selected', props.selected.includes(key)
    ? props.selected.filter(k => k !== key)
    : [...props.selected, key])
}

function toggleExpand(key: string | number) {
  const next = new Set(expanded.value)
  if (next.has(key)) next.delete(key)
  else next.add(key)
  expanded.value = next
}

function collectKeys(rows: Row[], depthLimit: number, depth = 0, acc = new Set<string | number>()) {
  rows.forEach(row => {
    const children = (row.children ?? []) as Row[]
    if (children.length && depth < depthLimit) {
      acc.add(row[props.rowKey])
      collectKeys(children, depthLimit, depth + 1, acc)
    }
  })
  return acc
}

function expandAll() { expanded.value = collectKeys(props.data, Infinity) }
function collapseAll() { expanded.value = new Set() }

let initialized = false
let lastSignature = ''
watch(() => props.data, (rows) => {
  if (props.tree && !initialized && rows.length) {
    expanded.value = collectKeys(rows, props.expandDepth)
    initialized = true
  }
  // 换了一批数据才按阅读序显现；原地修改（如切换开关）不重播
  const signature = rows.map(row => row[props.rowKey]).join(',')
  if (signature === lastSignature) return
  lastSignature = signature
  nextTick(() => { if (body.value) revealRows(body.value.querySelectorAll('tr.data-row')) })
}, { immediate: true })

function cellStyle(col: Column) {
  const width = widthOverrides.value[col.key] ?? col.width
  return {
    width: width ? `${width}px` : undefined,
    minWidth: col.minWidth ? `${col.minWidth}px` : undefined,
    textAlign: col.align,
  }
}

/** 固定列样式：吸附在左缘，不参与横向滚动被裁切。 */
function thClass(col: Column) {
  return [col.className, col.fixed === 'left' && 'col-fixed-left', col.sortable && 'is-sortable']
}

defineExpose({ expandAll, collapseAll, toggleSort })
</script>

<template>
  <div :class="['table-wrap', !bordered && 'is-borderless']" :style="virtualHeight ? { maxHeight: `${virtualHeight}px`, overflowY: 'auto' } : undefined" @scroll="onScroll">
    <table class="table" :style="minWidth ? { minWidth: `${minWidth}px` } : undefined" :aria-busy="loading">
      <thead>
        <tr>
          <th v-if="selectable" class="col-check">
            <Checkbox :model-value="allChecked" :indeterminate="someChecked" label="" @update:model-value="toggleAll" />
          </th>
          <th
            v-for="col in columnsResolved"
            :key="col.key"
            :class="thClass(col)"
            :style="cellStyle(col)"
            scope="col"
            :aria-sort="sort.key === col.key && sort.order ? (sort.order === 'asc' ? 'ascending' : 'descending') : (col.sortable ? 'none' : undefined)"
            @click="toggleSort(col)"
          >
            <span class="th-inner">
              {{ col.title }}
              <Icon v-if="col.sortable" :name="sortIcon(col)" :size="13" :class="['sort-ico', sort.key === col.key && sort.order && 'is-on']" />
            </span>
            <span
              v-if="col.resizable"
              class="col-resizer"
              role="separator"
              aria-orientation="vertical"
              :aria-label="`拖动调整 ${col.title} 列宽`"
              @pointerdown="startResize($event, col)"
            />
          </th>
        </tr>
      </thead>
      <tbody ref="body">
        <template v-if="loading && !data.length">
          <tr v-for="i in 6" :key="`sk${i}`">
            <td v-if="selectable" class="col-check"><span class="skeleton" style="width: 17px; height: 17px; border-radius: 5px" /></td>
            <td v-for="(col, ci) in columnsResolved" :key="col.key">
              <span class="skeleton" :style="{ width: `${36 + ((i * 7 + ci * 13) % 48)}%` }" />
            </td>
          </tr>
        </template>
        <tr v-else-if="!sortedFlat.length">
          <td :colspan="colspan" style="height: auto"><EmptyState :title="emptyText" /></td>
        </tr>
        <template v-else>
          <tr v-if="virtual && virtualPadTop > 0" aria-hidden="true" class="virtual-pad">
            <td :colspan="colspan" :style="{ height: `${virtualPadTop}px`, padding: 0, border: 0 }" />
          </tr>
          <tr
            v-for="item in windowed"
            :key="item.row[rowKey]"
            :class="['data-row', selected.includes(item.row[rowKey]) && 'is-selected']"
            :style="loading ? { opacity: .55 } : (virtual ? { height: `${rowHeight}px` } : undefined)"
            @click="emit('row-click', item.row)"
          >
            <td v-if="selectable" class="col-check">
              <Checkbox :model-value="selected.includes(item.row[rowKey])" @update:model-value="toggleRow(item.row[rowKey])" />
            </td>
            <td v-for="(col, ci) in columnsResolved" :key="col.key" :class="col.className" :style="{ textAlign: col.align }">
              <span v-if="tree && ci === 0" class="tree-cell" :style="{ paddingLeft: `${item.depth * 20}px` }">
                <button
                  type="button"
                  :class="['tree-toggle', !item.hasChildren && 'is-leaf', expanded.has(item.row[rowKey]) && 'is-open']"
                  :aria-label="expanded.has(item.row[rowKey]) ? '收起' : '展开'"
                  :aria-expanded="item.hasChildren ? expanded.has(item.row[rowKey]) : undefined"
                  :tabindex="item.hasChildren ? 0 : -1"
                  @click.stop="toggleExpand(item.row[rowKey])"
                ><Icon name="chevronRight" :size="14" /></button>
                <slot :name="`cell-${col.key}`" :row="item.row" :depth="item.depth">{{ item.row[col.key] }}</slot>
              </span>
              <slot v-else-if="$slots[`cell-${col.key}`]" :name="`cell-${col.key}`" :row="item.row" :depth="item.depth" />
              <span v-else class="cell-text" :title="String(item.row[col.key] ?? '')">{{ item.row[col.key] ?? '—' }}</span>
            </td>
          </tr>
          <tr v-if="virtual && virtualPadBottom > 0" aria-hidden="true" class="virtual-pad">
            <td :colspan="colspan" :style="{ height: `${virtualPadBottom}px`, padding: 0, border: 0 }" />
          </tr>
        </template>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
/* bordered=false：只收掉外框与竖线，保留行分隔。
   上游 .table th 自带上下两条 1px 描边，表格嵌在 .panel 里时与面板边线叠成双层框，
   这正是 Arco Table 的 bordered=false 语义（列竖线一并去掉，横向仍需能读出列归属）。 */
/* exemption: 仅覆盖描边开关这一种形态，不参与其它样式层级 */
.table-wrap.is-borderless :deep(.table th) {
  border-top-color: transparent;
}
.table-wrap.is-borderless :deep(.table td),
.table-wrap.is-borderless :deep(.table th) {
  border-left: 0;
  border-right: 0;
}
/* 表头可排序：已有 .is-sortable 与 .sort-ico 视觉在样式层，这里只补表头点击的键盘可达性 */
.table-wrap :deep(th.is-sortable:focus-visible) { outline: 2px solid var(--focus); outline-offset: -2px; }
/* 列宽拖拽把手：贴在表头右缘的细条，hover 时才显形，避免干扰阅读 */
.col-resizer {
  position: absolute;
  top: 6px;
  right: 0;
  width: 6px;
  height: calc(100% - 12px);
  cursor: col-resize;
  border-radius: 3px;
  background: transparent;
  transition: background .15s ease;
}
.col-resizer:hover { background: var(--line-strong); }
/* 固定列：吸附左缘，横向滚动时保持可见（与 .col-actions 的右吸附对称） */
.table-wrap :deep(th.col-fixed-left),
.table-wrap :deep(td.col-fixed-left) {
  position: sticky;
  left: 0;
  z-index: 1;
  background: var(--surface-solid);
  box-shadow: inset -1px 0 0 var(--line);
}
.table-wrap :deep(th.col-fixed-left) { z-index: 2; }
/* 虚拟滚动的占位行不参与阅读，去掉 hover 与过渡 */
.virtual-pad:hover { background: transparent; }
</style>
