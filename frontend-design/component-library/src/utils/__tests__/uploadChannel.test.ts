import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const UPLOAD = readFileSync(new URL('../../components/extend/Upload.vue', import.meta.url), 'utf8')

test('Upload 给了 action 时走真实 XHR，而不是只跑模拟进度', () => {
  for (const symbol of ['XMLHttpRequest', 'FormData', 'onprogress', 'withCredentials', 'fieldName', 'beforeUpload']) {
    assert.ok(UPLOAD.includes(symbol), `Upload.vue 缺少 ${symbol} 的真实上传实现`)
  }
  /* 进度必须由 xhr.upload.onprogress 回写，不能只靠定时器 */
  assert.match(UPLOAD, /upload\.onprogress\s*=/)
  /* 失败要落到 error 事件，调用方才能感知 */
  assert.match(UPLOAD, /emit\('error'/)
})

test('Upload 没给 action 时仍保留模拟进度通道，不破坏既有示例', () => {
  assert.match(UPLOAD, /props\.action/)
  assert.match(UPLOAD, /runProgress|setTimeout/)
})

test('Upload 的 beforeUpload 支持异步拦截（返回 Promise<boolean>）', () => {
  assert.match(UPLOAD, /beforeUpload\?:\s*\(file: File, list: UploadFile\[\]\) => boolean \| Promise<boolean>/)
  assert.match(UPLOAD, /await\s+props\.beforeUpload/)
})
