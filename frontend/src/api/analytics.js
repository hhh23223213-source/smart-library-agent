import http from './http'

/**
 * 管理端统计（后端按设计文档阶段 9 实现：
 * 热门图书、借阅趋势、分类分布、读者记录、Excel 导出）。
 * 期望返回 labels / series，前端直接用 ECharts 绘制。
 */
export async function getAnalyticsOverview() {
    const { data } = await http.get('/api/v1/analytics/overview')
    return data
}

export async function getBorrowTrends(params = {}) {
    const { data } = await http.get('/api/v1/analytics/borrow-trends', { params })
    return data
}

export async function getCategoryDistribution() {
    const { data } = await http.get('/api/v1/analytics/category-distribution')
    return data
}

export async function getHotBooks(params = {}) {
    const { data } = await http.get('/api/v1/analytics/hot-books', { params })
    return data
}

// Excel 报表导出：blob 下载
export async function exportReport(params = {}) {
    const { data } = await http.get('/api/v1/analytics/export', {
        params,
        responseType: 'blob',
    })
    return data
}
