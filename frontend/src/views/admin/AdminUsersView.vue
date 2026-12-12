<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { getUsers, createUser } from '../../api/users'
import { errMsg } from '../../api/http'
import { fmtDate } from '../../utils/format'
import AppIcon from '../../components/AppIcon.vue'
import StatusPill from '../../components/StatusPill.vue'
import EmptyState from '../../components/EmptyState.vue'

const loading = ref(true)
const loadError = ref('')
const users = ref([])

const dialogOpen = ref(false)
const saving = ref(false)
const form = ref({})
const formError = ref('')

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        users.value = await getUsers({ limit: 100 })
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

function openCreate() {
    formError.value = ''
    form.value = { username: '', real_name: '', email: '', phone: '', password: '', role: 'reader' }
    dialogOpen.value = true
}

async function submit() {
    formError.value = ''
    if (form.value.username.trim().length < 3) {
        formError.value = '用户名至少 3 个字符'
        return
    }
    if (!form.value.real_name.trim()) {
        formError.value = '请填写真实姓名'
        return
    }
    if (form.value.password.length < 6) {
        formError.value = '密码至少 6 位'
        return
    }

    saving.value = true
    try {
        await createUser({
            username: form.value.username.trim(),
            real_name: form.value.real_name.trim(),
            email: form.value.email.trim() || null,
            phone: form.value.phone.trim() || null,
            password: form.value.password,
            role: form.value.role,
        })
        ElMessage.success('用户已创建')
        dialogOpen.value = false
        await load()
    } catch (e) {
        formError.value = errMsg(e)
    } finally {
        saving.value = false
    }
}

const avatarText = (u) => (u.real_name || u.username || '访').trim().charAt(0).toUpperCase()

onMounted(load)
</script>

<template>
    <div>
        <header class="page-head">
            <div>
                <h1 class="page-title">用户管理</h1>
                <p class="page-sub">读者与管理员账号的维护</p>
            </div>
            <button class="btn btn-primary" @click="openCreate">
                <AppIcon name="plus" :size="15" />
                新增用户
            </button>
        </header>

        <div v-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <div v-if="loading" class="skel-list">
            <div v-for="i in 5" :key="i" class="skel" style="height: 56px" />
        </div>

        <EmptyState v-else-if="users.length === 0" icon="users" title="还没有用户" />

        <div v-else class="card" style="padding: 0">
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="padding-left: 20px">用户</th>
                        <th>用户名</th>
                        <th class="num">手机号</th>
                        <th>角色</th>
                        <th>状态</th>
                        <th class="num" style="padding-right: 20px">注册时间</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="u in users" :key="u.id">
                        <td style="padding-left: 20px">
                            <div class="user-cell">
                                <span class="avatar">{{ avatarText(u) }}</span>
                                <div>
                                    <span class="cell-main">{{ u.real_name }}</span>
                                    <div class="cell-sub">{{ u.email || '—' }}</div>
                                </div>
                            </div>
                        </td>
                        <td class="cell-sub">@{{ u.username }}</td>
                        <td class="num cell-sub">{{ u.phone || '—' }}</td>
                        <td>
                            <StatusPill kind="user" :value="u.role" />
                        </td>
                        <td>
                            <StatusPill kind="user" :value="u.is_active ? 'active' : 'disabled'" />
                        </td>
                        <td class="num cell-sub" style="padding-right: 20px">{{ fmtDate(u.created_at) }}</td>
                    </tr>
                </tbody>
            </table>
        </div>

        <el-dialog v-model="dialogOpen" title="新增用户" width="520px">
            <div class="dialog-form">
                <div class="field-row">
                    <div class="field">
                        <label class="field-label" for="u-name">用户名 *</label>
                        <input id="u-name" v-model="form.username" class="text-input" />
                    </div>
                    <div class="field">
                        <label class="field-label" for="u-real">真实姓名 *</label>
                        <input id="u-real" v-model="form.real_name" class="text-input" />
                    </div>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label class="field-label" for="u-email">邮箱</label>
                        <input id="u-email" v-model="form.email" class="text-input" type="email" />
                    </div>
                    <div class="field">
                        <label class="field-label" for="u-phone">手机号</label>
                        <input id="u-phone" v-model="form.phone" class="text-input" />
                    </div>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label class="field-label" for="u-pwd">初始密码 *</label>
                        <input id="u-pwd" v-model="form.password" class="text-input" type="password" />
                    </div>
                    <div class="field">
                        <label class="field-label" for="u-role">角色</label>
                        <select id="u-role" v-model="form.role" class="text-input" style="padding-top: 0; padding-bottom: 0">
                            <option value="reader">读者</option>
                            <option value="admin">管理员</option>
                        </select>
                    </div>
                </div>
                <p v-if="formError" class="form-error">{{ formError }}</p>
            </div>
            <template #footer>
                <button class="btn btn-outline" :disabled="saving" @click="dialogOpen = false">取消</button>
                <button class="btn btn-primary" :disabled="saving" @click="submit">
                    {{ saving ? '保存中…' : '保存' }}
                </button>
            </template>
        </el-dialog>
    </div>
</template>

<style scoped>
.skel-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.user-cell {
    display: flex;
    align-items: center;
    gap: 12px;
}

.avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: var(--accent-track);
    color: var(--accent-ink);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 600;
    flex: none;
}

.dialog-form {
    display: flex;
    flex-direction: column;
    gap: 14px;
}

.field-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
}

.text-input {
    width: 100%;
    height: 38px;
    padding: 0 12px;
    border: 1px solid var(--control);
    border-radius: var(--radius-control);
    font-family: inherit;
    font-size: var(--fs-body);
    color: var(--text);
    background: var(--surface);
}

.text-input:focus {
    outline: none;
    border-color: var(--accent);
}

.form-error {
    font-size: var(--fs-small);
    color: var(--negative);
}
</style>
