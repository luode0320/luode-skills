# 外部组件根契约（--component-root）

十一个静态检查入口不再锚定自带 `component-library/`，统一支持 `--component-root <路径>` 指向外部组件库。

## 适用入口

`frontend-design/scripts/` 下十一个无参自治的静态检查入口全部支持该参数：

| 入口 | 判据范围 |
| --- | --- |
| `check_a11y_wiring.py` | 组件事件声明与可点击元素键盘可达性 |
| `check_component_contracts.py` | props / emit 死契约 |
| `check_demo_style.py` | 示例层内联裸色块 |
| `check_form_vocabulary.py` | 表单词汇齐备与冻结层零泄漏 |
| `check_merged_claims.py` | merged 声明的覆盖方式是否成立 |
| `check_motion_language.py` | 默认缓动与覆盖块接住情况 |
| `check_overlay_motion.py` | 浮层入场是否走统一入口 |
| `check_state_wiring.py` | loading 可见性与字号令牌化 |
| `check_arco_parity.py` | Arco 品类粒度覆盖 |
| `check_arco_component_parity.py` | Arco 组件粒度覆盖 |
| `check_contrast.py` | 字色与色板对比度 |

## 参数语义

- 缺省不传该参数时回落到本 skill 自带的 `component-library/`，与改造前行为一致，旧调用方式不受影响。
- 组件根必须真实存在且带 `src` 子目录，否则判不可用，退出码 2，打印 `组件根不可用：路径不存在或缺少 src 目录`。
- 解析由 `frontend-design/scripts/component_root.py` 统一承担，各入口只消费解析结果，不各自实现路径判断。

## 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 判据全部通过，或目标目录不存在但属于「不适用」而显式跳过 |
| 1 | 判据发现违规项，或组件根存在但缺少必要样式文件 |
| 2 | 组件根不可用（路径不存在或缺少 `src` 目录） |

## 规模下限

缺省自带库沿用各入口原有规模基线（无障碍接线与契约守卫 100 个组件、状态接线 80 个组件）；外部组件根规模不可预知，统一放宽到 1 个组件，只要求确实扫到了文件，避免把外部库误判成「发现逻辑异常」。

## 参照清单归属

`references/` 下的五份清单（`arco-parity.json`、`arco-categories.json`、`arco-component-parity.json`、`arco-components.json`、`component-library-baseline.json`）描述的是本 skill 组件库的现状，**不随外部组件根改变**；组件实现查找才指向外部组件根。

## 摘要输出

`check_contrast.py` 额外支持 `--summary`：只输出最终汇总行，不打印小节标题与逐条明细，输出体积从 2046 字节降到 67 字节，满足接入 Hook 后单条输出不超过 1KB 的要求。退出码语义不变。

## 缺文件时的失败语义

外部组件根可能缺少 `src/styles/tokens.css`、`src/styles/overrides.css` 等样式文件。此时入口按「该判据不适用或无内容」收口，不抛未捕获异常：

- `check_contrast.py` 打印 `CONTRAST_SOURCE_MISSING` 后以退出码 1 结束；
- `check_motion_language.py` 把覆盖层缺失视为无豁免选择器，空集合继续判；
- `check_form_vocabulary.py` 打印找不到覆盖层并以退出码 1 结束。

## 用法

```bash
# 校验本 skill 自带组件库（缺省写法）
python frontend-design/scripts/check_a11y_wiring.py

# 校验外部组件库
python frontend-design/scripts/check_a11y_wiring.py --component-root 'D:/path/to/your-library'

# 对比度摘要输出（体积受控）
python frontend-design/scripts/check_contrast.py --summary
```

## 契约测试

`test/frontend-design/component_root_test.py` 覆盖：缺省根回落、非法根退出码 2、十一个入口失败关闭一致性、外部根真实生效、缺样式文件不崩溃、摘要输出体积上限。
