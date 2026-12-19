/* 日期可选性判定：日期 / 范围选择器的禁用口径集中在这里，组件与单测共用同一份实现。
   minDate / maxDate 是 YYYY-MM-DD 的闭区间；disabledDate 是调用方自定义谓词，
   两者是「或」的关系——任一命中即不可选。 */

/** [参数] date 目标日期 [返回] YYYY-MM-DD 字符串（按本地时区取年月日） */
export function toIsoDate(date: Date): string {
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${date.getFullYear()}-${m}-${d}`
}

export interface DateGuardOptions {
  /** 最早可选日期（含），YYYY-MM-DD */
  minDate?: string
  /** 最晚可选日期（含），YYYY-MM-DD */
  maxDate?: string
  /** 自定义禁用谓词，返回 true 表示该日不可选 */
  disabledDate?: (date: Date) => boolean
}

/**
 * 判断某个日期是否不可选。
 * @param date 待判定日期
 * @param options 上下界与自定义谓词
 * @returns true 表示不可选
 */
export function isDateDisabled(date: Date, options: DateGuardOptions = {}): boolean {
  const iso = toIsoDate(date)
  if (options.minDate && iso < options.minDate) return true
  if (options.maxDate && iso > options.maxDate) return true
  return options.disabledDate ? options.disabledDate(date) : false
}
