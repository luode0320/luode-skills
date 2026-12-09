<script setup lang="ts">
/* 表单容器：把「数据模型 + 校验规则 + 错误态 + 提交」这一套编排收到一处。
   字段本体仍由 Field 承担（Field 属上游冻结层，不在此改动），本组件只负责收集与派发错误：
   过去每个调用点都要自己写一遍 errors ref、调 validate、再判 Object.keys 长度为 0，
   这里把这段重复编排上提，字段通过作用域插槽拿到当前 errors。
   边界：不做异步校验、不做字段级联动、不代替后端裁决；提交动作仍由调用方处理。 */
import { ref } from 'vue'
import { validate, type Rules } from '@/utils/validate'

/** 校验结果：字段名 -> 首条错误文案，无错误时该 key 不存在 */
export interface FormErrors {
  [key: string]: string | undefined
}

const props = withDefaults(defineProps<{
  model: Record<string, unknown>
  rules?: Rules<Record<string, unknown>>
  layout?: 'vertical' | 'inline'
  /** 整表只读：拦截提交，并把该值交回插槽由调用方下发给各控件 */
  disabled?: boolean
  /** 控件档位：只改本表内控件高度，不影响页面其他区域 */
  size?: 'sm' | 'md' | 'lg'
  /** 校验失败后滚动到首个出错字段，并把焦点交给该字段的控件 */
  scrollToFirstError?: boolean
}>(), {
  layout: 'vertical',
  disabled: false,
  size: 'md',
  scrollToFirstError: false,
})

const emit = defineEmits<{
  (e: 'submit'): void
  (e: 'invalid', errors: FormErrors): void
}>()

const errors = ref<FormErrors>({})
const root = ref<HTMLFormElement | null>(null)

/** [参数] 无 [返回] 无；错误文案由 Field 以 role="alert" 渲染，据此定位字段并交出控制权 */
function focusFirstError() {
  const alert = root.value?.querySelector<HTMLElement>('[role="alert"]')
  if (!alert) return
  alert.scrollIntoView({ block: 'center', behavior: 'smooth' })
  const control = alert.closest('.field')?.querySelector<HTMLElement>('input, textarea, select, button, [tabindex]')
  control?.focus({ preventScroll: true })
}

/** [参数] 无 [返回] 全部通过为 true；把 validate 的结果同时写入错误态供插槽读取 */
function runValidate() {
  errors.value = validate(props.model, props.rules ?? {})
  return Object.keys(errors.value).length === 0
}

/** [参数] 无 [返回] 无；先校验再决定是否上抛 submit，失败时把错误一并交回调用方 */
function submit() {
  if (props.disabled) return
  if (runValidate()) emit('submit')
  else {
    if (props.scrollToFirstError) focusFirstError()
    emit('invalid', errors.value)
  }
}

/** [参数] 无 [返回] 无；清空错误态（表单重置后调用） */
function clear() {
  errors.value = {}
}

defineExpose({ validate: runValidate, submit, clear })
</script>

<template>
  <form
    ref="root"
    class="form-grid x-form"
    :class="[`is-${layout}`, `is-size-${size}`]"
    :data-disabled="disabled || undefined"
    :aria-disabled="disabled || undefined"
    novalidate
    @submit.prevent="submit"
  >
    <slot :errors="errors" :submit="submit" :validate="runValidate" :clear="clear" :disabled="disabled" />
  </form>
</template>

<style scoped>
/* 排布复用上游 components.css 的 .form-grid（两列 + .span-2 通栏），
   这样 Field 的 span/wide 在表单里继续生效，不在扩展层再造一套栅格；
   这里只补上游没有的竖排与横排两种收口。 */
.x-form.is-vertical { grid-template-columns: minmax(0, 1fr); }
.x-form.is-inline {
  grid-template-columns: none;
  grid-auto-flow: column;
  grid-auto-columns: max-content;
  align-items: start; /* 避免辅助文案把行顶高，导致两列不对齐 */
  gap: 12px;
}
/* 控件档位只在本表内重设 --control-h：字段里的输入框、下拉、按钮都读这一个令牌，
   在容器上覆盖即可整表对齐，不必给每个控件逐个传 size。md 即基准档，不写规则。 */
.x-form.is-size-sm { --control-h: var(--control-h-sm); }
.x-form.is-size-lg { --control-h: var(--control-h-lg); }
</style>
