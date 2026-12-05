
import http from './http'

// 获取用户列表
export function getUsers(params = {}) {
    return http.get('/api/v1/users', { params })
}

// 获取用户详情
export function getUserById(userId) {
    return http.get(`/api/v1/users/${userId}`)
}

// 创建用户
export function createUser(data) {
    return http.post('/api/v1/users', data)
}
