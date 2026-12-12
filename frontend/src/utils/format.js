/** 日期时间展示与借阅状态推导的统一工具 */

export function fmtDate(value) {
    if (!value) return '—'
    const d = new Date(value)
    if (Number.isNaN(d.getTime())) return '—'
    const y = d.getFullYear()
    const m = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    return `${y}-${m}-${day}`
}

export function fmtDateTime(value) {
    if (!value) return '—'
    const d = new Date(value)
    if (Number.isNaN(d.getTime())) return '—'
    const hh = String(d.getHours()).padStart(2, '0')
    const mm = String(d.getMinutes()).padStart(2, '0')
    return `${fmtDate(value)} ${hh}:${mm}`
}

/** 距离到期的自然语言：今天 / 明天 / N 天后 / 逾期 N 天 */
export function dueText(dueDate) {
    if (!dueDate) return ''
    const now = new Date()
    const due = new Date(dueDate)
    const days = Math.ceil((due - now) / 86400000)
    if (days < 0) return `已逾期 ${-days} 天`
    if (days === 0) return '今天到期'
    if (days === 1) return '明天到期'
    return `${days} 天后到期`
}

/**
 * 借阅记录的展示状态：后端只有 borrowed / returned，
 * 逾期由 due_date 与当前时间在前端推导。
 */
export function borrowState(record) {
    if (record.status === 'returned') return 'returned'
    if (record.due_date && new Date(record.due_date) < new Date()) return 'overdue'
    return 'borrowed'
}

/** 数字千分位 */
export function fmtNum(n) {
    if (n === null || n === undefined || Number.isNaN(Number(n))) return '—'
    return Number(n).toLocaleString('zh-CN')
}
