<script setup lang="ts">
/* 标签页：横向切换一组视图，line 型用滑动下划线、card 型用底色切换。
   标签头由本组件渲染，内容区交给 default 插槽配 TabPane，选中态与关闭都由调用方数据驱动。
   position 为 left / right 时标签栏转成纵向列，下划线改走纵向滑动轴；
   lazyLoad 与 destroyOnHide 通过 provide 下发给 TabPane——面板的挂载时机归面板自己判，
   本组件只声明策略，避免两处各存一份「是否曾激活」的镜像。 */
import { computed, nextTick, onBeforeUnmount, onMounted, provide, ref, watch, type ComputedRef } from 'vue'
import Icon from '@/components/Icon.vue'
import { slideThumb } from '@/composables/motion'

export interface TabItem {
  key: string
  label: string
  icon?: string
  disabled?: boolean
  /** 该项是否可关闭，全局 closable 打开时再按此项单独收口 */
  closable?: boolean
}

/** 标签栏位置：上下为横向标签栏，左右为纵向标签列 */
export type TabsPosition = 'top' | 'bottom' | 'left' | 'right'

/** 面板挂载策略：TabPane 据此决定渲染与销毁，不再各自读 props */
export interface TabsContext {
  activeKey: ComputedRef<string>
  lazyLoad: ComputedRef<boolean>
  destroyOnHide: ComputedRef<boolean>
}

const props = withDefaults(defineProps<{
  modelValue: string
  items: TabItem[]
  type?: 'line' | 'card'
  /** 全局开启关闭按钮，可被单项 closable: false 覆盖 */
  closable?: boolean
  /** 标签栏位置，默认置顶 */
  position?: TabsPosition
  /** 面板首次激活才挂载：没访问过的标签不渲染内容，适合重面板 */
  lazyLoad?: boolean
  /** 切走即销毁面板，回来时重新挂载 */
  destroyOnHide?: boolean
}>(), {
  type: 'line',
  position: 'top',
  lazyLoad: false,
  destroyOnHide: false,
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'close', key: string): void
}>()

const root = ref<HTMLElement | null>(null)
const thumb = ref<HTMLElement | null>(null)
let observer: ResizeObserver | null = null

/** [参数] 无 [返回] 标签栏是否为纵向列；纵向时下划线走 y 轴 */
const vertical = computed(() => props.position === 'left' || props.position === 'right')

provide('xTabs', {
  activeKey: computed(() => props.modelValue),
  lazyLoad: computed(() => props.lazyLoad),
  destroyOnHide: computed(() => props.destroyOnHide),
} satisfies TabsContext)

/** [参数] 无 [返回] 当前选中项对应的标签按钮，找不到时返回 null */
function activeTab(): HTMLElement | null {
  const index = props.items.findIndex(item => item.key === props.modelValue)
  return root.value?.querySelectorAll<HTMLElement>('.x-tabs-tab')[index] ?? null
}

/** [参数] instant 是否跳过补间直接落位 [返回] 无；line 型同步下划线位置，card 型不参与 */
function sync(instant = false) {
  if (props.type !== 'line') return
  slideThumb(thumb.value, activeTab(), vertical.value ? 'y' : 'x', instant)
}

/** [参数] item 被点的标签 [返回] 无；禁用项不响应，正常项上抛选中 key */
function pick(item: TabItem) {
  if (item.disabled) return
  emit('update:modelValue', item.key)
}

/** [参数] key 被关的标签 [返回] 无；关闭与选中解耦，仅上抛关闭意图 */
function close(key: string) {
  emit('close', key)
}

/** [参数] item 标签数据 [返回] 该项是否显示关闭按钮 */
function canClose(item: TabItem) {
  return Boolean(props.closable) && item.closable !== false
}

/** [参数] event 键盘事件 [返回] 无；左右键在可选标签间移动并同步选中 */
function onKey(event: KeyboardEvent) {
  const step = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0
  if (!step) return
  event.preventDefault()
  const list = props.items
  if (!list.length) return
  let index = list.findIndex(item => item.key === props.modelValue)
  for (let i = 0; i < list.length; i += 1) {
    index = (index + step + list.length) % list.length
    if (!list[index].disabled) break
  }
  emit('update:modelValue', list[index].key)
  nextTick(() => activeTab()?.focus())
}

/** [参数] 无 [返回] 无；标签或容器尺寸变化都重新对位下划线 */
function observeAll() {
  observer?.disconnect()
  if (!root.value || !observer) return
  observer.observe(root.value)
  root.value.querySelectorAll('.x-tabs-tab').forEach(tab => observer!.observe(tab))
}

onMounted(() => {
  nextTick(() => sync(true))
  observer = new ResizeObserver(() => sync(true))
  observeAll()
})
onBeforeUnmount(() => observer?.disconnect())
watch(() => props.modelValue, () => nextTick(() => sync()))
/* 换位置会同时改滑动轴与标签栏方向，等布局落定再对位，否则量到的是旧向几何 */
watch(() => props.position, () => nextTick(() => { observeAll(); sync(true) }))
watch(() => props.items.map(item => item.label).join('\u0000'), () => nextTick(() => { observeAll(); sync(true) }))
</script>

