import test from 'node:test'
import assert from 'node:assert/strict'
import { isDateDisabled, toIsoDate } from '../dateGuard.ts'

const day = (y: number, m: number, d: number) => new Date(y, m - 1, d)

test('toIsoDate 按本地年月日补零输出 YYYY-MM-DD', () => {
  assert.equal(toIsoDate(day(2026, 3, 5)), '2026-03-05')
  assert.equal(toIsoDate(day(2026, 12, 31)), '2026-12-31')
  assert.equal(toIsoDate(day(2026, 1, 1)), '2026-01-01')
})

test('minDate / maxDate 是闭区间：边界日可选，区间外禁用', () => {
  const options = { minDate: '2026-03-01', maxDate: '2026-03-31' }
  assert.equal(isDateDisabled(day(2026, 3, 1), options), false)
  assert.equal(isDateDisabled(day(2026, 3, 31), options), false)
  assert.equal(isDateDisabled(day(2026, 2, 28), options), true)
  assert.equal(isDateDisabled(day(2026, 4, 1), options), true)
})

test('只给一侧边界时另一侧不设限', () => {
  assert.equal(isDateDisabled(day(2020, 1, 1), { minDate: '2026-03-01' }), true)
  assert.equal(isDateDisabled(day(2030, 1, 1), { minDate: '2026-03-01' }), false)
  assert.equal(isDateDisabled(day(2030, 1, 1), { maxDate: '2026-03-31' }), true)
  assert.equal(isDateDisabled(day(2020, 1, 1), { maxDate: '2026-03-31' }), false)
})

test('disabledDate 与边界是或的关系，任一命中即禁用', () => {
  const weekend = (date: Date) => date.getDay() === 0 || date.getDay() === 6
  const options = { minDate: '2026-03-02', maxDate: '2026-03-08', disabledDate: weekend }
  /* 3 月 2 日是周一、在区间内：可选 */
  assert.equal(isDateDisabled(day(2026, 3, 2), options), false)
  /* 3 月 7 日是周六、在区间内：被谓词禁用 */
  assert.equal(isDateDisabled(day(2026, 3, 7), options), true)
  /* 3 月 1 日在区间外、且是周日：仍禁用 */
  assert.equal(isDateDisabled(day(2026, 3, 1), options), true)
})

test('无任何约束时所有日期可选，空对象不抛错', () => {
  assert.equal(isDateDisabled(day(2026, 6, 15), {}), false)
  assert.equal(isDateDisabled(day(2026, 6, 15)), false)
})
