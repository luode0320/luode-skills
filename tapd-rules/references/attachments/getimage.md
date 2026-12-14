# GetImage

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/files/get_image` — 获取单个图片下载链接。每次只能请求一张图片的下载链接，下载链接默认有效时间300秒。文件名后缀仅限 png、gif、jpg、jpeg、bmp。
- 参数：`workspace_id`*、`image_path`*、`filename`、`type`、`value`、`download_url`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
