import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { fetchMe, login as loginApi, register as registerApi } from '../api/auth'
import { verifyFaceLogin } from '../api/face'

const TOKEN_KEY = 'smart_library_token'

export const useAuthStore = defineStore('auth', () => {
    const token = ref(localStorage.getItem(TOKEN_KEY) || '')
    const user = ref(null)
    const loading = ref(false)

    const isLoggedIn = computed(() => Boolean(token.value))
    const isAdmin = computed(() => user.value?.role === 'admin')

    function setToken(value) {
        token.value = value
        if (value) {
            localStorage.setItem(TOKEN_KEY, value)
        } else {
            localStorage.removeItem(TOKEN_KEY)
        }
    }

    async function login(username, password) {
        loading.value = true
        try {
            const data = await loginApi(username, password)
            setToken(data.access_token)
            user.value = await fetchMe()
            return user.value
        } finally {
            loading.value = false
        }
    }

    // 人脸核验登录：后端签发同样的 JWT，走统一的会话恢复
    async function loginWithFace(imageBlob) {
        loading.value = true
        try {
            const data = await verifyFaceLogin(imageBlob)
            setToken(data.access_token)
            user.value = await fetchMe()
            return user.value
        } finally {
            loading.value = false
        }
    }

    async function register(payload) {
        loading.value = true
        try {
            return await registerApi(payload)
        } finally {
            loading.value = false
        }
    }

    // 刷新页面后 user 是 null，用 token 把它换回来
    async function loadUser() {
        if (!token.value) return null

        try {
            user.value = await fetchMe()
        } catch {
            logout()
        }

        return user.value
    }

    function logout() {
        setToken('')
        user.value = null
    }

    return {
        token,
        user,
        loading,
        isLoggedIn,
        isAdmin,
        login,
        loginWithFace,
        register,
        loadUser,
        logout,
    }
})
