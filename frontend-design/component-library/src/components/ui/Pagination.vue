<script setup lang="ts">
import { computed } from 'vue'
import type { ControlSize } from '@/utils/controlSize'
import Icon from '@/components/Icon.vue'
import Select from './Select.vue'

const props = withDefaults(defineProps<{
  total: number
  page: number
  pageSize: number
  sizes?: number[]
  disabled?: boolean
  /** 控件档位：页码按钮与每页条数下拉同步收放，四档全走 --control-h-* */
  size?: ControlSize
}>(), {
  sizes: () => [10, 20, 50, 100],
  size: 'md',
})

const emit = defineEmits<{
  (e: 'update:page', value: number): void
  (e: 'update:pageSize', value: number): void
}>()

const pages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))
const start = computed(() => (props.total === 0 ? 0 : (props.page - 1) * props.pageSize + 1))
const end = computed(() => Math.min(props.total, props.page * props.pageSize))
const sizeOptions = computed(() => props.sizes.map(size => ({ label: `${size} 条/页`, value: size })))

const nums = computed<(number | '…')[]>(() => {
  const list: (number | '…')[] = []
  for (let i = 1; i <= pages.value; i += 1) {
    if (i === 1 || i === pages.value || Math.abs(i - props.page) <= 1) list.push(i)
    else if (list[list.length - 1] !== '…') list.push('…')
  }
  return list
})

/**
 * 跳转到指定页码，越界时钳制在首末页之间。
 * [参数] value: 目标页码
 * [返回] 无
 * 最近修改时间：2026-12-10 11:08:00；新增禁用态拦截。
 */
function go(value: number) {
  if (props.disabled) return
  const next = Math.min(pages.value, Math.max(1, value))
  if (next !== props.page) emit('update:page', next)
}
</script>

<template>
  <nav :class="['pager', size !== 'md' && `is-${size}`, disabled && 'is-disabled']" aria-label="分页" :aria-disabled="disabled || undefined">
    <div class="pager-info">共 <b class="tnum">{{ total }}</b> 条<template v-if="total">，当前 <b class="tnum">{{ start }}–{{ end }}</b></template></div>
    <div class="pager-ctrl">
      <div style="width: 112px; margin-right: 6px">
        <Select :model-value="pageSize" :options="sizeOptions" :disabled="disabled" :size="size" @update:model-value="emit('update:pageSize', Number($event))" />
      </div>
      <button type="button" class="pg-btn" :disabled="disabled || page <= 1" aria-label="上一页" @click="go(page - 1)">
        <Icon name="chevronLeft" :size="15" />
      </button>
      <template v-for="(n, i) in nums" :key="n === '…' ? `d${i}` : n">
        <span v-if="n === '…'" class="pg-dots">…</span>
        <button
          v-else
          type="button"
          :class="['pg-btn', 'tnum', n === page && 'is-active m-pill']"
          :aria-current="n === page ? 'page' : undefined"
          :disabled="disabled"
          @click="go(n)"
        >{{ n }}</button>
      </template>
      <button type="button" class="pg-btn" :disabled="disabled || page >= pages" aria-label="下一页" @click="go(page + 1)">
        <Icon name="chevronRight" :size="15" />
      </button>
    </div>
  </nav>
</template>

<style scoped>
/* 页码按钮高度与下拉同步：四档只换令牌，md 是基线（上游 30px 的 .pg-btn 不动）。
   字号随档位收放，否则高度变了字没变，按钮会显得空。 */
.pager.is-xs :deep(.pg-btn) { min-width: 24px; height: var(--control-h-xs); font-size: var(--fs-control-xs); }
.pager.is-sm :deep(.pg-btn) { min-width: 26px; height: var(--control-h-sm); font-size: var(--fs-control-sm); }
.pager.is-lg :deep(.pg-btn) { min-width: 36px; height: var(--control-h-lg); font-size: var(--fs-control-lg); }
.pager.is-xs .pager-info,
.pager.is-sm .pager-info { font-size: var(--fs-caption); }
</style>
