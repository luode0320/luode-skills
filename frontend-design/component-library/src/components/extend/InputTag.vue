<script setup lang="ts">
/* 标签输入：回车把当前文本收成标签，退格在空输入时删末尾，标签上的叉逐个移除。
   max 限制标签总数，allowDuplicate 控制是否允许重复值。
   readonly 与 disabled 的区别：只读保留正常外观、文本仍可选中复制，只是不能增删；
   禁用会整体灰化并退出交互。 */
import { computed, nextTick, ref } from 'vue'
import Icon from '@/components/Icon.vue'
import { collapseOut } from '@/composables/morph'

const props = withDefaults(defineProps<{
  modelValue?: string[]
  placeholder?: string
  max?: number
  disabled?: boolean
  allowDuplicate?: boolean
  /** 只读：保留外观与可选文本，但不能新增或移除标签 */
  readonly?: boolean
  /** 有标签时在尾部显示一键清空 */
  allowClear?: boolean
}>(), {
  placeholder: '',
})

const emit = defineEmits<{ (e: 'update:modelValue', value: string[]): void }>()

const root = ref<HTMLElement | null>(null)
const input = ref<HTMLInputElement | null>(null)
const draft = ref('')

/** [返回] 当前标签数组 */
const tags = computed(() => props.modelValue ?? [])

/** [返回] 是否已达标签数量上限 */
const full = computed(() => props.max !== undefined && tags.value.length >= props.max)

/** [返回] 是否禁止改动标签集合 */
const locked = computed(() => Boolean(props.disabled || props.readonly))

/** [返回] 无 */
function commit() {
  if (locked.value) { draft.value = ''; return }
  const value = draft.value.trim()
  if (!value || full.value) { draft.value = ''; return }
  if (!props.allowDuplicate && tags.value.includes(value)) { draft.value = ''; return }
  emit('update:modelValue', [...tags.value, value])
  draft.value = ''
}

/** [参数] event 键盘事件 [返回] 无 */
function onKey(event: KeyboardEvent) {
  if (locked.value) return
  if (event.key === 'Enter') {
    event.preventDefault()
    commit()
  } else if (event.key === 'Backspace' && !draft.value && tags.value.length) {
    remove(tags.value.length - 1)
  }
}

/** [返回] 无；一键清空全部标签，走与单个移除相同的收拢动效口径 */
async function clearAll() {
  if (locked.value || !tags.value.length) return
  await collapseOut(root.value?.querySelector('.x-tag') ?? null)
  emit('update:modelValue', [])
}

/** [参数] index 被移除标签的下标 [返回] 无 */
/** [参数] index 要移除的标签下标 [参数] event 点击事件（键盘删除时不传） [返回] 无
 *  先让标签收拢到 0 再改数组：直接 splice 会让元素瞬间消失，
 *  在一排标签里看不出是哪一个没了。 */
async function remove(index: number, event?: MouseEvent) {
  const el = event
    ? (event.currentTarget as HTMLElement | null)?.closest('.x-tag')
    : root.value?.querySelectorAll('.x-tag')[index] ?? null
  await collapseOut(el)
  const next = tags.value.slice()
  next.splice(index, 1)
  emit('update:modelValue', next)
}

/** [返回] 无 */
function focusInput() {
  nextTick(() => input.value?.focus())
}
</script>

<template>
  <span
    ref="root"
    :class="['input-shell', 'x-tags', disabled && 'is-disabled', readonly && 'is-readonly']"
    :aria-readonly="readonly || undefined"
    @click="focusInput"
  >
    <span v-for="(tag, i) in tags" :key="`${tag}-${i}`" class="tag x-tag">
      {{ tag }}
      <span
        v-if="!disabled && !readonly"
        class="x-tag-x"
        role="button"
        :aria-label="`移除 ${tag}`"
        @click.stop="remove(i, $event)"
      ><Icon name="x" :size="12" /></span>
    </span>
    <input
      ref="input"
      v-model="draft"
      :placeholder="tags.length || readonly ? '' : placeholder"
      :disabled="disabled || full"
      :readonly="readonly"
      @keydown="onKey"
      @blur="commit"
    />
    <span
      v-if="allowClear && tags.length && !disabled && !readonly"
      class="input-clear"
      role="button"
      aria-label="清空全部标签"
      @click.stop="clearAll"
    ><Icon name="x" :size="13" /></span>
  </span>
</template>

<style scoped>
.x-tags {
  height: auto;
  min-height: var(--control-h);
  flex-wrap: wrap;
  gap: 6px;
  padding: 5px 10px;
  cursor: text;
}
.x-tags input { flex: 1; min-width: 60px; height: 26px; }
/* 只读不灰化：它表达「值不能改」而不是「控件不可用」，语义靠无叉号与不可输入传达 */
.x-tags.is-readonly { cursor: default; }
.x-tags.is-readonly input { cursor: default; }
.x-tag { height: 24px; }
.x-tag-x {
  display: inline-flex;
  align-items: center;
  color: var(--ink-faint);
  cursor: pointer;
  transition: color .15s var(--ease-reveal);
}
.x-tag-x:hover { color: var(--red-text); }
</style>
