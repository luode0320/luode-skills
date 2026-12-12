# 环境配置与公共脚本

平台 Web UI 背后的**环境、公共脚本、接口调试**三条链路，公开 v1 OpenAPI 均不覆盖。本文记录实测可用的落点、端点与硬坑，用于「一次配置、全项目接口生效」这类改造（典型是统一鉴权签名）。

## 1. 环境级前置脚本：三种作用域

环境的 `config` 字段是**JSON 字符串**，不是对象，取值后要二次解析。前置脚本挂在 `preProcessorConfig.apiProcessorConfig` 下，按执行时机分三种作用域：

| 键 | UI 文案 | 语义 |
| --- | --- | --- |
| `planProcessorConfig` | 计划 | 整个测试计划跑一次 |
| `scenarioProcessorConfig` | 场景 | 每个场景跑一次 |
| `requestProcessorConfig` | 请求 | **每一个 API 步骤执行前均执行一次** |

要让**所有接口**共用一个签名脚本，落点是 **`requestProcessorConfig`**，不是接口级前置，也不是场景级。

落库结构（`GET /project/environment/get/{环境id}` 回读，`config` 解析后）：

```json
"preProcessorConfig": {
  "apiProcessorConfig": {
    "planProcessorConfig":     { "processors": [] },
    "scenarioProcessorConfig": { "processors": [] },
    "requestProcessorConfig":  { "processors": [ {
      "processorType": "ENV_REQUEST_SCRIPT",
      "enable": true,
      "scriptLanguage": "BEANSHELL_JSR233",
      "enableCommonScript": true,
      "commonScriptInfo": { "id": "<公共脚本id>", "name": "<脚本名>", "script": "<引用时的脚本快照>" }
    } ] }
  }
}
```

### 快照语义（最容易踩）

`commonScriptInfo.script` 存的是**引用那一刻的脚本快照**，不是活引用。改了公共脚本本体，环境不会跟着变，必须回到环境页重新选一次脚本并「应用」，快照才会刷新。实测逐次回读确认过 2116 → 2345 → 2408 → 2802 → 3127 字符的刷新过程。

判断快照是否最新：比对 `GET /project/custom/func/detail/{id}` 的脚本长度与 `commonScriptInfo.script` 的长度，不一致就是过期，需要重新应用。

### UI 操作路径与坐标陷阱

环境管理 → 选环境 → **前置** → 二级页签选 **请求**（不是「场景」）→ 前置操作 → **脚本操作** → 引用公共脚本 → 选脚本 → 应用 → 抽屉「保存」→ 环境「保存」。

- 「前置操作」下拉菜单不进入 snapshot，要按坐标点。
- 公共脚本选择弹窗里必须点**行首 radio**，点行文本不会选中，「应用」按钮保持 disabled。
- 点「应用」后弹窗常不自动关闭，会盖住环境页「保存」（报 `is covered by <div.arco-drawer-footer>`），先点抽屉 footer 的「保存」再点环境页「保存」。

## 2. 公共脚本 CRUD 真实路径

```text
POST /project/custom/func/page            body {projectId, current, pageSize}
GET  /project/custom/func/detail/{id}
POST /project/custom/func/add
POST /project/custom/func/update
POST /project/custom/func/status
POST /project/custom/func/history/page
POST /project/custom/func/delete/{id}
POST /api/test/custom/func/run
```

`/api/custom-function/page`、`/api/test/common-script/page`（405）、`/project/environment/scripts/{projectId}`（恒 `{"data":[]}`）都是死路，不要反复试。

## 3. 页面内调用前端内部 API

v1 OpenAPI 只暴露 19 个操作，环境与公共脚本一律走 Web UI 的内部接口。在已登录的页面上下文里用下面的函数发请求，**必须同时带两个头**——缺任一个，网关会 fallback 到前端 SPA 的 `index.html`，表面 HTTP 200、`content-type: text/html`，看起来像成功其实是空壳。

```javascript
window.__msApi = function(path, opts) {
  opts = opts || {};
  const sid = localStorage.getItem('sessionId') || '';
  const csrf = localStorage.getItem('csrfToken') || '';
  const h = Object.assign({
    'Content-Type': 'application/json',
    'X-AUTH-TOKEN': sid,
    'CSRF-TOKEN': csrf,
    'Accept': 'application/json'
  }, opts.headers || {});
  return fetch(path, { method: opts.method || 'GET', credentials: 'include', headers: h, body: opts.body })
    .then(r => r.text().then(t => ({ status: r.status, ct: (r.headers.get('content-type') || '').slice(0, 40), body: t })));
};
```

页面 reload 后函数丢失，需重新注入。调用前先判 `ct` 是不是 JSON，再解析 `body`。

