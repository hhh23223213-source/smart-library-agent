import http from './http'

/**
 * 主 Agent 对话（后端按设计文档第 9 章实现：
 * 工具调用执行循环，按角色下发工具清单）。
 * 期望返回：{ reply, tool_calls: [...], pending_action: { action_id, ... } | null }
 * pending_action 为借还等待确认卡片的数据源。
 */
export async function chatWithAgent(message, history = []) {
    const { data } = await http.post('/api/v1/agent/chat', { message, history })
    return data
}

// 用户确认待处理操作（携带人脸核验签发的一次性凭证）
export async function confirmAgentAction(actionId, credential) {
    const { data } = await http.post(`/api/v1/agent/actions/${actionId}/confirm`, {
        credential,
    })
    return data
}

// 用户取消待处理操作
export async function cancelAgentAction(actionId) {
    const { data } = await http.post(`/api/v1/agent/actions/${actionId}/cancel`)
    return data
}

// 会话历史（可选）
export async function getAgentHistory() {
    const { data } = await http.get('/api/v1/agent/history')
    return data
}
