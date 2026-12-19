<script setup lang="ts">
/* 上传：前端文件选择、列表管理与进度推进。
   值通道支持两种用法：传 `fileList` 即受控（组件只回传不落库，配合 v-model:file-list），
   不传则由组件自持列表 —— 示例页与轻量页面直接可用，不必先在外面搭一层状态。
   上传通道：给了 `action` 就发起真实 XHR 上传（`FormData` 字段名由 fieldName 指定，
   可带 headers 与 withCredentials，进度由 xhr.upload.onprogress 回写）；不给 action
   仍按 autoUpload 模拟推进并写回记录，卸载时清掉全部计时器。 */
import { computed, onBeforeUnmount, ref } from 'vue'
import Icon from '@/components/Icon.vue'

export interface UploadFile {
  uid: string
  name: string
  size?: number
  /** ready 待处理 / uploading 上传中 / success 完成 / error 失败 */
  status: 'ready' | 'uploading' | 'success' | 'error'
  percent?: number
  url?: string
}

/** 真实上传的附加字段：xhr 返回的响应文本或失败原因，供调用方定位问题 */
export interface UploadResult {
  file: UploadFile
  response?: unknown
  error?: string
}

const props = withDefaults(defineProps<{
  /** 受控列表：传入即由调用方持有真相，组件只回传新数组 */
  fileList?: UploadFile[]
  accept?: string
  multiple?: boolean
  disabled?: boolean
  /** 最多保留几条，0 表示不限 */
  limit?: number
  drag?: boolean
  /** 选中后自动推进：有 action 走真实上传，无 action 走模拟进度 */
  autoUpload?: boolean
  /** 真实上传地址；不传时退回纯前端模拟进度 */
  action?: string
  /** 上传时附加的请求头，如 { Authorization: 'Bearer ...' } */
  headers?: Record<string, string>
  /** FormData 里承载文件的字段名，默认 file */
  fieldName?: string
  /** 跨域时是否携带 Cookie */
  withCredentials?: boolean
  /** 选中后、上传前的拦截：返回 false 阻止该文件入列；返回 Promise 可做异步校验 */
  beforeUpload?: (file: File, list: UploadFile[]) => boolean | Promise<boolean>
}>(), {
  limit: 0,
  drag: false,
  autoUpload: false,
  fieldName: 'file',
  withCredentials: false,
})

const emit = defineEmits<{
  (e: 'update:fileList', fileList: UploadFile[]): void
  (e: 'change', fileList: UploadFile[]): void
  (e: 'remove', file: UploadFile): void
  (e: 'progress', file: UploadFile, percent: number): void
  (e: 'success', file: UploadFile): void
  (e: 'error', result: UploadResult): void
}>()

const input = ref<HTMLInputElement | null>(null)
const dragOver = ref(false)
/** 非受控模式的真相源；受控模式下只作占位，不参与渲染 */
const inner = ref<UploadFile[]>([])
/** 进行中的模拟计时器，按 uid 索引，卸载或移除时逐个清掉 */
const timers = new Map<string, number>()
/** 真实上传的 xhr 实例，按 uid 索引，移除与卸载时 abort */
const requests = new Map<string, XMLHttpRequest>()
/** 原始文件对象，按 uid 索引：真实上传要把它装进 FormData */
const rawFiles = new Map<string, File>()

/* 受控与否只看调用方有没有真的传 fileList：有 prop 就是受控，没传就自己持有 */
const controlled = computed(() => props.fileList !== undefined)
const files = computed<UploadFile[]>(() => props.fileList ?? inner.value)
const reachLimit = computed(() => props.limit > 0 && files.value.length >= props.limit)

/**
 * [参数] next 新的完整列表
 * [返回] 无；受控模式回传调用方，非受控模式写自身状态，两条通道都广播 change
 */
function commit(next: UploadFile[]) {
  if (controlled.value) emit('update:fileList', next)
  else inner.value = next
  emit('change', next)
}

/** [参数] 无 [返回] 无：点击触发隐藏 input 的选文件 */
function openPicker() {
  if (props.disabled || reachLimit.value) return
  input.value?.click()
}

