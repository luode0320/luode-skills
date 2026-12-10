import { ref, type Ref } from 'vue'
import { systemApi } from '@/api'

/* 字典缓存：同一字典类型只请求一次，DictSelect / DictTag 共用。 */
export interface DictOption {
  label: string
  value: string
  tone?: string
  isDefault?: boolean
}

const cache = new Map<string, Ref<DictOption[]>>()
const inflight = new Map<string, Promise<void>>()
/* 加载态通道：与 options 共用同一份缓存与请求，供下拉显示取数骨架，不另发请求 */
const pending = new Map<string, Ref<boolean>>()

function pendingOf(type: string): Ref<boolean> {
  let entry = pending.get(type)
  if (!entry) {
    entry = ref(false)
    pending.set(type, entry)
  }
  return entry
}

/** 只读取数状态：同一字典类型的首轮请求进行中时为 true */
export function useDictLoading(type: string): Ref<boolean> {
  return pendingOf(type)
}

export function useDict(type: string): Ref<DictOption[]> {
  let entry = cache.get(type)
  if (!entry) {
    entry = ref<DictOption[]>([])
    cache.set(type, entry)
  }
  if (!inflight.has(type)) {
    const target = entry
    const state = pendingOf(type)
    /* 已有缓存时不显示骨架，避免刷新时面板闪烁 */
    state.value = target.value.length === 0
    const task = systemApi.dictData.options(type)
      .then(rows => {
        if (cache.get(type) !== target) return
        target.value = rows
          .filter(row => Number(row.status) === 1)
          .map(row => ({
            label: String(row.label),
            value: String(row.value),
            tone: row.tone ? String(row.tone) : undefined,
            isDefault: Boolean(row.def),
          }))
      })
      .catch(() => {
        if (cache.get(type) === target) {
          inflight.delete(type)
          state.value = false
        }
      })
      .finally(() => {
        if (cache.get(type) === target) state.value = false
      })
    inflight.set(type, task)
  }
  return entry
}

export function clearDictCache() {
  cache.forEach(entry => { entry.value = [] })
  cache.clear()
  inflight.clear()
  pending.forEach(entry => { entry.value = false })
  pending.clear()
}

/** 字典数据被修改后调用，下次读取时重新拉取 */
export function invalidateDict(type?: string) {
  if (type) {
    inflight.delete(type)
    if (cache.has(type)) useDict(type)
    return
  }
  inflight.clear()
  cache.forEach((_, key) => useDict(key))
}
