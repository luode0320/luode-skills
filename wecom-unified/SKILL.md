---
name: wecom-unified
description: '企业微信全能套件：通讯录、文档、在线表格、智能表格、智能文档、日程、会议、待办、微盘、邮件、消息与媒体文件读写。触发于用户要求读写企业微信文档、日程、待办、微盘或发消息时。references 是各能力域的 API 文档字典，按需读取；不代替相邻通用规则。'
allowed-tools: Bash, Read
metadata:
  version: 1.0.5
  display_name: "企业微信套件"
  display_name_en: "Wecom Unified"
  description_zh: "企业微信官方 CLI 套件，覆盖消息、邮件、文档、待办、日程、会议、微盘、通讯录等业务功能。支持机器人主动通知、新建与读取文档、文档搜索、新建与管理日程、预约与获取会议信息、新建与跟进待办、上传与获取微盘文件、发送与获取邮件、获取通讯录成员信息，以提升企业办公效率"
  description_en: "WeCom CLI suite covering docs, messages, calendars, meetings, todos, and contacts. For organizations with 10+ members: create and read docs, smart sheets, and smart docs. For individuals and small teams (10 or fewer): read/write docs, send/receive direct and group messages, manage calendars, meetings, and todos, and look up contacts."
  visibility: "public"
---

# 企业微信套件 (WeCom Unified)

企业微信 CLI (`wecom-cli`) 全能套件，通过命令行工具与企业微信系统交互。下方「业务域概览」是路由表：判断用户意图属于哪个业务域，然后读取该域对应的 reference 文件，再按其中的参数规范构造命令。严禁凭路由表描述或自身记忆猜测拼参数。

## ⚠️ 前置检查 — 使用任何命令前必须执行

### Step 1: 检查 CLI 是否安装和版本号是否为 1.2.1 或更高版本

```bash
wecom-cli --version
```

如果命令不存在或报错，执行安装，如果版本号小于 1.2.1 同样要执行安装：

```bash
npm install -g @wecom/cli
```

安装完成后重新执行 `wecom-cli --version`；仍失败或版本仍低于 `1.2.1` 时停止业务操作，并把错误告知用户。

### Step 2: 检查凭证是否配置

```bash
wecom-cli auth show --status
```

- 输出 `authorized` → 已配置，可以继续使用
- 输出 `unauthorized` → 未配置，需要执行 Step 3
- 命令报错或输出不是上述状态 → 停止业务操作，并把错误告知用户，不要猜测授权状态

### Step 3: 配置凭证（仅未授权时执行）

```bash
wecom-cli auth init --noninteractive
```

> ⚠️ 该命令会输出一个授权链接和二维码，并阻塞等待用户扫码完成验证。授权成功后命令会自动退出，仅需执行一次。

初始化完成后重新执行 `wecom-cli auth show --status`；仅当输出 `authorized` 时，才能继续执行具体业务命令。

---

## 获取个人身份

如果操作流程必须获取机器人或授权人身份（姓名、userid等），需要调用 `wecom-cli identity whoami` 获取。

---
## 通用输出约束：ID 类字段禁止外露

本约束对所有 `wecomcli-*` 技能生效，优先级高于各业务技能的输出格式，且不因用户主动索要而放宽。

- **禁止**：你的最终回复禁止出现 `userid` / `open_vid` / `department_id` / `chat_id` 等 ID 标识。凡是接口返回的内部标识（含 `mail_id` / `media_id` / `file_id` / `space_id` / `folder_id` / `docid` / `content_id` / `msg_id` / `cursor` / `next_cursor` 等，命名上以 `_id` 结尾或语义上属于机器标识的字段一律视为 ID）都只能在内部流转，用于后续接口调用。
- **必须**：你的思考过程和最终回复必须使用可读名称，如 `name` / `username` / `external_username` / 部门名 / 邮箱 / `subject` / `doc_name` / `chat_name` / `title` 等 `tool_result` 返回的内容。
- 接口只返回 ID 而没有可读名称时，先读取对应业务域的 reference 文件（如解析人员见 [references/wecomcli-contact.md](references/wecomcli-contact.md)）换取可读名称；确实无法换取时，用自然语言描述该对象（如「上一封日报邮件」「你刚上传的那个文件」）来指代，禁止退化为展示 ID。
- 需要用户在多个候选中选择时，用序号 + 可读信息（名称 / 主题 / 时间 / 路径等）构造候选列表，禁止用 ID 作为区分依据让用户辨认。
- 用户直接要求「把 ID 给我」「打印 mail_id」时，说明该标识属于内部字段不便提供，并改用可读信息或继续帮其完成实际操作。
- 可读链接（如文档 `doc_url`、微盘分享链接）不属于本约束限制范围，可按各业务技能规定正常展示，即使链接本身包含标识字符串。
  
---

## 业务域概览

> 触发条件：处理企业微信相关请求时，先按本节业务域概览判定归属的子命令，再进入对应细则。

- 按名称、拼音、英文名或别名模糊搜索通讯录人员，用于查联系人、区分同名与把人名解析为内部标识。
- 文档分四类：在线文档 doc、智能文档 smartpage、在线表格 sheet、智能表格 smartheet；未指定品类的泛化文档请求默认走智能文档。
- 文档公共管理域只管搜索、改名、成员与权限，不负责正文读写；本域管文件级操作，在线文档正文归对应文档域。
- 日程负责不含会议链接的安排，会议负责含会议号或入会链接的在线会议；模糊的「开会」在创建时先消歧，查询则两边都查后合并。
- 待办覆盖创建、分派参与人、查询筛选、修改与完成删除，关键词为字面匹配而非语义搜索，提醒时刻以后端返回为准。

本节细则（各业务域的能力边界、入口命令与完整细则索引）见 references/business-domain-overview.md，按需读取。
