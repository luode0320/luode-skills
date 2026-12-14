# SearchWiki

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：`https://www.tapd.cn/31372104/markdown_wikis/show/#1131372104001000001
-` — TAPD API 不支持 Wiki 全文搜索，通过 `scripts/search_wiki.py` 实现本地搜索。
- 参数：`name`、`url`、`modified`、`modifier`、`snippets`
- 主题：1. 同步 Wiki（首次使用或需要更新时） / 2. 搜索 Wiki / 3. 进一步搜索（可选） / 返回示例 / 1. 生产环境部署指南 / 返回字段说明