/** [参数] size 字节数 [返回] 可读尺寸文本 */
function prettySize(size?: number): string {
  if (!size) return ''
  if (size < 1024) return `${size} B`
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`
  return `${(size / 1024 / 1024).toFixed(1)} MB`
}

/** [参数] 无 [返回] 无：重置 input 值，保证同一文件可再次选择触发 change */
function resetInput() {
  if (input.value) input.value.value = ''
}

/** [参数] file 原始文件 [返回] 列表记录，uid 用时间戳加随机串兜底唯一 */
function toRecord(file: File): UploadFile {
  return {
    uid: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
    name: file.name,
    size: file.size,
    status: 'ready',
    percent: 0,
  }
}

/**
 * [参数] raw 选中的原始文件数组
 * [返回] Promise<void>：按 limit 截断入列并广播新列表；
 *        有 action 时走真实 XHR 上传，无 action 时走定时器模拟
 */
async function intake(raw: File[]) {
  const room = props.limit > 0 ? Math.max(0, props.limit - files.value.length) : raw.length
  const candidates = raw.slice(0, room)
  /* 拦截器：同步返回 false 或异步解析为 false 都跳过该文件，不阻断同批其它文件 */
  const accepted: UploadFile[] = []
  for (const file of candidates) {
    if (props.beforeUpload) {
      try {
        const verdict = await props.beforeUpload(file, files.value)
        if (verdict === false) continue
      } catch {
        continue
      }
    }
    const record = toRecord(file)
    rawFiles.set(record.uid, file)
    accepted.push(record)
  }
  if (!accepted.length) return
  commit([...files.value, ...accepted])
  if (!props.autoUpload) return
  for (const record of accepted) {
    if (props.action) void upload(record)
    else runProgress(record)
  }
}

/** [参数] uid 记录标识 [返回] 无：停掉该条记录的模拟计时器并移出索引 */
function stopTimer(uid: string) {
  const timer = timers.get(uid)
  if (timer === undefined) return
  window.clearInterval(timer)
  timers.delete(uid)
}

/** [参数] uid 记录标识 [返回] 无：中止该条记录的真实上传并清掉句柄 */
function stopRequest(uid: string) {
  const xhr = requests.get(uid)
  if (!xhr) return
  xhr.abort()
  requests.delete(uid)
}

/** [参数] uid 记录标识 status 新状态 percent 进度 [返回] 无：就地写回一条记录并广播 */
function patch(uid: string, patchData: Partial<UploadFile>) {
  const next = files.value.map((item) => (item.uid === uid ? { ...item, ...patchData } : item))
  commit(next)
  return next.find((item) => item.uid === uid)
}

/**
 * [参数] file 刚入列的记录
 * [返回] 无：逐格推进 percent，每格写回记录并广播 progress，走完置 success
 *        写回走 commit，因此受控与非受控两种用法都能看到进度条动起来
 */
function runProgress(file: UploadFile) {
  if (timers.has(file.uid)) return
  let percent = 0
  const timer = window.setInterval(() => {
    percent = Math.min(100, percent + 20)
    const current = files.value.find((item) => item.uid === file.uid)
    /* 记录已被移除或调用方删掉该条：停表，避免继续对着不存在的行推进 */
    if (!current) {
      stopTimer(file.uid)
      return
    }
    const next = files.value.map((item) => (
      item.uid === file.uid
        ? { ...item, status: (percent >= 100 ? 'success' : 'uploading') as UploadFile['status'], percent }
        : item
    ))
    commit(next)
    emit('progress', next.find((item) => item.uid === file.uid) ?? current, percent)
    if (percent >= 100) {
      stopTimer(file.uid)
      emit('success', next.find((item) => item.uid === file.uid) ?? current)
    }
  }, 220)
  timers.set(file.uid, timer)
}

/** [参数] file 入列记录 [返回] Promise<void>；用 XHR 发起真实上传，进度与结果都写回列表 */
async function upload(file: UploadFile) {
  const raw = rawFiles.get(file.uid)
  if (!raw || !props.action) return
  stopTimer(file.uid)
  stopRequest(file.uid)
  const xhr = new XMLHttpRequest()
  requests.set(file.uid, xhr)
  xhr.open('POST', props.action, true)
  xhr.withCredentials = props.withCredentials
  for (const [name, value] of Object.entries(props.headers ?? {})) xhr.setRequestHeader(name, value)
  xhr.upload.onprogress = (event) => {
    if (!event.lengthComputable) return
    const percent = Math.round((event.loaded / event.total) * 100)
    patch(file.uid, { status: 'uploading', percent })
    const current = files.value.find((item) => item.uid === file.uid)
    if (current) emit('progress', current, percent)
  }
  xhr.onload = () => {
    requests.delete(file.uid)
    const ok = xhr.status >= 200 && xhr.status < 300
    let response: unknown = xhr.responseText
    try { response = xhr.responseText ? JSON.parse(xhr.responseText) : '' } catch { /* 非 JSON 响应按原文本回传 */ }
    if (ok) {
      const done = patch(file.uid, { status: 'success', percent: 100 })
      if (done) emit('success', done)
    } else {
      const failed = patch(file.uid, { status: 'error', percent: 0 })
      emit('error', { file: failed ?? file, response, error: `HTTP ${xhr.status}` })
    }
  }
  xhr.onerror = () => {
    requests.delete(file.uid)
    const failed = patch(file.uid, { status: 'error', percent: 0 })
    emit('error', { file: failed ?? file, error: '网络错误' })
  }
  xhr.onabort = () => { requests.delete(file.uid) }
  const form = new FormData()
  form.append(props.fieldName, raw)
  xhr.send(form)
}

/** [参数] event 选择事件 [返回] 无：取文件列表交给 intake 并复位 input */
function onPick(event: Event) {
  const list = (event.target as HTMLInputElement).files
  if (list?.length) void intake(Array.from(list))
  resetInput()
}

/** [参数] 无 [返回] 无：拖入高亮只在可用时点亮，禁用与超限不响应 */
function onDragOver() {
  if (props.disabled || reachLimit.value) return
  dragOver.value = true
}

/** [参数] event 拖拽落点事件 [返回] 无：拖入文件同样走 intake */
function onDrop(event: DragEvent) {
  dragOver.value = false
  if (props.disabled || reachLimit.value) return
  const list = event.dataTransfer?.files
  if (list?.length) void intake(Array.from(list))
}

/** [参数] file 列表记录 [返回] 无：移除一条记录并广播 remove 与 change */
function remove(file: UploadFile) {
  stopTimer(file.uid)
  stopRequest(file.uid)
  rawFiles.delete(file.uid)
  commit(files.value.filter((item) => item.uid !== file.uid))
  emit('remove', file)
}

onBeforeUnmount(() => {
  for (const timer of timers.values()) window.clearInterval(timer)
  timers.clear()
  for (const xhr of requests.values()) xhr.abort()
  requests.clear()
  rawFiles.clear()
})
</script>

<template>
  <div :class="['x-upload', disabled && 'is-disabled']">
    <div
      v-if="drag"
      :class="['x-upload-drop', dragOver && 'is-over', disabled && 'is-disabled']"
      role="button"
      :tabindex="disabled ? -1 : 0"
      :aria-disabled="disabled || undefined"
      aria-label="点击或拖拽文件到此处"
      @click="openPicker"
      @keydown.enter.prevent="openPicker"
      @keydown.space.prevent="openPicker"
      @dragover.prevent="onDragOver"
      @dragleave="dragOver = false"
      @drop.prevent="onDrop"
    >
      <span class="x-upload-ico m-groove"><Icon name="upload" :size="20" /></span>
      <span class="x-upload-main">点击或拖拽文件到此处</span>
      <span v-if="accept" class="x-upload-hint">支持 {{ accept }}</span>
      <span v-else-if="limit > 0" class="x-upload-hint">最多 {{ limit }} 个文件</span>
    </div>
    <button
      v-else
      type="button"
      class="btn btn-secondary"
      :disabled="disabled || reachLimit"
      @click="openPicker"
    >
      <Icon name="upload" :size="16" />
      <span>选择文件</span>
    </button>

    <input
      ref="input"
      class="sr-only"
      type="file"
      :accept="accept"
      :multiple="multiple"
      :disabled="disabled"
      @change="onPick"
    />

    <ul v-if="files.length" class="x-upload-list">
      <li v-for="file in files" :key="file.uid" class="x-upload-item m-groove">
        <span class="x-upload-name ellipsis">{{ file.name }}</span>
        <span class="x-upload-size tnum">{{ prettySize(file.size) }}</span>
        <span :class="['tag', file.status === 'success' ? 'tone-ok' : file.status === 'error' ? 'tone-danger' : 'tone-info']">
          {{ file.status === 'success' ? '完成' : file.status === 'error' ? '失败' : file.status === 'uploading' ? '上传中' : '待处理' }}
        </span>
        <span v-if="file.status === 'uploading'" class="x-upload-bar">
          <span class="x-upload-fill" :style="{ width: `${file.percent ?? 0}%` }" />
        </span>
        <button
          type="button"
          class="icon-btn icon-btn-sm"
          :aria-label="`移除 ${file.name}`"
          :disabled="disabled"
          @click="remove(file)"
        ><Icon name="x" :size="14" /></button>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.x-upload { display: flex; flex-direction: column; gap: 10px; }
.x-upload.is-disabled { opacity: .6; }
.x-upload-drop {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px;
  border: 1px dashed var(--line-strong);
  border-radius: var(--r-md);
  background: var(--input-bg);
  box-shadow: var(--edge);
  cursor: pointer;
  transition: border-color .2s var(--ease-reveal), background .2s var(--ease-reveal);
}
.x-upload-drop:hover,
.x-upload-drop.is-over { border-color: var(--blue); background: var(--blue-soft); }
/* 禁用态不跟 hover 点亮：光标已说明不可用，底色再变亮会让人以为仍可投放 */
.x-upload-drop.is-disabled,
.x-upload-drop.is-disabled:hover { cursor: not-allowed; border-color: var(--line-strong); background: var(--input-bg); }
.x-upload-drop:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
.x-upload-ico {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--r-sm);
  color: var(--ink-faint);
}
.x-upload-main { font-size: var(--fs-body); font-weight: 620; color: var(--ink); }
.x-upload-hint { font-size: var(--fs-sm); color: var(--ink-faint); }
.x-upload-list { display: flex; flex-direction: column; gap: 6px; margin: 0; padding: 0; list-style: none; }
.x-upload-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 40px;
  padding: 0 8px 0 12px;
  border-radius: var(--r-sm);
}
.x-upload-name { flex: 1; min-width: 0; font-size: var(--fs-body); color: var(--ink); }
.x-upload-size { flex: none; font-size: var(--fs-sm); color: var(--ink-faint); }
.x-upload-bar {
  position: absolute;
  left: 12px;
  right: 12px;
  bottom: 4px;
  height: 2px;
  border-radius: 999px;
  background: var(--line-strong);
  overflow: hidden;
}
.x-upload-fill { display: block; height: 100%; border-radius: 999px; background: var(--blue); transition: width .22s var(--ease-glide); }
</style>
