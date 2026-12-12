import axios from 'axios'

const TOKEN_KEY = 'smart_library_token'

const http = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    timeout: 15000,
})

// 请求拦截：有 token 就带上
http.interceptors.request.use((config) => {
    const token = localStorage.getItem(TOKEN_KEY)
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

// 响应拦截：401 说明令牌失效，清掉再回登录页
http.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem(TOKEN_KEY)
            if (window.location.pathname !== '/login') {
                window.location.href = '/login'
            }
        }
        return Promise.reject(error)
    },
)

/** 从 FastAPI 错误响应里取出可读的提示文字 */
export function errMsg(error, fallback = '请求失败，请稍后重试') {
    const detail = error?.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail) && detail.length > 0) {
        return detail[0]?.msg || fallback
    }
    if (error?.code === 'ECONNABORTED') return '请求超时，请检查后端服务'
    if (!error?.response) return '无法连接后端服务，请确认已启动'
    return fallback
}

/**
 * 后端该模块还没写（整条路由不存在）时返回 true，前端据此展示「功能建设中」占位。
 * 用 FastAPI 未匹配路由的默认响应体 {"detail": "Not Found"} 区分「路由缺失」，
 * 避免把「资源不存在」（如「图书不存在」）误判成模块未上线。
 */
export function isEndpointMissing(error) {
    if (error?.response?.status !== 404) return false
    const detail = error?.response?.data?.detail
    return detail === 'Not Found' || detail === undefined
}

export { TOKEN_KEY }
export default http
