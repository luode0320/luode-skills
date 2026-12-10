<script setup lang="ts">
/* 树选择：触发区点开一个下拉树面板，支持层级缩进、展开折叠、单选与多选。
   面板定位 / 关外 / 键盘导航沿用 Select.vue 的写法，只把扁平选项换成递归树行。
   最近修改时间：2026-10-18 17:30:00；改动原因：modelValue 的声明窄于实现——多选分支
   一直按数组读写并用 as any 绕过校验，调用方传数组会触发 Vue 的 prop 类型告警，
   现把数组形态写进公开契约，去掉两处 as any。 */
import { computed, nextTick, onBeforeUnmount, ref } from 'vue'
import type { ControlSize } from '@/utils/controlSize'
import Icon from '@/components/Icon.vue'
import { overlayMenuEnter, overlayMenuLeave } from '@/composables/morph'
import { floatingLayerFor } from '@/composables/focus'

export interface TreeNode {
  key: string | number
  title: string
  disabled?: boolean
  children?: TreeNode[]
}

/** 字段名映射：后端常见 id / name / children，默认按 key / title / children 读 */
export interface TreeFieldNames {
  key?: string
  title?: string
  children?: string
  disabled?: string
}

/** 选中值：单选是单个 key，多选是 key 数组，未选是 null */
export type TreeSelectValue = string | number | Array<string | number> | null

const props = withDefaults(defineProps<{
  modelValue?: TreeSelectValue
  data: TreeNode[]
  placeholder?: string
  disabled?: boolean
  clearable?: boolean
  multiple?: boolean
  /** 远程树取数中：面板内铺骨架，不显示「暂无数据」 */
  loading?: boolean
  /** 无节点时的文案 */
  emptyText?: string
  /** 控件档位：触发器高度与字号随档位收放 */
  size?: ControlSize
  /** 校验不通过：触发器加红描边，与 Select / DatePicker 同一套语义 */
  invalid?: boolean
  /** 面板内过滤：有值时才渲染搜索框，命中节点保留其祖先路径 */
  filterable?: boolean
  /** 后端字段名映射：把 { id, name, children } 结构直接喂进来 */
  fieldNames?: TreeFieldNames
  /** 多选时触发器上最多平铺几个标签，其余折叠成「等 N 项」 */
  maxTagCount?: number
}>(), {
  modelValue: null,
  placeholder: '请选择',
  loading: false,
  emptyText: '暂无数据',
  size: 'md',
  maxTagCount: 2,
})

const emit = defineEmits<{ (e: 'update:modelValue', value: TreeSelectValue): void }>()

const trigger = ref<HTMLElement | null>(null)
const panel = ref<HTMLElement | null>(null)
/* 过滤词：只做本地匹配，命中节点保留整条祖先链，否则子节点被留下却看不见路径 */
const keyword = ref('')

/**
 * 树数据归一：给了 fieldNames 才按映射重写，没给就原样使用内部的 key / title / children 结构。
 * [参数] 无
 * [返回] 内部结构的树，后续展开、选中、过滤都只认这一份
 * 最近修改时间：2026-12-10 21:35:00；改动原因：补后端字段名映射，避免调用方逐层 map。
 */
const treeData = computed<TreeNode[]>(() => {
  const keys = props.fieldNames
  if (!keys) return props.data
  const walk = (list: TreeNode[]): TreeNode[] => list.map(node => {
    const raw = node as unknown as Record<string, any>
    const children = keys.children ? raw[keys.children] : raw.children
    return {
      key: keys.key ? raw[keys.key] : raw.key,
      title: String(keys.title ? raw[keys.title] : raw.title ?? ''),
      disabled: keys.disabled ? Boolean(raw[keys.disabled]) : raw.disabled,
      children: Array.isArray(children) && children.length ? walk(children) : undefined,
    }
  })
  return walk(props.data)
})
const open = ref(false)
const pos = ref({ top: 0, left: 0, width: 0 })
/* 已展开节点的 key 集合 */
const expanded = ref<Set<string | number>>(new Set())

