<script setup lang="ts">
defineProps<{
  modelValue: boolean
  disabled?: boolean
  loading?: boolean
  label?: string
}>()
const emit = defineEmits<{ (e: 'update:modelValue', value: boolean): void }>()
</script>

<template>
  <label :class="['switch', modelValue && 'is-on', disabled && 'is-disabled', loading && 'is-loading']" :aria-busy="loading || undefined">
    <input
      type="checkbox"
      role="switch"
      :checked="modelValue"
      :disabled="disabled || loading"
      :aria-checked="modelValue"
      :aria-label="label ? undefined : '开关'"
      @change="emit('update:modelValue', ($event.target as HTMLInputElement).checked)"
    />
    <span class="switch-track">
      <span v-if="loading" class="switch-spinner" aria-hidden="true" />
      <span v-else class="switch-knob" />
    </span>
    <span v-if="label">{{ label }}</span>
    <slot />
  </label>
</template>

<style scoped>
/* 加载中把滑块换成转圈，占住滑块原位置 */
.switch-spinner {
  position: absolute;
  top: 50%;
  left: 2px;
  width: 18px;
  height: 18px;
  margin-top: -9px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 999px;
  animation: spin .7s linear infinite;
}

/* 加载态是「忙」不是「禁用」，保持不透明度只换光标 */
.switch.is-loading { cursor: progress; }
</style>
