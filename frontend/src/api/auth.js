import http from './http'

// 登录：后端 OAuth2PasswordRequestForm 要求 form-urlencoded，不是 JSON
export async function login(username, password) {
    const form = new URLSearchParams()
    form.append('username', username)
    form.append('password', password)

    const { data } = await http.post('/api/v1/auth/login', form, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })

    return data
}

// 开放注册：角色由后端固定为 reader
export async function register(payload) {
    const { data } = await http.post('/api/v1/auth/register', payload)
    return data
}

// 用 token 换当前用户，刷新页面后恢复登录态
export async function fetchMe() {
    const { data } = await http.get('/api/v1/auth/me')
    return data
}