<template>
  <div :class="['x-tabs-wrap', `is-${position}`]">
    <div
      ref="root"
      :class="['x-tabs', `is-${type}`]"
      role="tablist"
      @keydown="onKey"
    >
      <span v-if="type === 'line'" ref="thumb" class="x-tabs-thumb" aria-hidden="true" />
      <button
        v-for="item in items"
        :key="item.key"
        type="button"
        role="tab"
        :class="['x-tabs-tab', item.key === modelValue && 'is-active']"
        :aria-selected="item.key === modelValue"
        :tabindex="item.key === modelValue ? 0 : -1"
        :disabled="item.disabled"
        @click="pick(item)"
      >
        <Icon v-if="item.icon" :name="item.icon" :size="15" />
        <span class="x-tabs-label">{{ item.label }}</span>
        <span
          v-if="canClose(item)"
          class="x-tabs-close"
          role="button"
          :aria-label="`关闭 ${item.label}`"
          @click.stop="close(item.key)"
        ><Icon name="x" :size="13" /></span>
      </button>
    </div>
    <div class="x-tabs-body">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.x-tabs-wrap { display: flex; flex-direction: column; min-width: 0; }
/* 标签栏位置：底部反转主轴；左右改成行向，标签栏自身再转纵向列。
   用 flex 的 direction 表达而不是 order/绝对定位，内容区宽度与高度由 flex 自然分配。 */
.x-tabs-wrap.is-bottom { flex-direction: column-reverse; }
.x-tabs-wrap.is-left { flex-direction: row; }
.x-tabs-wrap.is-right { flex-direction: row-reverse; }
.x-tabs {
  position: relative;
  display: flex;
  align-items: center;
  gap: 2px;
  min-width: 0;
  overflow-x: auto;
  overscroll-behavior: contain;
}
.x-tabs.is-line { border-bottom: 1px solid var(--line-strong); padding-bottom: 1px; }
.x-tabs.is-card { gap: 6px; }
.x-tabs-thumb {
  position: absolute;
  left: 0;
  bottom: 0;
  height: 2px;
  border-radius: 9999px;
  background: var(--blue);
  pointer-events: none;
}
/* 纵向标签列：宽度落在可读区间，超高时自身滚动而不撑高页面 */
.is-left .x-tabs,
.is-right .x-tabs {
  flex-direction: column;
  align-items: stretch;
  min-width: 132px;
  max-width: 220px;
  overflow-x: hidden;
  overflow-y: auto;
}
.is-left .x-tabs.is-line,
.is-right .x-tabs.is-line {
  border-bottom: none;
  padding-bottom: 0;
}
.is-left .x-tabs.is-line { border-right: 1px solid var(--line-strong); padding-right: 1px; }
.is-right .x-tabs.is-line { border-left: 1px solid var(--line-strong); padding-left: 1px; }
/* 纵向下划线取宽度 2px、高度由 slideThumb 沿 y 轴内联写入 */
.is-left .x-tabs-thumb,
.is-right .x-tabs-thumb {
  top: 0;
  bottom: auto;
  width: 2px;
}
.is-right .x-tabs-thumb { left: auto; right: 0; }
.is-left .x-tabs-tab,
.is-right .x-tabs-tab { justify-content: flex-start; }
.is-left .x-tabs-body,
.is-right .x-tabs-body { flex: 1; }
.x-tabs-tab {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  flex: none;
  height: var(--control-h);
  padding: 0 13px;
  border-radius: var(--r-xs);
  font-size: var(--fs-body);
  color: var(--ink-muted);
  white-space: nowrap;
  transition: color .2s var(--ease-reveal), background .2s var(--ease-reveal), box-shadow .2s var(--ease-reveal);
}
.x-tabs-tab:hover:not(:disabled) { color: var(--ink); }
.x-tabs-tab:disabled { color: var(--ink-faint); cursor: not-allowed; }
.x-tabs.is-line .x-tabs-tab.is-active { color: var(--blue); font-weight: 620; }
.x-tabs.is-card .x-tabs-tab { background: var(--groove-bg); box-shadow: var(--groove-inset); }
.x-tabs.is-card .x-tabs-tab.is-active {
  background: var(--surface-solid);
  color: var(--ink);
  font-weight: 620;
  box-shadow: var(--e1), var(--edge);
}
.x-tabs-label { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.x-tabs-close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  margin-right: -4px;
  border-radius: 9999px;
  color: var(--ink-faint);
  transition: background 0.144s var(--ease-exit), color 0.144s var(--ease-exit);
}
.x-tabs-close:hover { background: var(--press-bg); color: var(--ink); }
.x-tabs-body { min-width: 0; }
</style>
