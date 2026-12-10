---
name: apikey
description: 把用户给出的 API Key / Token / 密码落库到知识库 60-Secrets 并登记索引,或按服务名检索取出凭据供当前任务使用;全程不回显明文。触发:"apikey: <值>"、"apikey <服务> <值>"、"存一下这个 key/token/密钥"、"这个密钥存知识库"、"以后要用这个 key"、"apikey 查 <服务>"、"<服务> 的 key 在哪"、"用一下 <服务> 的凭据"。不适用于非凭据类配置项、需要加密存储或批量迁移密码库、纯技术问答。
descriptions:
  zh-Hans: "密钥落库与检索:写入知识库 60-Secrets,按服务名取用,不回显明文。"
displayNames:
  zh-Hans: "密钥存取"
---

# 密钥存取

知识库 `60-Secrets/` 是唯一凭据真源。本 skill 只做「把用户一句话翻译成合规的落库或检索动作」,不新建第二套存储,也不改 `knowledge-flow` 的读取路由条款。

## 定位

- 存储:知识库固定根 `60-Secrets/`,命名与纪律以该目录 `_README.md` 为准。
- 索引:`60-Secrets/_SECRETS_INDEX.md` 是唯一分类真相源,任何写入必须登记。
- 校验:`knowledge-flow/scripts/check_secrets.py` 是唯一机器闸门,不 PASS 不算完成。

## 写入流程

用户给出 `apikey: <值>` 或要求保存密钥时按序执行。

1. 取值。取 `apikey:` 之后到行尾的完整字符串,不截断、不 trim 内部空白、不改大小写。原值只进目标文件,不进回复、笔记、日志。
2. 判三段。`type` 默认 `apitoken`;`service` 取用户说明,缺失时按密钥前缀或上下文推断,推断不出只问服务名一个问题;第三段默认 `main`。禁止用中文作文件名段。
2.1 判作用域。密钥若绑定特定项目、账户或空间(如 MeterSphere 密钥绑定单个项目),在凭据文件注释里写清绑定对象与 ID,并在索引「用途」列写明作用域和「仅对该项目有效」。绑定关系只作记录,不伪装成配置变量;运行时仍按接口现查,避免密钥换绑后沿用旧 ID。
3. 查重。先读 `_SECRETS_INDEX.md`,同 `service` 已登记则走更新:改文件值,同步改文件内 `updated` 与索引「最近更新」列,不新建重复文件。
4. 选形态。扁平变量给 `os.environ` 类消费方用 `.env`;需要 `id`/`purpose`/`source_of_truth` 溯源用 `.yaml`。默认 `.env`。
5. 写文件。UTF-8,首两行固定为 `# 60-Secrets/<文件名>` 与 `# 纪律:含明文凭据,禁止复制进笔记、git、聊天窗口`,之后才是变量行或 `credential:` 段。`.env` 不写 `id`;`.yaml` 的 `id` 必须等于文件名去扩展名。未知配套变量只写注释留口,不写占位值。
6. 登记索引。在索引表末尾追加一行,列序与既有行一致;第三段 `main` 对应「环境」列写 `prod`。
7. 校验并回报。跑 `python C:\Users\Luode\.minimax\skills\knowledge-flow\scripts\check_secrets.py`,必须输出 `SECRETS: PASS`。回复只给服务、文件名、索引编号、值长度与 SHA-256 前 8 位指纹;用户若在对话里贴过明文,追加一句建议轮换。

## 读取流程

用户要某个服务的凭据时按序执行。

1. 读 `_SECRETS_INDEX.md`,按「类型 / 服务 / 使用项目」定位文件名。禁止在全库 `rg` 搜密码。
2. 读 `60-Secrets/<文件名>` 取原值,直接交给当前任务的变量或环境准备步骤。
3. 回复、笔记、日志里指代时一律写 `<见 60-Secrets/<文件名>>`。
4. 索引无记录时明确告知缺失,请用户提供或授权录入;不猜、不伪造、不拿相近服务顶替。

## 命名与类型

命名与类型取值以知识库 `60-Secrets/_README.md` 与 `_TEMPLATE.yaml` 为准,本节只固定索引口径。

| 类型 | 承载内容 | 典型服务 |
| --- | --- | --- |
| `account` | 网站 / 平台账号密码 | github、tapd、dockerhub |
| `database` | 数据库连接凭据 | mysql、postgres |
| `middleware` | 中间件连接凭据 | redis、rabbitmq、kafka |
| `server` | 服务器连接凭据 | ssh、跳板机、面板 |
| `apitoken` | API Token / AccessKey | openai、metersphere、tapd |
| `cert` | 证书与私钥引用 | tls、客户端证书 |
| `other` | 无法归入以上六类 | — |

文件名固定 `<类型>--<服务>--<环境或标识>.<yaml|env>`,分隔符双短横线,全小写,禁止子目录。

## 禁令

1. 禁止回显:任何回复、笔记、日志、提交信息、截图不出现凭据值。
2. 禁止二次落地:不把 `60-Secrets/` 的值复制进项目 `.env`、脚本、config,一律路径引用。
3. 禁止进活动区:`20-Knowledge/`、`30-MOCs/`、`50-Sources/`、`90-Archive/`、`_index.json` 不得出现凭据值。
4. 禁止进 git:凭据文件不提交任何仓库。
5. 禁止在 `60-Secrets/` 内建子目录。

## 失败处理

| 情形 | 处理 |
| --- | --- |
| 知识库目录不可读 | 判阻断并告知用户,不在本地另存副本 |
| 服务名无法判定 | 只问服务名一个问题,不猜写文件名 |
| 同名凭据已登记 | 走更新分支,改值并同步 `updated` 与索引「最近更新」 |
| 校验 FAIL | 先修文件与索引再回报,不得带 FAIL 宣称完成 |
| 活动区出现凭据值 | 判泄漏,立即移除并在回复说明 |
| 同值不同服务 | 按新服务新建文件,notes 里注明与其他条目同值 |

## Windows 平台注意

只用标准文件工具(PowerShell 侧为 `Get-Content` / `Set-Content`),不依赖 bash 专有命令。校验脚本一律写 `python <路径>`,不要用 `python3`。
