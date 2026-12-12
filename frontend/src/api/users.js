import http from './http'

// 管理员查看用户列表（分页）
export async function getUsers(params = {}) {
    const { data } = await http.get('/api/v1/users', { params })
    return data
}

// 读者只能看自己，管理员可以看任何人
export async function getUserById(userId) {
    const { data } = await http.get(`/api/v1/users/${userId}`)
    return data
}

// 管理员新增用户（比注册多一个 role）
export async function createUser(payload) {
    const { data } = await http.post('/api/v1/users', payload)
    return data
}
