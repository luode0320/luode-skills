import test from 'node:test'
import assert from 'node:assert/strict'
import { EMPTY_SORT, compareSortValue, nextSort, sortRows, sortValue, visibleWindow } from '../tableSort.ts'

test('nextSort 同列按 升序 → 降序 → 取消 三段循环', () => {
  const asc = nextSort(EMPTY_SORT, 'age')
  assert.deepEqual(asc, { key: 'age', order: 'asc' })
  const desc = nextSort(asc, 'age')
  assert.deepEqual(desc, { key: 'age', order: 'desc' })
  const cleared = nextSort(desc, 'age')
  assert.deepEqual(cleared, EMPTY_SORT)
  assert.deepEqual(nextSort(cleared, 'age'), { key: 'age', order: 'asc' })
})

test('nextSort 换列时从升序重新开始，不继承上一列的方向', () => {
  const desc = { key: 'age', order: 'desc' } as const
  assert.deepEqual(nextSort(desc, 'name'), { key: 'name', order: 'asc' })
})

test('sortValue 优先用列的取值器，缺省回落到 row[key]', () => {
  const row = { name: '甲', score: 90 }
  assert.equal(sortValue(row, 'name'), '甲')
  assert.equal(sortValue(row, 'score'), 90)
  assert.equal(sortValue(row, 'score', r => (r.score as number) * 2), 180)
  assert.equal(sortValue({}, 'missing'), undefined)
})

test('compareSortValue 两边都是有限数字时走数值比较，其余走字符串', () => {
  assert.ok(compareSortValue(2, 10) < 0)
  assert.ok(compareSortValue(10, 2) > 0)
  assert.equal(compareSortValue(3, 3), 0)
  /* 数字与字符串混排不按减法，避免 "10" 与 2 得到 NaN 后排序失序 */
  assert.ok(Number.isFinite(compareSortValue('10', 2)))
  assert.equal(compareSortValue(null, undefined), 0)
  assert.equal(compareSortValue(null, ''), 0)
})

test('sortRows 不改原数组，按状态返回新副本', () => {
  const rows = [
    { id: 1, name: '丙', score: 2 },
    { id: 2, name: '甲', score: 10 },
    { id: 3, name: '乙', score: 5 },
  ]
  const snapshot = rows.map(r => r.id)

  const byScoreAsc = sortRows(rows, { key: 'score', order: 'asc' })
  assert.deepEqual(byScoreAsc.map(r => r.id), [1, 3, 2])
  const byScoreDesc = sortRows(rows, { key: 'score', order: 'desc' })
  assert.deepEqual(byScoreDesc.map(r => r.id), [2, 3, 1])

  /* 未排序时返回副本而非同一引用 */
  const idle = sortRows(rows, EMPTY_SORT)
  assert.notEqual(idle, rows)
  assert.deepEqual(idle, rows)
  /* 原数组顺序与内容未被污染 */
  assert.deepEqual(rows.map(r => r.id), snapshot)
})

test('sortRows 支持列取值器，排序依据可派生字段', () => {
  const rows = [
    { id: 1, status: 1 },
    { id: 2, status: 0 },
    { id: 3, status: 1 },
  ]
  const getterOf = (key: string) => (key === 'status' ? (row: Record<string, unknown>) => (row.status === 1 ? 0 : 1) : undefined)
  assert.deepEqual(sortRows(rows, { key: 'status', order: 'asc' }, getterOf).map(r => r.id), [1, 3, 2])
})

test('visibleWindow 按滚动位置截出半开区间，且不越界', () => {
  assert.deepEqual(visibleWindow(0, 0, 480, 48), { start: 0, end: 0 })
  /* 未滚动：只渲染可视行数加两侧 overscan */
  const top = visibleWindow(1000, 0, 480, 48, 6)
  assert.equal(top.start, 0)
  assert.equal(top.end, 10 + 12)
  /* 滚动到中部：窗口随 scrollTop 下移，且 end 不超过总行数 */
  const mid = visibleWindow(1000, 4800, 480, 48, 6)
  assert.ok(mid.start > 0)
  assert.ok(mid.end <= 1000)
  assert.ok(mid.end > mid.start)
  /* 滚到底：窗口收在末尾，不越界 */
  const bottom = visibleWindow(1000, 48000, 480, 48, 6)
  assert.equal(bottom.end, 1000)
  assert.ok(bottom.start < bottom.end)
  /* 非法参数不抛错，退回全量渲染 */
  assert.deepEqual(visibleWindow(5, 0, 480, 0), { start: 0, end: 5 })
  assert.deepEqual(visibleWindow(5, 0, 0, 48), { start: 0, end: 5 })
})
