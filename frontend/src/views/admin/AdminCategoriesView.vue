<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { getCategories, createCategory, updateCategory, deleteCategory } from '../../api/categories'
import { errMsg } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'
import EmptyState from '../../components/EmptyState.vue'

const loading = ref(true)
const loadError = ref('')
const categories = ref([])

const dialogOpen = ref(false)
const dialogMode = ref('create')
const saving = ref(false)
const form = ref({})
const formError = ref('')

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        categories.value = await getCategories()
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

function openCreate() {
    dialogMode.value = 'create'
    formError.value = ''
    form.value = { name: '', description: '' }
    dialogOpen.value = true
}

function openEdit(cat) {
    dialogMode.value = 'edit'
    formError.value = ''
    form.value = { id: cat.id, name: cat.name, description: cat.description || '' }
    dialogOpen.value = true
}

async function submit() {
    formError.value = ''
    if (!form.value.name.trim()) {
        formError.value = '请填写分类名称'
        return
    }
    saving.value = true
    try {
        if (dialogMode.value === 'create') {
            await createCategory({
                name: form.value.name.trim(),
                description: form.value.description.trim() || null,
            })
            ElMessage.success('分类已创建')
        } else {
            await updateCategory(form.value.id, {
                name: form.value.name.trim(),
                description: form.value.description.trim() || null,
            })
            ElMessage.success('分类已更新')
        }
        dialogOpen.value = false
        await load()
    } catch (e) {
        formError.value = errMsg(e)
    } finally {
        saving.value = false
    }
}

async function handleDelete(cat) {
    try {
        await ElMessageBox.confirm(
            `确定删除分类「${cat.name}」吗？分类下有图书时无法删除。`,
            '删除分类',
            { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' },
        )
    } catch {
        return
    }
    try {
        await deleteCategory(cat.id)
        ElMessage.success('已删除')
        await load()
    } catch (e) {
        ElMessage.error(errMsg(e))
    }
}

onMounted(load)
</script>

<template>
    <div>
        <header class="page-head">
            <div>
                <h1 class="page-title">分类管理</h1>
                <p class="page-sub">馆藏书目的分类字典，供检索与推荐使用</p>
            </div>
            <button class="btn btn-primary" @click="openCreate">
                <AppIcon name="plus" :size="15" />
                新增分类
            </button>
        </header>

        <div v-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <div v-if="loading" class="skel-list">
            <div v-for="i in 4" :key="i" class="skel" style="height: 56px" />
        </div>

        <EmptyState
            v-else-if="categories.length === 0"
            icon="tag"
            title="还没有分类"
            tip="点击右上角新增第一个分类"
        />

        <div v-else class="card" style="padding: 0">
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="padding-left: 20px">分类名称</th>
                        <th>描述</th>
                        <th class="num" style="padding-right: 20px">操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="cat in categories" :key="cat.id">
                        <td style="padding-left: 20px">
                            <span class="cell-main">{{ cat.name }}</span>
                        </td>
                        <td class="cell-sub">{{ cat.description || '—' }}</td>
                        <td class="num" style="padding-right: 20px">
                            <div class="row-actions">
                                <button class="btn btn-text" @click="openEdit(cat)">编辑</button>
                                <button class="btn btn-danger-text" @click="handleDelete(cat)">删除</button>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <el-dialog
            v-model="dialogOpen"
            :title="dialogMode === 'create' ? '新增分类' : '编辑分类'"
            width="440px"
        >
            <div class="dialog-form">
                <div class="field">
                    <label class="field-label" for="cat-name">分类名称 *</label>
                    <input id="cat-name" v-model="form.name" class="text-input" />
                </div>
                <div class="field">
                    <label class="field-label" for="cat-desc">描述</label>
                    <textarea
                        id="cat-desc"
                        v-model="form.description"
                        class="text-input textarea"
                        rows="3"
                        placeholder="选填"
                    />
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

.row-actions {
    display: flex;
    justify-content: flex-end;
    gap: 4px;
}

.dialog-form {
    display: flex;
    flex-direction: column;
    gap: 14px;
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

.textarea {
    height: auto;
    padding: 8px 12px;
    resize: vertical;
}

.form-error {
    font-size: var(--fs-small);
    color: var(--negative);
}
</style>
