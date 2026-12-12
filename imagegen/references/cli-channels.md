# CLI fallback 通道（AI Hive GPT Image 2）与并发批量通道

> 本文件从 imagegen/SKILL.md 下沉；合并原「CLI fallback 通道」与「并发批量通道」两节，标题层级整体上移一级，内容逐字保留。

## CLI fallback 通道（AI Hive GPT Image 2）

> 本通道吸收自独立 gpt-image-2 skill（AI Hive OpenAPI 裸接口），迁移后由本 skill 统一承接；入口 `scripts/imagegen.py`。

**能力**：图片生成与编辑，固定模型 `public_model_gpt_image_2`；支持文生图、参考图生成（`--image`）、批量（`--batch`）、模型参数透传（`--param key=value`）。

## 并发批量通道（OpenAI 兼容端点，默认多图路径）

入口 `scripts/image_gen.py`，子命令 `generate-batch`。多张**不同**图默认走这里。

**JSONL 输入**（每行一个 job，可省略 `fields`）：

```jsonl
{"prompt": "红色陶瓷马克杯，纯白背景", "out": "mug.png"}
{"prompt": "黄色橡皮鸭，纯白背景", "out": "duck.png"}
```

**命令**：

```bash
python3 "$SKILL_PATH/scripts/image_gen.py" generate-batch \
  --input jobs.jsonl --out-dir images/20261019120000 \
  --concurrency 5 --max-attempts 3 \
  --size 1024x1024 --quality medium --output-format png
```

**关键参数**：

| 参数 | 默认 | 说明 |
|---|---|---|
| `--concurrency` | 5 | 并发上限 1–25；`1` 即串行基线 |
| `--max-attempts` | 3 | 单 job 限流/瞬态错误的最大尝试次数，失败自动切 Key + 指数退避 |
| `--fail-fast` | 关闭 | 默认单 job 失败不影响其它 job；开启后首个失败即中止全部 |
| `--out-dir` | 必填 | 批量模式强制要求，产物按 `序号-slug.png` 命名 |
| `--size` / `--quality` / `--output-format` | `auto` / `medium` / `png` | 作用于全部 job，也可在单行 job 内覆盖 |

**已验证事实（2026-10-19，本机单 Key，`api.luode.vip`）**：

| 场景 | 结果 |
|---|---|
| 3 张串行（`--concurrency 1`） | 29.2s + 23.8s + 25.3s = 78.3s |
| 3 张并发（`--concurrency 3`） | 33.1s，无 429 |
| 5 张并发（`--concurrency 5`） | 36.5s，无 429 |

单 Key 下并发同样有效，只是共享同一条限流额度；配多 Key 时 `ApiKeyPool` 轮询进一步分摊。串行只作为限流兜底，不再是默认。

**子命令速查（AI Hive 通道）**：

| 子命令 | 功能 | 关键参数 |
|---|---|---|
| `generate` | 生成或编辑图片（固定模型） | `--prompt`(必填)、`--image`(可多张)、`--batch`(默认1)、`--param key=value`、`--routing COST_FIRST/SPEED_FIRST/SUCCESS_FIRST`、`--output-dir`、`--no-download` |
| `task` | 查询生成任务 | `--task-id` |
| `upload` | 上传图片拿 mediaId | `--file` |
| `init` | 交互式配置 API Key | `--skill-name` |

**示例**：

```bash
python3 "$SKILL_PATH/scripts/imagegen.py" generate \
  --prompt "高级商业摄影风格的产品主视觉，主体清晰，材质真实，留出标题空间"
# 参考图 / 批量 / 仅提交不下载
python3 "$SKILL_PATH/scripts/imagegen.py" generate --prompt "..." --image ref1.png ref2.png --batch 4 --no-download
python3 "$SKILL_PATH/scripts/imagegen.py" task --task-id <taskId>
```

**参数与行为**：`--routing` 默认 `COST_FIRST`（实时读取价格）；输出默认 `~/Downloads/AiHive/`（可用 `--output-dir` 改）；模型支持的具体格式/尺寸/参数以脚本运行时查询的实时 `imageConfig` 为准；提交后只查询原任务 `taskId`，避免重复提交扣费。详细参考 `references/cli.md`。
