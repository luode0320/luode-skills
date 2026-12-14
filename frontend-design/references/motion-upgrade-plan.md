# 动效语言升级计划：把浏览器默认 `ease` 统一到登录页那套曲线

> 状态：已完成（批次 1–4 全部落地，2026-10-31）

## 执行结果（2026-10-31）
实测验证：.btn / .icon-btn / .checkbox-box / .switch-track / .x-date-cell 的计算缓动均为 cubic-bezier(0.16, 1, 0.3, 1)；.sk…

### 慢放验收（`scripts/_compare_motion.py`）
把 transition-duration 放大 10 倍做真慢放，逐帧采样计算值，同一交互分别跑「旧（默认 ease）」与「新（语态令牌）」。进度按起终点颜色连线投影归一，只比形状不比速度。

## 1. 为什么值得做
登录那个确认动画之所以比别处"高级"，不是形变更花哨——它的三拍（收拢 / 描环 / 画勾）用的都是 motion.ts 里精心设计的曲线（swap / reveal / settle）。而库内其余过渡基本跑在浏览器默认…

## 2. 现状量化
按「能不能直接改源码」分桶（ui/layout/charts/business 为上游冻结，extend/workspace 为本仓库可写层）：

## 3. 语义映射规则（不搞"全用一个曲线"）
登录那个动画内部就用了三条不同曲线。所以「统一到登录语言」= 统一到同一套五条曲线，并按动作语义分派，不是全库换成同一个 cubic-bezier。

## 4. 路线取舍
否决 C 的理由：组件库是要被别的业务系统引用的。运行时改写样式表会让使用方的样式不可预测、DevTools 显示与实际计算值不符，且 HMR 下要反复重跑。这条路看着覆盖最全，实际是把不可控性转嫁给下游。

## 5. 分批
范围：components/extend/*.vue、components/workspace/*.vue 的 <style scoped>。

### 批次 1：可写层直改（132 段，最大收益）
范围：components/extend/*.vue、components/workspace/*.vue 的 <style scoped>。

### 批次 2：冻结层生成覆盖（104 段）
新增 scripts/build_motion_overrides.py：

### 批次 3：keyframes 14 段
逐条人工判断，不机械套用：spinner / 进度 / 骨架屏必须保持 linear，其余按语义映射。

### 批次 4：建成守卫，防止回潮
新增 scripts/check_motion_language.py：

## 6. 验收标准
手感验收（守卫抓不到）：已用 scripts/_compare_motion.py 对 6 个代表场景做 10 倍慢放实测，结果见上文「慢放验收」表——六场景在 25% 时长处的起步差距稳定在 +42~45pt，曲线形状…

## 7. 风险与处置

## 8. 明确不做
不引入第六条第曲线，也不改 motion.ts 的 EASE 定义。

## 9. 工作量与顺序
批次 1 是主要工作量（126 个文件的 scoped 样式），建议按目录分 4~5 组推进，每组可独立验收、独立回滚。批次 2 是一次性脚本（约百行）+ 生成。批次 3 半个人天。批次 4 与批次 2 同构，可复用其骨…

> 正文已压缩为标题与首句索引；完整正文见版本历史。
