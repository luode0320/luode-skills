<script setup lang="ts">
/* 标签面板：Tabs 内容区的单页容器。默认只切可见性不销毁内容，
   保留 DOM 是为了让面板内的滚动位置、输入态在来回切换时不丢失。
   Tabs 通过上下文声明 lazyLoad / destroyOnHide 时，本组件按策略决定是否渲染与卸载：
   lazyLoad 只在首次激活后挂载，destroyOnHide 切走即卸载——两档都只在面板内部判断，
   不在 Tabs 侧另存一份「曾否激活」的镜像。
   注：面板标识走 name 而非 key —— key 是 Vue 保留属性名，声明为 prop 会触发
   Invalid prop name 警告且取值恒为空，无法承载标识语义。 */
import { computed, inject, ref, watch } from 'vue'
import type { TabsContext } from './Tabs.vue'

const props = defineProps<{
  /** 与 Tabs 的 item.key 对应，用于生成面板标识 */
  name?: string
  label?: string
  /** 独立使用时的显式激活态；在 Tabs 内留空，由上下文接管 */
  active?: boolean
}>()

/* 独立挂载（如组件核对页）时没有父级 provide，给 null 兜底并退回 active prop */
const ctx = inject<TabsContext | null>('xTabs', null)

/** [参数] 无 [返回] 该面板当前是否应显示 */
const isActive = computed(() =>
  props.active !== undefined ? props.active : ctx?.activeKey.value === props.name)

/** 是否曾经激活过：lazyLoad 借此区分「从未访问」与「访问过但当前隐藏」 */
const everActive = ref(isActive.value)
watch(isActive, (on) => { if (on) everActive.value = true }, { immediate: true })

/** [参数] 无 [返回] 是否挂载 DOM：显式 active 或脱离 Tabs 时恒为真，其余按上下文策略 */
const rendered = computed(() => {
  if (props.active !== undefined || !ctx) return true
  if (ctx.destroyOnHide.value) return isActive.value
  if (ctx.lazyLoad.value) return everActive.value
  return true
})

/** [参数] 无 [返回] 面板的 DOM id，未给 name 时不生成 */
const panelId = computed(() => (props.name ? `x-tabpanel-${props.name}` : undefined))
</script>

<template>
  <section
    v-if="rendered"
    v-show="isActive"
    :id="panelId"
    class="x-tabpane"
    role="tabpanel"
    :aria-label="label"
    :aria-hidden="isActive ? undefined : true"
  >
    <slot />
  </section>
</template>

<style scoped>
.x-tabpane { min-width: 0; }
</style>