/* 多选值按数组理解 / 非多选按单值理解，两种契约都收在 selectedKeys 里 */
const selectedKeys = computed<Array<string | number>>(() => {
  const v = props.modelValue
  if (v === null || v === undefined || v === '') return []
  return Array.isArray(v) ? v : [v]
})

/**
 * [参数] 无
 * [返回] 展平后的可见行（含 depth 与 parentKey），折叠节点的子行被剔除
 *        摊平是为了键盘上下键与高亮索引能顺序走一遍
 */
const rows = computed(() => {
  const out: Array<{ node: TreeNode; depth: number; parentKey: string | number | null }> = []
  const walk = (list: TreeNode[], depth: number, parentKey: string | number | null) => {
    list.forEach(node => {
      out.push({ node, depth, parentKey })
      if (node.children?.length && expanded.value.has(node.key)) walk(node.children, depth + 1, node.key)
    })
  }
  walk(treeData.value, 0, null)
  return out
})

/**
 * 过滤后的可见行：命中节点与其全部祖先保留，祖先强制展开以便看到命中项。
 * [参数] 无
 * [返回] 与 rows 同结构，供模板与键盘顺序共用
 */
const filteredRows = computed(() => {
  const key = keyword.value.trim().toLowerCase()
  if (!key) return rows.value
  const keep = new Map<string | number, number>()
  const mark = (node: TreeNode, depth: number): boolean => {
    const children = node.children ?? []
    let hit = String(node.title).toLowerCase().includes(key)
    children.forEach(child => { if (mark(child, depth + 1)) hit = true })
    if (hit) keep.set(node.key, depth)
    return hit
  }
  treeData.value.forEach(node => mark(node, 0))
  return rows.value.filter(row => keep.has(row.node.key) || keep.has(row.parentKey as string | number))
})

/**
 * [参数] key 节点标识
 * [返回] 该节点对象，找不到返回 undefined
 * 最近修改时间：2026-10-17 04:25:00；改动原因：修收起态选中值不显示。
 * 必须在完整树里找而不是在可见行里找：rows 会剔除折叠节点的子行，
 * 收起状态下选中的二级节点用 rows 查不到，触发区会退化成占位符、看不出已选中。
 */
function nodeOf(key: string | number) {
  const find = (list: TreeNode[]): TreeNode | undefined => {
    for (const node of list) {
      if (node.key === key) return node
      const hit = node.children?.length ? find(node.children) : undefined
      if (hit) return hit
    }
    return undefined
  }
  return find(treeData.value)
}

/**
 * [参数] 无
 * [返回] 无：面板贴触发区下方，空间不足翻上方，宽度对齐触发区
 */
function place() {
  const rect = trigger.value?.getBoundingClientRect()
  if (!rect) return
  const panelHeight = panel.value?.offsetHeight ?? 260
  const below = window.innerHeight - rect.bottom
  const top = below < panelHeight + 12 && rect.top > panelHeight + 12 ? rect.top - panelHeight - 6 : rect.bottom + 6
  const width = Math.max(rect.width, 200)
  const left = Math.min(rect.left, window.innerWidth - width - 8)
  pos.value = { top, left, width }
}

/** [参数] 无 [返回] 无：开面板、默认展开顶层，并绑定关外监听 */
async function show() {
  if (props.disabled || open.value) return
  keyword.value = ''
  if (!expanded.value.size) treeData.value.slice(0, 4).forEach(n => expanded.value.add(n.key))
  open.value = true
  place()
  await nextTick()
  place()
  document.addEventListener('pointerdown', onOutside, true)
  window.addEventListener('scroll', place, true)
  window.addEventListener('resize', place)
}

/** [参数] refocus 关闭后是否把焦点还给触发区 [返回] 无：收面板并摘监听 */
function hide(refocus = false) {
  if (!open.value) return
  open.value = false
  document.removeEventListener('pointerdown', onOutside, true)
  window.removeEventListener('scroll', place, true)
  window.removeEventListener('resize', place)
  if (refocus) trigger.value?.focus()
}

