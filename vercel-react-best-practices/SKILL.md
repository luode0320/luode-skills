---
name: vercel-react-best-practices
description: 来自 Vercel Engineering 的 React / Next.js 性能优化指南。适用于编写、评审、重构 React/Next.js 代码时，确保采用高性能实现模式。触发场景包括 React 组件、Next.js 页面、数据获取、包体积优化与性能改进任务。只负责 React/Next.js 性能实现模式；视觉设计与样式实现归 frontend-design，组件拆分与 props/状态归属归 frontend-component-rules，a11y 与 UX 规范审查归 web-design-guidelines，Vue 生态归 vue-best-practices。
license: MIT
metadata:
  author: vercel
  version: "1.0.0"
---

# Vercel React 最佳实践

这是由 Vercel 维护的 React 与 Next.js 综合性能优化指南。  
包含 8 大类别、共 69 条规则，按影响力排序，可用于指导自动化重构与代码生成。

## 何时使用

以下场景建议应用本指南：
- 编写新的 React 组件或 Next.js 页面
- 实现数据获取逻辑（客户端或服务端）
- 评审性能相关问题
- 重构现有 React / Next.js 代码
- 优化包体积和加载时长

## 按优先级划分的规则类别

| 优先级 | 类别 | 影响等级 | 前缀 |
|----------|----------|--------|--------|
| 1 | 消除请求瀑布 | CRITICAL | `async-` |
| 2 | 包体积优化 | CRITICAL | `bundle-` |
| 3 | 服务端性能 | HIGH | `server-` |
| 4 | 客户端数据获取 | MEDIUM-HIGH | `client-` |
| 5 | 重渲染优化 | MEDIUM | `rerender-` |
| 6 | 渲染性能 | MEDIUM | `rendering-` |
| 7 | JavaScript 性能 | LOW-MEDIUM | `js-` |
| 8 | 高级模式 | LOW | `advanced-` |

## 快速索引

> 触发条件：写或审 React 与 Next.js 代码时，按本索引定位对应规则条目，按需展开细则。

- 八组规则按优先级排列：请求瀑布与包体积为 CRITICAL，服务端性能为 HIGH，客户端数据获取为 MEDIUM-HIGH，重渲染与渲染性能为 MEDIUM。
- 异步类规则关注 await 延后与并行化，服务端规则关注鉴权、单请求去重与最小化传给客户端的数据。
- 重渲染类规则聚焦状态订阅粒度、memo 化、派生状态在 render 阶段计算与交互逻辑放事件处理器。
- JavaScript 性能类规则聚焦批量 DOM 改写、Map 与 Set 查找、合并遍历与尽早 return。
- 每条规则都有独立标识名，定位到条目后再去对应细则文件展开全文。

本节细则（八组共 69 条规则标识与一句话说明）见 references/quick-index.md，按需读取。

## 使用方式

需要查看详细解释和代码示例时，直接阅读对应规则文件：

```
rules/async-parallel.md
rules/bundle-barrel-imports.md
```

每条规则文件通常包含：
- 规则价值的简要说明
- 错误示例与原因
- 正确示例与原因
- 补充背景与参考资料

## 完整汇总文档

所有规则展开版请查看：规则文件（默认：`AGENTS.md`，Claude：`CLAUDE.md`）
