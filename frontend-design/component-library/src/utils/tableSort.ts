/* 表格排序：DataTable 的排序状态机，抽成纯函数以便在无 DOM 的 node 环境下直接验证。
   三段状态循环：未排序 → 升序 → 降序 → 未排序；换列时从升序重新开始。
   排序本身不比较对象引用，按「同类型数值走数值比较，其余走本地化字符串」两路，
   与页面里中文列名/数字混排的既有排序口径一致。 */

export type SortOrder = 'asc' | 'desc' | null

export interface SortState {
  key: string
  order: SortOrder
}

/** 初始状态：未排序。 */
export const EMPTY_SORT: SortState = { key: '', order: null }

/**
 * 点表头后的下一个排序状态。
 * @param current 当前状态
 * @param key 被点击的列键
 * @returns 下一个状态：换列 → 升序；同列 → 升序→降序→取消
 */
export function nextSort(current: SortState, key: string): SortState {
  if (current.key !== key) return { key, order: 'asc' }
  if (current.order === 'asc') return { key, order: 'desc' }
  if (current.order === 'desc') return EMPTY_SORT
  return { key, order: 'asc' }
}

/**
 * 取一行的排序值：优先列自带取值器，否则按 key 取。
 * @param row 数据行
 * @param key 列键
 * @param getter 可选取值器
 * @returns 排序值
 */
export function sortValue(row: Record<string, unknown>, key: string, getter?: (row: Record<string, unknown>) => unknown): unknown {
  return getter ? getter(row) : row[key]
}

/**
 * 比较两个排序值：两边都能转成有限数字时走减法，否则按中文排序规则比较字符串。
 * @param a 左值
 * @param b 右值
 * @returns 负数表示 a 在前，正数表示 b 在前
 */
export function compareSortValue(a: unknown, b: unknown): number {
  if (typeof a === 'number' && typeof b === 'number' && Number.isFinite(a) && Number.isFinite(b)) return a - b
  const na = a === null || a === undefined ? '' : String(a)
  const nb = b === null || b === undefined ? '' : String(b)
  return na.localeCompare(nb, 'zh-Hans-CN')
}

/**
 * 排序一份数据：不改原数组，返回新副本。
 * @param rows 原始行
 * @param state 排序状态
 * @param getterOf 取列取值器的函数（列未定义 sortable 时由调用方保证不下发状态）
 * @returns 排序后的新数组；未排序时返回原数组副本
 */
export function sortRows<T extends Record<string, unknown>>(
  rows: T[],
  state: SortState,
  getterOf?: (key: string) => ((row: Record<string, unknown>) => unknown) | undefined,
): T[] {
  if (!state.key || !state.order) return rows.slice()
  const getter = getterOf?.(state.key)
  const dir = state.order === 'asc' ? 1 : -1
  return rows.slice().sort((a, b) => dir * compareSortValue(
    sortValue(a, state.key, getter),
    sortValue(b, state.key, getter),
  ))
}

/**
 * 虚拟滚动窗口：从滚动位置算出应渲染的起止下标。
 * @param total 总行数
 * @param scrollTop 当前滚动位置（px）
 * @param viewportHeight 可视高度（px）
 * @param rowHeight 行高（px）
 * @param overscan 上下额外渲染的行数
 * @returns {start, end} 半开区间，end 不超过 total
 */
export function visibleWindow(
  total: number,
  scrollTop: number,
  viewportHeight: number,
  rowHeight: number,
  overscan = 6,
): { start: number; end: number } {
  if (total <= 0 || rowHeight <= 0 || viewportHeight <= 0) return { start: 0, end: Math.max(0, total) }
  const leading = (viewportHeight * 0.2)
  const start = Math.max(0, Math.floor((scrollTop - leading) / rowHeight) - overscan)
  const count = Math.ceil(viewportHeight / rowHeight) + overscan * 2
  const end = Math.min(total, start + Math.max(count, 1))
  return { start, end }
}