/** [参数] event 指针事件 [返回] 无：点在触发区与面板外才收 */
function onOutside(event: PointerEvent) {
  const target = event.target as Node
  if (trigger.value?.contains(target) || panel.value?.contains(target)) return
  hide()
}

/** [参数] node 目标节点 [返回] 无：就地切换展开态，不冒泡到选中逻辑 */
function toggleExpand(node: TreeNode) {
  const set = new Set(expanded.value)
  if (set.has(node.key)) set.delete(node.key)
  else set.add(node.key)
  expanded.value = set
}

/** [参数] node 被点节点 [返回] 无：按单选 / 多选写值，单选选完即收 */
function select(node: TreeNode) {
  if (node.disabled) return
  if (props.multiple) {
    const list = selectedKeys.value
    const next = list.includes(node.key) ? list.filter(k => k !== node.key) : [...list, node.key]
    emit('update:modelValue', next)
  } else {
    emit('update:modelValue', node.key)
    hide(true)
  }
}

/** [参数] 无 [返回] 无：清空当前选择 */
function clear() {
  emit('update:modelValue', props.multiple ? [] : null)
  hide()
}

/** [参数] 无 [返回] 无：选中标题串太长时截断到前两个 */
const summary = computed(() => {
  const keys = selectedKeys.value
  if (!keys.length) return ''
  const labels = keys.map(k => nodeOf(k)?.title).filter(Boolean) as string[]
  // maxTagCount 为 0 表示全部平铺；其余折叠成「等 N 项」，与 ui/Select 的多选标签口径一致
  if (!props.maxTagCount || labels.length <= props.maxTagCount) return labels.join('、')
  return `${labels.slice(0, props.maxTagCount).join('、')} 等 ${labels.length} 项`
})

/** [参数] event 键盘事件 [返回] 无：下拉打开 / 关闭与上下移动焦点 */
function onKey(event: KeyboardEvent) {
  if (!open.value) {
    if (['ArrowDown', 'Enter', ' '].includes(event.key)) {
      event.preventDefault()
      show()
    }
    return
  }
  if (event.key === 'Escape') {
    event.preventDefault()
    hide(true)
  } else if (event.key === 'Tab') {
    hide(true)
  }
}

onBeforeUnmount(() => hide())
</script>

