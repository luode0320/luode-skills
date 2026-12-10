<script setup lang="ts">
import { computed } from 'vue'
import type { ControlSize } from '@/utils/controlSize'
import Tag from '@/components/ui/Tag.vue'
import { useDict } from '@/composables/dict'

/* 字典值展示：按字典数据的标签文本与样式渲染，找不到时原样显示。 */
const props = defineProps<{
  type: string
  value: string | number | null | undefined
  /** 控件档位：原样转发给 Tag，字典标签与普通标签共用一套档位 */
  size?: ControlSize
  /** 字典仍在取数：标签显示转圈，不先把「—」当成真实空值报出去 */
  loading?: boolean
}>()

const dict = useDict(props.type)
const item = computed(() => dict.value.find(d => d.value === String(props.value ?? '')))
</script>

<template>
  <Tag :tone="item?.tone" :size="size" :loading="loading" dot>{{ item?.label ?? value ?? '—' }}</Tag>
</template>
