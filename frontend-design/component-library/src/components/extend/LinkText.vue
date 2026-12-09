<script setup lang="ts">
/* 链接文字：语义色 + 可选下划线，禁用态降级为纯文本，无 href 时退化为 span。
   loading 期间同样降级为 span 并前置旋转环——此时点它没有意义，
   留着一个可点的 <a> 只会让用户反复点出重复请求。 */
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  href?: string
  target?: '_blank' | '_self'
  disabled?: boolean
  underline?: boolean
  type?: 'default' | 'primary' | 'success' | 'warning' | 'danger'
  /** 请求中：不可点，前置旋转环表达进度 */
  loading?: boolean
}>(), {
  target: '_self',
  type: 'primary',
})

/** [参数] 无 [返回] 禁用、请求中或无 href 时渲染为 span，否则渲染为 a */
const tag = computed(() => (props.disabled || props.loading || !props.href ? 'span' : 'a'))
</script>

<template>
  <component
    :is="tag"
    :class="['x-link', `tone-${type}`, underline && 'is-underline', disabled && 'is-disabled', loading && 'is-loading']"
    :href="disabled || loading ? undefined : href"
    :target="tag === 'a' ? target : undefined"
    :rel="tag === 'a' && target === '_blank' ? 'noopener noreferrer' : undefined"
    :aria-disabled="disabled || loading || undefined"
    :aria-busy="loading || undefined"
  >
    <span v-if="loading" class="x-link-spin" aria-hidden="true" />
    <slot />
  </component>
</template>

<style scoped>
.x-link {
  color: var(--blue);
  text-decoration: none;
  cursor: pointer;
  transition: color var(--ease-premium) .22s;
}
.x-link:hover { color: var(--blue-hover); }
.x-link.is-underline { text-decoration: underline; text-underline-offset: 3px; }
.x-link.tone-default { color: var(--ink-muted); }
.x-link.tone-default:hover { color: var(--ink); }
.x-link.tone-success { color: var(--leaf-text); }
.x-link.tone-warning { color: var(--cat-1-ink); }
.x-link.tone-danger { color: var(--red-text); }
.x-link.tone-danger:hover { color: var(--red); }
.x-link.is-disabled { color: var(--ink-faint); cursor: not-allowed; text-decoration: none; }
/* 请求中保留语义色，只去掉指针与悬停变色：颜色跳成灰色会被读成「已失效」而不是「正在处理」 */
.x-link.is-loading { cursor: progress; }
.x-link.is-loading:hover { color: inherit; }
.x-link-spin {
  display: inline-block;
  width: 11px;
  height: 11px;
  margin-right: 5px;
  vertical-align: -1px;
  border: 1.5px solid currentColor;
  border-top-color: transparent;
  border-radius: 9999px;
  animation: link-spin .7s linear infinite;
}
@keyframes link-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) {
  .x-link-spin { animation-duration: 2s; }
}
</style>
