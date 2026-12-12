<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useAuthStore } from '../../stores/auth'
import { errMsg } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'

const router = useRouter()
const auth = useAuthStore()

const form = ref({
    username: '',
    real_name: '',
    email: '',
    phone: '',
    password: '',
    confirm: '',
})
const error = ref('')

function validate() {
    if (form.value.username.trim().length < 3) return '用户名至少 3 个字符'
    if (!form.value.real_name.trim()) return '请填写真实姓名'
    if (form.value.password.length < 6) return '密码至少 6 位'
    if (form.value.password !== form.value.confirm) return '两次输入的密码不一致'
    return ''
}

async function submit() {
    error.value = validate()
    if (error.value) return

    try {
        await auth.register({
            username: form.value.username.trim(),
            real_name: form.value.real_name.trim(),
            email: form.value.email.trim() || null,
            phone: form.value.phone.trim() || null,
            password: form.value.password,
        })
        ElMessage.success('注册成功，请登录')
        router.push({ name: 'login' })
    } catch (e) {
        error.value = errMsg(e, '注册失败，请稍后重试')
    }
}
</script>

<template>
    <div class="auth-page">
        <div class="register-card">
            <div class="head">
                <span class="brand-mark"><AppIcon name="stack" :size="18" /></span>
                <div>
                    <h1 class="title">注册读者账号</h1>
                    <p class="sub">注册后即可检索馆藏、借还图书、使用 AI 助手</p>
                </div>
            </div>

            <form class="form" @submit.prevent="submit">
                <div class="row">
                    <div class="field">
                        <label class="field-label" for="username">用户名 *</label>
                        <input
                            id="username"
                            v-model="form.username"
                            class="text-input"
                            type="text"
                            placeholder="3 个字符以上"
                            autocomplete="username"
                        />
                    </div>
                    <div class="field">
                        <label class="field-label" for="real_name">真实姓名 *</label>
                        <input
                            id="real_name"
                            v-model="form.real_name"
                            class="text-input"
                            type="text"
                            placeholder="用于借阅登记"
                        />
                    </div>
                </div>

                <div class="row">
                    <div class="field">
                        <label class="field-label" for="email">邮箱</label>
                        <input
                            id="email"
                            v-model="form.email"
                            class="text-input"
                            type="email"
                            placeholder="选填"
                        />
                    </div>
                    <div class="field">
                        <label class="field-label" for="phone">手机号</label>
                        <input
                            id="phone"
                            v-model="form.phone"
                            class="text-input"
                            type="tel"
                            placeholder="选填"
                        />
                    </div>
                </div>

                <div class="row">
                    <div class="field">
                        <label class="field-label" for="password">密码 *</label>
                        <input
                            id="password"
                            v-model="form.password"
                            class="text-input"
                            type="password"
                            placeholder="至少 6 位"
                            autocomplete="new-password"
                        />
                    </div>
                    <div class="field">
                        <label class="field-label" for="confirm">确认密码 *</label>
                        <input
                            id="confirm"
                            v-model="form.confirm"
                            class="text-input"
                            type="password"
                            placeholder="再次输入密码"
                            autocomplete="new-password"
                        />
                    </div>
                </div>

                <p v-if="error" class="form-error">{{ error }}</p>

                <button class="btn btn-primary btn-lg btn-block" :disabled="auth.loading">
                    {{ auth.loading ? '提交中…' : '注册' }}
                </button>

                <p class="form-foot">
                    已有账号？
                    <RouterLink to="/login">直接登录</RouterLink>
                </p>
            </form>
        </div>
    </div>
</template>

<style scoped>
.auth-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
}

.register-card {
    width: 100%;
    max-width: 560px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 36px 40px;
}

.head {
    display: flex;
    gap: 14px;
    align-items: flex-start;
    margin-bottom: 28px;
}

.brand-mark {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: var(--accent);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex: none;
}

.title {
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.01em;
}

.sub {
    margin-top: 4px;
    font-size: var(--fs-body);
    color: var(--muted);
}

.form {
    display: flex;
    flex-direction: column;
    gap: 18px;
}

.row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
}

.text-input {
    width: 100%;
    height: 42px;
    padding: 0 12px;
    border: 1px solid var(--control);
    border-radius: var(--radius-control);
    font-family: inherit;
    font-size: var(--fs-body);
    color: var(--text);
    background: var(--surface);
    transition: border-color 0.12s ease;
}

.text-input:focus {
    outline: none;
    border-color: var(--accent);
}

.form-error {
    font-size: var(--fs-small);
    color: var(--negative);
}

.form-foot {
    font-size: var(--fs-small);
    color: var(--muted);
    text-align: center;
}

@media (max-width: 560px) {
    .register-card {
        padding: 28px 20px;
    }

    .row {
        grid-template-columns: 1fr;
    }
}
</style>
