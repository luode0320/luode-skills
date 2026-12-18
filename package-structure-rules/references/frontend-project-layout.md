# 前端项目位置规则

前端独立项目根的业务资产必须保留在自身 `config/`、`data/`、`src/`、`scripts/`、`deploy/` 中（根目录仅保留 `项目设计.md` 这一份总架构与目录树文档，历史 `doc/` 只读保留），不能提升至同仓工作区根；项目根必须直接保存并提交 `Dockerfile`。

- `src/app/` 负责启动和全局装配；`src/modules/<domain>/` 负责业务域；跨域复用的组件进入 `src/components/`。
- `src/api/` 是项目级传输基建，域内 API 调用进入 `src/modules/<domain>/api/`。
- `src/common/` 放项目级结构；业务域模型进入 `src/modules/<domain>/model/`。
- React 仅创建 `hooks/`，Vue 仅创建 `composables/`；`pages/` 与 `views/` 只选一套。
- `public/` 放原样公开文件，`src/assets/` 放参与打包的资源，两者不得重复同一资产。

- src/ 与 src/modules/<domain>/ 同样按「统一规范 + 受控扩展」处理：未在目录树中列出的目录允许存在，新增须用户确认，且不得代替规范目录职责。public/ 与 src/assets/ 不重复、hooks//composables/ 二选一、pages//iews/ 二选一等既有红线不变。
