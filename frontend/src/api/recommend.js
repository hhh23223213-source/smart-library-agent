import http from './http'

/**
 * 双路个性化推荐（后端按设计文档第 8 章实现：
 * 内容通道 TF-IDF + 行为通道加权，融合重排）。
 * 期望返回：[{ book, content_score, behavior_score, final_score, reason }]
 */
export async function getRecommendations(params = {}) {
    const { data } = await http.get('/api/v1/recommendations', { params })
    return data
}

// 推荐反馈（点赞/点踩，写入行为日志）
export async function sendRecommendFeedback(recId, payload) {
    const { data } = await http.post(`/api/v1/recommendations/${recId}/feedback`, payload)
    return data
}
