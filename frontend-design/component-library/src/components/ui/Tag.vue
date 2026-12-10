<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  tone?: string
  dot?: boolean
  loading?: boolean
}>()

/* 语义色只有四种；字典里的历史色值就近归档 */
const TONE_MAP: Record<string, string> = {
  ok: 'ok', success: 'ok', primary: 'info', info: 'info', purple: 'info',
  danger: 'danger', error: 'danger', warn: 'danger', warning: 'danger', neutral: 'neutral', default: 'neutral',
}
const toneClass = computed(() => `tone-${TONE_MAP[props.tone ?? 'neutral'] ?? 'neutral'}`)
</script>

<template>
  <span :class="['tag', toneClass]" :aria-busy="loading || undefined">
    <span v-if="loading" class="tag-spinner" aria-hidden="true" />
    <span v-else-if="dot" class="tag-dot" />
    <slot />
  </span>
</template>

<style scoped>
/* 加载中把状态圆点换成同尺寸转圈，标签高度不跳动 */
.tag-spinner {
  width: 8px;
  height: 8px;
  flex: none;
  border: 1.5px solid currentColor;
  border-right-color: transparent;
  border-radius: 999px;
  animation: spin .7s linear infinite;
}
</style>
