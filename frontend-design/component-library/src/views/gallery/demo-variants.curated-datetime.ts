/* 日期与时间类策展变体：这一族组件的公开契约高度同形（modelValue / placeholder /
   disabled / clearable / format），机械派生只能覆盖 disabled 与 clearable，
   空值占位与格式差异必须策展补齐，故单独成文件，避免与其余输入控件混在一处。
   最近修改时间：2026-10-17 11:07:00；改动原因：原 curated-inputs 超过 200 行基线，
   按业务语义把日期时间族拆为同级 diamond 文件。 */
import type { VariantShape } from './demo-variants.types'

/** 日期与时间族组件的策展变体 */
export const CURATED_DATETIME: Record<string, VariantShape[]> = {
  /* 基础示例取 clearable: true，这里给不可清除、禁用与空值占位三态 */
  MonthPicker: [
    { label: '不可清除', props: { clearable: false } },
    { label: '禁用', props: { disabled: true } },
    { label: '空值占位', props: { modelValue: '', placeholder: '选择统计月份' } },
  ],
  QuarterPicker: [
    { label: '不可清除', props: { clearable: false } },
    { label: '禁用', props: { disabled: true } },
    { label: '空值占位', props: { modelValue: '', placeholder: '选择统计季度' } },
  ],
  WeekPicker: [
    { label: '不可清除', props: { clearable: false } },
    { label: '禁用', props: { disabled: true } },
    { label: '空值占位', props: { modelValue: '', placeholder: '选择统计周' } },
  ],
  YearPicker: [
    { label: '不可清除', props: { clearable: false } },
    { label: '禁用', props: { disabled: true } },
    { label: '空值占位', props: { modelValue: '', placeholder: '选择统计年份' } },
  ],
  RangePicker: [
    { label: '不可清除', props: { clearable: false } },
    { label: '禁用', props: { disabled: true } },
    { label: '空值占位', props: { modelValue: ['', ''], placeholder: '选择统计区间' } },
    /* 区间上下界：超出 [minDate, maxDate] 的日期在面板里置灰不可点 */
    { label: '限定区间', props: { modelValue: ['2026-03-02', '2026-03-08'], minDate: '2026-03-01', maxDate: '2026-03-31' } },
  ],
  DatePicker: [
    { label: '空值占位', props: { modelValue: '', placeholder: '选择生效日期' } },
    { label: '另一位日期', props: { modelValue: '2026-01-01' } },
    /* 档位：触发器高度与字号一起收放，与基础格并排可见 30px 与 36px 的高差 */
    { label: '紧凑档位', props: { modelValue: '2026-03-05', size: 'sm' } },
    /* 校验不通过：红描边，与 Select / TextInput 的 invalid 同一套语义 */
    { label: '校验不通过', props: { modelValue: '', invalid: true, placeholder: '日期必填' } },
    /* 只读：可打开面板查看与翻月，但点选不写回，也不给清空入口 */
    { label: '只读', props: { modelValue: '2026-03-05', readonly: true } },
    /* 上下界：早于 minDate / 晚于 maxDate 的日子在月历里置灰不可点 */
    { label: '限定上下界', props: { modelValue: '2026-03-05', minDate: '2026-03-01', maxDate: '2026-03-20' } },
  ],
  TimePicker: [
    { label: '空值占位', props: { modelValue: '', placeholder: '选择执行时刻' } },
    { label: '仅时分', props: { format: 'HH:mm', modelValue: '08:30:00' } },
  ],
}
