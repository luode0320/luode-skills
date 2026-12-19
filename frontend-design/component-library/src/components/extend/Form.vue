<script setup lang="ts">
/* 表单容器：把「数据模型 + 校验规则 + 错误态 + 提交」这一套编排收到一处。
   字段本体仍由 Field 承担（Field 属上游冻结层，不在此改动），本组件只负责收集与派发错误：
   过去每个调用点都要自己写一遍 errors ref、调 validate、再判 Object.keys 长度为 0，
   这里把这段重复编排上提，字段通过作用域插槽拿到当前 errors。
   能力边界：
   - 规则既可是同步（返回文案或 undefined），也可是异步（返回 Promise 或 async 函数）。
     异步规则在本组件内按顺序短路求值，不改上游冻结的 utils/validate.ts。
   - 字段联动：linkage 声明 { 上游字段: [下游字段] }，上游变化时就地重校验下游。
   - 提交动作仍由调用方处理；reset 清空错误并按挂载时快照复原模型。 */
import { nextTick, ref, watch } from 'vue'
import { validate, type Rule, type Rules } from '@/utils/validate'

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
  /** 字段联动表：{ 上游字段: [受影响的下游字段] }，上游变化时就地重校验下游 */
  linkage?: Record<string, string[]>
  /** 是否在输入时即校验（默认只在提交与联动时跑） */
  validateOnChange?: boolean
}>(), {
  layout: 'vertical',
  disabled: false,
  size: 'md',
  scrollToFirstError: false,
  linkage: () => ({}),
  validateOnChange: false,
})

const emit = defineEmits<{
  (e: 'submit'): void
  (e: 'invalid', errors: FormErrors): void
  (e: 'validate', errors: FormErrors): void
}>()

const errors = ref<FormErrors>({})
const root = ref<HTMLFormElement | null>(null)
const validating = ref(false)

/** 异步判定的兜底：连续改动时只认最后一次结果，避免旧响应覆盖新状态 */
let validateToken = 0

/** [参数] value 规则返回值 [返回] 是否 thenable */
function isThenable(value: unknown): value is Promise<unknown> {
  return !!value && typeof (value as { then?: unknown }).then === 'function'
}

/** 带 async 标记的规则函数：靠 constructor.name 识别，覆盖 async () => {} 写法 */
function isAsyncFunction(rule: Rule): boolean {
  return rule.constructor.name === 'AsyncFunction'
}

/** [参数] rules 规则表 [返回] 是否含异步规则；Form 据此决定走同步还是异步通道 */
function hasAsyncRules(rules: Rules<Record<string, unknown>>): boolean {
  for (const key of Object.keys(rules) as (keyof typeof rules)[]) {
    for (const rule of rules[key] ?? []) {
      if (isAsyncFunction(rule)) return true
    }
  }
  return false
}

/** [参数] form 数据模型 rules 规则表 [返回] Promise<errors>；逐字段串行、首个失败即停 */
async function validateAsync(
  form: Record<string, unknown>,
  rules: Rules<Record<string, unknown>>,
): Promise<FormErrors> {
  const out: FormErrors = {}
  for (const key of Object.keys(rules) as string[]) {
    for (const rule of (rules[key] ?? []) as Rule[]) {
      let message: string | undefined
      try {
        const value = rule(form[key])
        message = isThenable(value) ? await (value as Promise<string | undefined>) : value
      } catch (error) {
        /* 规则抛错按失败处理：不把异常抛给调用方，也不当成通过 */
        message = error instanceof Error ? error.message : '校验未通过'
      }
      if (typeof message === 'string' && message) {
        out[key] = message
        break
      }
    }
  }
  return out
}

/** [参数] 无 [返回] 无；错误文案由 Field 以 role="alert" 渲染，据此定位字段并交出控制权 */
function focusFirstError() {
  const alert = root.value?.querySelector<HTMLElement>('[role="alert"]')
  if (!alert) return
  alert.scrollIntoView({ block: 'center', behavior: 'smooth' })
  const control = alert.closest('.field')?.querySelector<HTMLElement>('input, textarea, select, button, [tabindex]')
  control?.focus({ preventScroll: true })
}