<template>
  <div class="x-treeselect">
    <button
      ref="trigger"
      type="button"
      :class="['input-shell', 'x-tree-trigger', size !== 'md' && `is-${size}`, invalid && 'is-invalid', disabled && 'is-disabled']"
      :disabled="disabled"
      aria-haspopup="tree"
      :aria-expanded="open"
      @click="open ? hide() : show()"
      @keydown="onKey"
    >
      <Icon name="layers" :size="15" />
      <span :class="['x-tree-value', !selectedKeys.length && 'is-placeholder']">{{ summary || placeholder }}</span>
      <span
        v-if="clearable && selectedKeys.length && !disabled"
        class="input-clear"
        role="button"
        aria-label="清空"
        @click.stop="clear"
      ><Icon name="x" :size="14" /></span>
      <Icon v-else name="chevronDown" :size="15" class="x-tree-caret" />
    </button>
    <Teleport to="body">
      <Transition :css="false" @enter="overlayMenuEnter" @leave="overlayMenuLeave">
        <div
          v-if="open"
          ref="panel"
          class="x-tree-panel m-float"
          role="tree"
          :style="{ top: `${pos.top}px`, left: `${pos.left}px`, width: `${pos.width}px`, zIndex: floatingLayerFor(trigger) }"
        >
          <div v-if="filterable" class="x-tree-search">
            <span class="input-shell">
              <Icon name="search" :size="14" />
              <input v-model="keyword" placeholder="搜索节点" aria-label="搜索节点" />
            </span>
          </div>
          <div v-if="loading" class="x-tree-loading" aria-busy="true">
            <span v-for="i in 3" :key="i" class="skeleton x-tree-skel" :style="{ width: `${74 - i * 14}%` }" />
          </div>
          <p v-else-if="!filteredRows.length" class="x-tree-empty">{{ emptyText }}</p>
          <div
            v-for="row in filteredRows"
            :key="row.node.key"
            role="treeitem"
            :aria-level="row.depth + 1"
            :aria-selected="selectedKeys.includes(row.node.key)"
            :aria-expanded="row.node.children?.length ? expanded.has(row.node.key) : undefined"
            :aria-disabled="row.node.disabled || undefined"
            :class="['x-tree-row', selectedKeys.includes(row.node.key) && 'is-selected', row.node.disabled && 'is-disabled']"
            :style="{ paddingLeft: `${10 + row.depth * 18}px` }"
            @click="select(row.node)"
          >
            <span
              v-if="row.node.children?.length"
              class="x-tree-arrow"
              role="button"
              :aria-label="expanded.has(row.node.key) ? '折叠' : '展开'"
              @click.stop="toggleExpand(row.node)"
            ><Icon :name="expanded.has(row.node.key) ? 'chevronDown' : 'chevronRight'" :size="13" /></span>
            <span v-else class="x-tree-arrow is-blank" aria-hidden="true" />
            <span class="x-tree-title ellipsis">{{ row.node.title }}</span>
            <Icon v-if="selectedKeys.includes(row.node.key)" name="check" :size="14" />
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.x-treeselect { display: inline-flex; width: 100%; }
.x-tree-trigger { width: 100%; cursor: pointer; justify-content: space-between; text-align: left; color: var(--ink); }
.x-tree-value { flex: 1; min-width: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: var(--fs-body); }
.x-tree-value.is-placeholder { color: var(--ink-faint); }
/* 档位：触发器高度读 --control-h，字号读 --fs-control-*；md 是基线，不写覆盖。
   字体规则必须写在 .x-tree-value 之后，否则被它写死的 --fs-body 覆盖。 */
.x-tree-trigger.is-xs { --control-h: var(--control-h-xs); }
.x-tree-trigger.is-sm { --control-h: var(--control-h-sm); }
.x-tree-trigger.is-lg { --control-h: var(--control-h-lg); }
.x-tree-trigger.is-xs .x-tree-value { font-size: var(--fs-control-xs); }
.x-tree-trigger.is-sm .x-tree-value { font-size: var(--fs-control-sm); }
.x-tree-trigger.is-lg .x-tree-value { font-size: var(--fs-control-lg); }
/* 过滤框：与面板同宽，底部分隔线与选项区断开 */
.x-tree-search { padding: 4px 4px 8px; }
.x-tree-search .input-shell { height: 32px; }
.x-tree-caret { color: var(--ink-soft); flex: none; }
.x-tree-panel {
  max-height: 280px;
  padding: 6px;
  border-radius: var(--r-md);
  overflow-y: auto;
  overscroll-behavior: contain;
}
.x-tree-row {
  display: flex;
  align-items: center;
  gap: 6px;
  min-height: 32px;
  padding-right: 10px;
  border-radius: var(--r-xs);
  font-size: var(--fs-body);
  color: var(--ink);
  cursor: pointer;
  transition: background .15s var(--ease-reveal), color .15s var(--ease-reveal);
}
.x-tree-row:hover { background: var(--hover-bg); }
.x-tree-row.is-selected { background: var(--blue-soft); color: var(--blue); font-weight: 620; }
.x-tree-row.is-disabled { color: var(--ink-faint); cursor: not-allowed; }
.x-tree-arrow { display: inline-flex; color: var(--ink-soft); flex: none; }
.x-tree-arrow.is-blank { width: 13px; }
.x-tree-title { flex: 1; min-width: 0; }
.x-tree-empty { margin: 0; padding: 20px 10px; text-align: center; font-size: var(--fs-body); color: var(--ink-faint); }
/* 面板内骨架：行高与真实树行对齐，逐行收窄表示层级深度 */
.x-tree-loading { display: flex; flex-direction: column; gap: 12px; padding: 12px 10px; }
.x-tree-skel { height: 13px; border-radius: var(--r-xs); }
</style>