## 4. 接口调试执行

- `POST /api/definition/debug` 转到 task-runner，要求 `taskItem.id` 由主服务侧填充；外部构造请求会报 `taskItem.id must not be blank`。
- 执行结果走 WebSocket 实时推送（`runMode: BACKEND_DEBUG`、`realTime: true`），`/api/report/get/{reportId}`、`/api/report/detail/{reportId}` 都不存在（返回 `No static resource`）。
- 因此**执行只能走 UI**。要拿到前端真实提交的 payload，劫持 `XMLHttpRequest`（axios 走 XHR，不是 fetch）：

```javascript
const oOpen = XMLHttpRequest.prototype.open, oSend = XMLHttpRequest.prototype.send;
XMLHttpRequest.prototype.open = function(m, u) { this.__u = u; return oOpen.apply(this, arguments); };
XMLHttpRequest.prototype.send = function(b) {
  if (this.__u && String(this.__u).indexOf('/api/definition/debug') >= 0 && b) window.__lastDebug = b;
  return oSend.apply(this, arguments);
};
```

payload 里含 `id` / `reportId` / `environmentId` / `path` / `method` / `request`（完整 headers 与 body）。**执行用的是这份前端 payload，不是服务端最新定义**——改了定义没在 UI 里重载，执行仍按旧值发。

### 结果区读取

- 「响应体 / 响应头 / 实际请求 / 控制台 / 提取 / 断言」六个页签，**每次切页签结果区会重置**，切走后内容就没了。
- 控制台日志（脚本 `INFO` 输出）保存在隐藏 `textarea` 的 `value` 里，用 `document.querySelectorAll('textarea')` 过滤 `[AUTH]` 之类的标识比切页签可靠。
- 响应体是 Monaco 虚拟渲染，`.view-lines` 常常只返回几个字符，抓不全；判定成败优先看状态徽标（成功/失败 + 状态码 + 耗时 + 字节数）。

## 5. BeanShell 与 JMeter 硬坑

| 现象 | 根因 | 修法 |
| --- | --- | --- |
| `Attempt to resolve method: length() on undefined variable or class name: uri` | BeanShell 把**值为 null 的变量当成未定义变量**，对它调任何方法都抛异常；`vars.get()` 取不到 key 时返回 null | 不保留可能为 null 的中转变量；先判方法返回值再 `String.valueOf(...)` 归一 |
| `Method remove( java.lang.String ) not found in class HeaderManager` | JMeter `HeaderManager` **没有** `remove(String)` | 遍历 `getHeaders()`，命中同名头用 `Header.setValue()` 覆盖，未命中再 `add()` |
| 覆盖逻辑「没生效」但无异常 | `getHeaders()` 迭代出的是 **`JMeterProperty` 包装**，不是 `Header` 本体，`instanceof Header` 恒假 | 先 `((JMeterProperty) rawProp).getObjectValue()` 拆包再判 `instanceof Header` |
| 想用 `clear()` 图省事 | `clear()` 会连带删掉 `Content-Type` 等必要头 | 禁止 `clear()`，只覆盖目标头 |

### 取 URI 与 body 的可靠写法

`sampler.getUrl().getPath()` 拿到的路径**通常含网关前缀**（如 `/api/swap/v1/...`），签名原文必须用这个完整路径，剥掉前缀会签名不匹配。body 用 `sampler.getArguments().getArgument(0).getValue()` 回落取值。

## 6. 重复 Authorization 头

接口定义里若带 `Authorization`（空值或过期硬编码签名），脚本再 `add()` 一个同名头，请求就会出现**两个 Authorization**，网关在进业务层前直接返回 400。

正确做法是脚本内**覆盖**同名头（见上表第三行），不要靠批量清理接口定义——115 个接口逐个改成本高、易误伤，且新导入的接口又会带回来。`gLang` / `g-app-key` 的空值头通常无害，可原样保留。

判定脚本是否真的覆盖成功：控制台打印 `覆盖条数=N`，`N=0` 表示走的是追加分支，`N>=1` 表示覆盖命中。验证时至少要跑三种定义状态——无该头、空值头、非空脏值——三组都拿到业务 200 才算收敛。

## 7. 平台既有缺陷（不要误判成自己写错）

- **接口列表间歇 `total:0`**：`POST /api/definition/page` 返回 `total` 为 0，模块树 `count` 全 0，UI 显示「暂无数据」，reload 有时恢复。此时无法从列表点开接口，只能靠已打开的调试页或直接按 id 调详情接口。
- **调试执行节点 DNS 间歇失败**：`java.net.UnknownHostException: <域名>: Try again`，请求根本没发出去，重试即可；长期方案是给执行节点配 DNS 或写 hosts。