/** [参数] 无 [返回] Promise<boolean> 全部通过为 true；有异步规则时自动走异步通道，结果写回错误态 */
async function runValidate(): Promise<boolean> {
  const token = ++validateToken
  const rules = props.rules ?? {}
  if (hasAsyncRules(rules)) {
    validating.value = true
    const result = await validateAsync(props.model, rules)
    validating.value = false
    if (token !== validateToken) return false
    errors.value = result
    emit('validate', result)
    return Object.keys(result).length === 0
  }
  /* 同步通道：规则可能写成普通函数但返回 Promise，逐个取结果再按 thenable 兜底，
     避免把 Promise 本身当成错误文案写进错误态。 */
  const result = await collectSync(props.model, rules)
  if (token !== validateToken) return false
  errors.value = result
  emit('validate', result)
  return Object.keys(result).length === 0
}

/** [参数] form 数据模型 rules 规则表 [返回] Promise<errors>；同步规则逐个求值，遇 thenable 就地 await */
async function collectSync(
  form: Record<string, unknown>,
  rules: Rules<Record<string, unknown>>,
): Promise<FormErrors> {
  const out: FormErrors = {}
  for (const key of Object.keys(rules) as string[]) {
    for (const rule of (rules[key] ?? []) as Rule[]) {
      const value = rule(form[key])
      const message = isThenable(value) ? await (value as Promise<string | undefined>) : value
      if (typeof message === 'string' && message) {
        out[key] = message
        break
      }
    }
  }
  return out
}

/** [参数] fields 只校验这些字段 [返回] Promise<boolean>；联动与单字段失焦时用，不打断其它字段 */
async function validateFields(fields: string[]): Promise<boolean> {
  const rules = props.rules ?? {}
  const picked: Record<string, unknown> = {}
  for (const field of fields) {
    const list = (rules as Record<string, unknown>)[field]
    if (list) picked[field] = list
  }
  if (!Object.keys(picked).length) return true
  const token = ++validateToken
  const result = hasAsyncRules(picked as Rules<Record<string, unknown>>)
    ? await validateAsync(props.model, picked as Rules<Record<string, unknown>>)
    : validate(props.model, picked as Rules<Record<string, unknown>>)
  if (token !== validateToken) return false
  const next: FormErrors = { ...errors.value }
  for (const field of Object.keys(picked)) delete next[field]
  Object.assign(next, result)
  errors.value = next
  emit('validate', errors.value)
  return !fields.some(field => next[field])
}

/** [参数] 无 [返回] Promise<boolean>；先校验再决定是否上抛 submit，失败时把错误一并交回调用方 */
async function submit(): Promise<boolean> {
  if (props.disabled) return false
  const ok = await runValidate()
  if (ok) { emit('submit'); return true }
  if (props.scrollToFirstError) focusFirstError()
  emit('invalid', errors.value)
  return false
}

/** [参数] fields 可选，只清这些字段的错误 [返回] 无；表单重置后调用 */
function clear(fields?: string[]) {
  if (!fields?.length) { errors.value = {}; return }
  const next = { ...errors.value }
  for (const field of fields) delete next[field]
  errors.value = next
}

/** [参数] 无 [返回] 无；重置表单：清空错误并把模型复原到挂载时的快照（深拷贝避免引用走样） */
const initialModel = JSON.parse(JSON.stringify(props.model ?? {})) as Record<string, unknown>
function reset() {
  validateToken += 1
  validating.value = false
  errors.value = {}
  for (const key of Object.keys(props.model)) {
    if (key in initialModel) props.model[key] = initialModel[key]
    else delete props.model[key]
  }
  emit('validate', errors.value)
}

/* 字段联动：上游字段变化时，重校验下游声明的字段（同步规则立刻出结果，异步规则等最近一次） */
for (const source of Object.keys(props.linkage ?? {})) {
  watch(() => props.model[source], () => {
    const targets = props.linkage?.[source] ?? []
    if (targets.length) void validateFields(targets)
  })
}

/* 输入即校验：显式开启时，模型任一字段变化后重跑一次 */
if (props.validateOnChange) {
  watch(() => ({ ...props.model }), () => { void runValidate() }, { deep: true })
}

watch(() => props.rules, () => { void nextTick(() => { if (Object.keys(errors.value).length) void runValidate() }) })

defineExpose({ validate: runValidate, validateFields, submit, clear, reset, validating, errors })
</script>

<template>
  <form
    ref="root"
    class="form-grid x-form"
    :class="[`is-${layout}`, `is-size-${size}`]"
    :data-disabled="disabled || undefined"
    :aria-disabled="disabled || undefined"
    :aria-busy="validating || undefined"
    novalidate
    @submit.prevent="submit"
  >
    <slot :errors="errors" :submit="submit" :validate="runValidate" :clear="clear" :disabled="disabled" :validating="validating" />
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
