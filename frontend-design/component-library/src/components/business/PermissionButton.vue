<script setup lang="ts">
import { computed } from 'vue'
import Button from '@/components/ui/Button.vue'
import IconButton from '@/components/ui/IconButton.vue'
import { hasPermission } from '@/directives/permission'

/* 权限按钮：没有权限码时不渲染（而不是禁用），与后端 @RequiresPermission 使用同一套编码。
   传 iconOnly 时渲染为行内图标按钮，label 作为提示与无障碍名称。 */
const props = withDefaults(defineProps<{
  perm?: string | string[]
  variant?: 'primary' | 'secondary' | 'ghost' | 'text' | 'danger'
  icon?: string
  label?: string
  iconOnly?: boolean
  danger?: boolean
  size?: 'md' | 'sm'
  loading?: boolean
  disabled?: boolean
}>(), {
  variant: 'secondary',
  size: 'md',
})

const allowed = computed(() => hasPermission(props.perm))
</script>

<template>
  <span
    v-if="allowed && iconOnly"
    class="perm-icon-btn"
    :aria-busy="loading || undefined"
    :aria-disabled="disabled || loading || undefined"
  >
    <IconButton
      :name="icon ?? 'more'"
      :label="label ?? ''"
      :danger="danger"
      :disabled="disabled || loading"
      small
    />
    <span v-if="loading" class="spinner perm-icon-spinner" aria-hidden="true" />
  </span>
  <Button
    v-else-if="allowed"
    :variant="variant"
    :icon="icon"
    :size="size"
    :danger="danger"
    :loading="loading"
    :disabled="disabled"
    :aria-disabled="disabled || undefined"
  ><slot>{{ label }}</slot></Button>
</template>

<style scoped>
/* 图标态容器：给加载转圈提供定位基准 */
.perm-icon-btn {
  position: relative;
  display: inline-flex;
}

/* 加载中图标让位给转圈，避免两个图形叠在一起 */
.perm-icon-btn[aria-busy='true'] :deep(.icon) {
  opacity: 0;
}

.perm-icon-spinner {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 14px;
  height: 14px;
  margin: -7px 0 0 -7px;
  color: var(--ink-soft);
}
</style>
