<script setup lang="ts">
import { computed } from 'vue'
import type { ControlSize } from '@/utils/controlSize'

const props = defineProps<{
  tone?: string
  dot?: boolean
  loading?: boolean
  /** 控件档位：标签字号与内距随档位收放，高度仍由内容行高决定 */
  size?: ControlSize
}>()

/* 语义色只有四种；字典里的历史色值就近归档 */
const TONE_MAP: Record<string, string> = {
  ok: 'ok', success: 'ok', primary: 'info', info: 'info', purple: 'info',
  danger: 'danger', error: 'danger', warn: 'danger', warning: 'danger', neutral: 'neutral', default: 'neutral',
}
const toneClass = computed(() => `tone-${TONE_MAP[props.tone ?? 'neutral'] ?? 'neutral'}`)
</script>

<template>
  <span :class="['tag', toneClass, size && size !== 'md' && `is-${size}`]" :aria-busy="loading || undefined">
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

/* 档位：标签没有固定高度，只收放字号与横向内距——改高度会让行内标签与基线错位。
   md 是基线（上游 --fs-sm 与既有内距），不写覆盖。 */
.tag.is-xs { font-size: var(--fs-control-xs); padding-inline: 6px; }
.tag.is-sm { font-size: var(--fs-control-sm); }
.tag.is-lg { font-size: var(--fs-control-lg); padding-inline: 10px; }
.tag.is-xs .tag-dot { width: 5px; height: 5px; }
.tag.is-lg .tag-dot { width: 7px; height: 7px; }
</style>
