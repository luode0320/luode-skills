<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import Select from '@/components/ui/Select.vue'
import { deptTree, ensureDepts, flattenDepts } from '@/composables/dept'
import type { Dept } from '@/data'

/* 部门下拉：按组织层级缩进，可搜索。exclude 用于编辑部门时排除自身及下级。 */
const props = withDefaults(defineProps<{
  modelValue: number | null | undefined
  data?: Dept[]
  placeholder?: string
  /** 顶层选项（如「无上级部门」），值为 0 */
  rootLabel?: string
  excludeIds?: number[]
  invalid?: boolean
  clearable?: boolean
}>(), {
  placeholder: '请选择部门',
})
const emit = defineEmits<{ (e: 'update:modelValue', value: number | null): void }>()

/* 取数期骨架：部门尚未到位时显示加载态，避免把「还没加载」显示成「无匹配项」 */
const pending = ref(!props.data && deptTree.value.length === 0)
onMounted(async () => {
  if (props.data) return
  try { await ensureDepts() } finally { pending.value = false }
})

const options = computed(() => [
  ...(props.rootLabel ? [{ label: props.rootLabel, value: 0 }] : []),
  ...flattenDepts(props.data ?? deptTree.value).map(({ dept, depth }) => ({
    label: dept.name,
    value: dept.id,
    depth: depth + (props.rootLabel ? 1 : 0),
    disabled: props.excludeIds?.includes(dept.id) || dept.status !== 1,
  })),
])
</script>

<template>
  <Select
    :model-value="modelValue"
    :options="options"
    :placeholder="placeholder"
    :invalid="invalid"
    :clearable="clearable"
    filterable
    :loading="pending"
    empty-text="暂无部门"
    @update:model-value="emit('update:modelValue', $event === '' || $event === null || $event === undefined ? null : Number($event))"
  />
</template>
