<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { gsap, motionSkipped, EASE } from '@/composables/motion'

/* 柱状图：柱子从基线生长（结 Crystallize），highlight 柱用斜线填充表示「当前」。
   失败部分叠在柱顶，红色细段。悬停显示准星与读数。 */
const props = withDefaults(defineProps<{
  values: number[]
  labels: string[]
  failed?: number[]
  highlight?: number | null
  height?: number
  unit?: string
  loading?: boolean
  emptyText?: string
}>(), {
  failed: () => [],
  highlight: null,
  height: 168,
  unit: '',
  emptyText: '暂无数据',
})

const bars = ref<HTMLElement | null>(null)
const hover = ref<number | null>(null)
const max = computed(() => Math.max(1, ...props.values))
const peakIndex = computed(() => props.values.indexOf(Math.max(...props.values)))

function grow() {
  const list = bars.value?.querySelectorAll<HTMLElement>('.bar-col')
  if (!list?.length || motionSkipped()) return
  gsap.fromTo(list, { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: EASE.settle, stagger: { each: 0.05, from: 'start' }, clearProps: 'transform' })
}

let grown = false
watch(() => props.values, (values) => {
  if (grown || !values.length) return
  grown = true
  nextTick(grow)
}, { immediate: true })
onBeforeUnmount(() => gsap.killTweensOf(bars.value?.querySelectorAll('.bar-col') ?? []))
</script>

<template>
  <div class="bars" :style="{ height: `${height}px` }" @pointerleave="hover = null">
    <div v-if="loading" class="chart-state">
      <span class="chart-spinner" aria-hidden="true" />
      <span>加载中</span>
    </div>
    <div v-else-if="!values.length" class="chart-state">{{ emptyText }}</div>
    <template v-else>
      <div ref="bars" class="bars-plot" role="img" :aria-label="`柱状图，最高 ${Math.max(0, ...values)}${unit}`">
        <div
          v-for="(v, i) in values"
          :key="i"
          :class="['bar-slot', { 'is-hover': hover === i }]"
          @pointerenter="hover = i"
        >
          <span v-if="hover === i || (hover === null && i === peakIndex && v > 0)" class="bar-readout tnum">{{ v }}{{ unit }}</span>
          <div
            :class="['bar-col', { 'is-highlight': i === highlight }]"
            :style="{ height: `${Math.max(v ? 4 : 2, (v / max) * 100)}%` }"
          >
            <span v-if="failed[i]" class="bar-failed" :style="{ height: `${Math.min(100, (failed[i] / Math.max(v, 1)) * 100)}%` }" />
          </div>
        </div>
      </div>
      <div class="bars-labels">
        <span v-for="(l, i) in labels" :key="i" :class="{ 'is-highlight': i === highlight }">{{ l }}</span>
      </div>
    </template>
  </div>
</template>

<style scoped>
/* 加载与空数据占满绘图区并居中，避免图表高度塌陷 */
.chart-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: var(--ink-soft);
  font-size: var(--fs-sm);
}

.chart-spinner {
  width: 14px;
  height: 14px;
  border-radius: 999px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  animation: spin .7s linear infinite;
}
</style>
