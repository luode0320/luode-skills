<script setup lang="ts">
/* 时间轴：由 items 数据派生节点，左侧 / 右侧 / 交替三种排布，可反向。
   每个节点复用 TimelineItem 的表现，保证单独使用与批量渲染口径一致。 */
import { computed } from 'vue'
import TimelineItem from './TimelineItem.vue'

export interface TimelineEntry {
  label?: string
  content?: string
  time?: string
  color?: string
  dot?: string
}

const props = withDefaults(defineProps<{
  items: TimelineEntry[]
  mode?: 'left' | 'right' | 'alternate'
  reverse?: boolean
  /** 无节点时的文案：审批流、变更记录的首屏常为空，不能只留一条空线 */
  emptyText?: string
  /** 末尾追加进行中节点：true 用「进行中」，传字符串则自定义文案 */
  pending?: boolean | string
}>(), {
  mode: 'left',
  emptyText: '暂无记录',
  pending: false,
})

const list = computed(() => (props.reverse ? [...props.items].reverse() : props.items))
/** [参数] 无 [返回] 进行中节点文案，未开启时为空串 */
const pendingText = computed(() => (typeof props.pending === 'string' ? props.pending : '进行中'))
</script>

<template>
  <p v-if="!list.length && !pending" class="x-timeline-empty">{{ emptyText }}</p>
  <ul v-else :class="['x-timeline', `is-${mode}`]">
    <TimelineItem
      v-for="(item, i) in list"
      :key="i"
      :label="item.label"
      :content="item.content"
      :time="item.time"
      :color="item.color"
      :dot="item.dot"
      :class="mode === 'alternate' && i % 2 === 1 && 'is-flip'"
    />
    <li v-if="pending" class="x-timeline-pending" role="status">
      <span class="x-timeline-pending-dot" aria-hidden="true" />
      <span class="x-timeline-pending-text">{{ pendingText }}</span>
    </li>
  </ul>
</template>

<style scoped>
.x-timeline { display: flex; flex-direction: column; margin: 0; padding: 0; list-style: none; }
/* 竖线由子项统一绘制，父级只负责交替模式下的左右镜像 */
.x-timeline.is-alternate :deep(.x-timeline-item) { width: 50%; }
.x-timeline.is-alternate :deep(.x-timeline-item.is-flip) { align-self: flex-end; }
/* 空态与时间轴自身同宽，用左对齐短文本而不是居中大字，避免在侧栏里撑成一整块提示 */
.x-timeline-empty {
  margin: 0;
  padding: 18px 4px;
  font-size: var(--fs-body);
  color: var(--ink-faint);
}
/* 进行中节点：空心脉冲点表示「还没落定」，与已完成节点的实心点区分；
   文案用次级字色，不抢已完成记录的权重。 */
.x-timeline-pending { display: flex; align-items: center; gap: 8px; padding: 4px 0; }
.x-timeline-pending-dot {
  position: relative;
  width: 9px;
  height: 9px;
  flex: none;
  border-radius: 9999px;
  border: 2px solid var(--blue);
  background: transparent;
}
.x-timeline-pending-dot::after {
  content: '';
  position: absolute;
  inset: -4px;
  border-radius: 9999px;
  border: 1px solid var(--blue);
  opacity: .32;
  animation: timeline-pulse 1.8s var(--ease-reveal) infinite;
}
.x-timeline-pending-text { font-size: var(--fs-body); color: var(--ink-soft); }
@keyframes timeline-pulse {
  0% { transform: scale(.7); opacity: .36; }
  70% { transform: scale(1.5); opacity: 0; }
  100% { transform: scale(1.5); opacity: 0; }
}
@media (prefers-reduced-motion: reduce) {
  .x-timeline-pending-dot::after { animation: none; opacity: .32; }
}
</style>
