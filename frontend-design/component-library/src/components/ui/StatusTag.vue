<script setup lang="ts">
import type { ControlSize } from '@/utils/controlSize'
import Tag from './Tag.vue'

withDefaults(defineProps<{
  status: number | boolean
  on?: string
  off?: string
  /** 状态仍在判定中：标签把圆点换成转圈，不先报一个可能翻转的状态 */
  loading?: boolean
  /** 控件档位：原样转发给 Tag，状态标签与普通标签保持同一套档位 */
  size?: ControlSize
}>(), {
  on: '正常',
  off: '停用',
  loading: false,
})
</script>

<template>
  <Tag :tone="status === 1 || status === true ? 'ok' : 'neutral'" :loading="loading" :size="size" dot>{{ status === 1 || status === true ? on : off }}</Tag>
</template>
