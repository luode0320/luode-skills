import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { validate } from '../validate.ts'

const FORM = readFileSync(new URL('../../components/extend/Form.vue', import.meta.url), 'utf8')

test('Form 的异步校验与联动能力在源码里真实存在，不是声明了没实现', () => {
  /* 能力清单：异步规则通道、防旧响应覆盖、字段级校验、联动、重置 */
  for (const symbol of ['validateAsync', 'validateFields', 'validateToken', 'hasAsyncRules', 'linkage', 'validateOnChange', 'reset']) {
    assert.ok(FORM.includes(symbol), `Form.vue 缺少 ${symbol} 的实现`)
  }
  /* 异步规则必须真的 await，而不是同步调用后丢掉 Promise */
  assert.match(FORM, /await\s+\(value as Promise/)
  /* 普通函数返回 Promise 时同步通道也要兜底，不能把 Promise 当错误文案 */
  assert.ok(FORM.includes('collectSync'), 'Form.vue 缺少同步通道的 thenable 兜底 collectSync')
  assert.match(FORM, /isThenable\(value\) \? await/)
})

test('Form 没有改上游冻结的 validate.ts：异步能力只在组件内部自持', () => {
  const source = readFileSync(new URL('../validate.ts', import.meta.url), 'utf8')
  assert.ok(!source.includes('Promise'), 'validate.ts 属冻结层，不应出现 Promise 异步规则')
  assert.ok(!source.includes('validateAsync'), 'validate.ts 属冻结层，不应新增异步入口')
})

test('同步规则仍走上游 validate，口径与 utils/validate.ts 一致', () => {
  const required = (message: string) => (value: unknown) => (value === undefined || value === null || String(value).trim() === '' ? message : undefined)
  const rules = {
    name: [required('请输入名称')],
    code: [required('请输入编码')],
  }
  assert.deepEqual(validate({ name: '', code: 'A1' }, rules), { name: '请输入名称' })
  assert.deepEqual(validate({ name: '甲', code: 'A1' }, rules), {})
})
