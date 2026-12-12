<script setup>
import { onMounted, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { getBooks, createBook, updateBook, deleteBook, getBookCopies } from '../../api/books'
import { getCategories } from '../../api/categories'
import { errMsg } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'
import BookCover from '../../components/BookCover.vue'
import StatusPill from '../../components/StatusPill.vue'
import EmptyState from '../../components/EmptyState.vue'

const keyword = ref('')
const loading = ref(true)
const loadError = ref('')
const books = ref([])
const categories = ref([])

const dialogOpen = ref(false)
const dialogMode = ref('create') // create | edit
const saving = ref(false)
const form = ref({})
const formError = ref('')

const copiesOpen = ref(false)
const copies = ref([])
const copiesLoading = ref(false)
const copiesBook = ref(null)

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        const params = { limit: 100 }
        if (keyword.value.trim()) params.keyword = keyword.value.trim()
        books.value = await getBooks(params)
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

watch(keyword, () => {
    load()
})

function categoryName(id) {
    return categories.value.find((c) => c.id === id)?.name || '未分类'
}

function openCreate() {
    dialogMode.value = 'create'
    formError.value = ''
    form.value = {
        isbn: '',
        title: '',
        author: '',
        publisher: '',
        category_id: null,
        description: '',
        copy_count: 1,
    }
    dialogOpen.value = true
}

function openEdit(book) {
    dialogMode.value = 'edit'
    formError.value = ''
    form.value = {
        id: book.id,
        title: book.title,
        author: book.author,
        publisher: book.publisher || '',
        category_id: book.category_id,
        description: book.description || '',
    }
    dialogOpen.value = true
}

async function submit() {
    formError.value = ''
    if (dialogMode.value === 'create') {
        if (!form.value.isbn || !form.value.title || !form.value.author) {
            formError.value = '请填写 ISBN、书名和作者'
            return
        }
    } else if (!form.value.title || !form.value.author) {
        formError.value = '书名和作者不能为空'
        return
    }

    saving.value = true
    try {
        if (dialogMode.value === 'create') {
            await createBook({
                isbn: form.value.isbn.trim(),
                title: form.value.title.trim(),
                author: form.value.author.trim(),
                publisher: form.value.publisher.trim() || null,
                category_id: form.value.category_id || null,
                description: form.value.description.trim() || null,
                copy_count: Number(form.value.copy_count) || 1,
            })
            ElMessage.success('图书入库成功')
        } else {
            await updateBook(form.value.id, {
                title: form.value.title.trim(),
                author: form.value.author.trim(),
                publisher: form.value.publisher.trim() || null,
                category_id: form.value.category_id || null,
                description: form.value.description.trim() || null,
            })
            ElMessage.success('图书信息已更新')
        }
        dialogOpen.value = false
        await load()
    } catch (e) {
        formError.value = errMsg(e)
    } finally {
        saving.value = false
    }
}

async function handleDelete(book) {
    try {
        await ElMessageBox.confirm(
            `确定删除《${book.title}》吗？删除后不可恢复。`,
            '删除图书',
            { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' },
        )
    } catch {
        return
    }
    try {
        await deleteBook(book.id)
        ElMessage.success('已删除')
        await load()
    } catch (e) {
        ElMessage.error(errMsg(e))
    }
}

async function openCopies(book) {
    copiesBook.value = book
    copiesOpen.value = true
    copiesLoading.value = true
    try {
        copies.value = await getBookCopies(book.id)
    } catch (e) {
        copies.value = []
        ElMessage.error(errMsg(e))
    } finally {
        copiesLoading.value = false
    }
}

onMounted(async () => {
    load()
    try {
        categories.value = await getCategories()
    } catch {
        categories.value = []
    }
})
</script>

<template>
    <div>
        <header class="page-head">
            <div>
                <h1 class="page-title">图书管理</h1>
                <p class="page-sub">书目与馆藏副本的入库、维护</p>
            </div>
            <button class="btn btn-primary" @click="openCreate">
                <AppIcon name="plus" :size="15" />
                新增图书
            </button>
        </header>

        <div class="toolbar">
            <div class="search-box">
                <AppIcon name="search" :size="15" class="search-icon" />
                <input
                    v-model="keyword"
                    class="search-input"
                    type="search"
                    placeholder="搜索书名、作者、ISBN…"
                />
            </div>
            <span class="count">{{ books.length }} 册（已加载）</span>
        </div>

        <div v-if="loadError" class="error-block" style="margin-top: 16px">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <div v-if="loading" class="skel-list" style="margin-top: 16px">
            <div v-for="i in 6" :key="i" class="skel" style="height: 64px" />
        </div>

        <EmptyState
            v-else-if="books.length === 0"
            icon="stack"
            title="没有匹配的图书"
            tip="换个关键词，或点击右上角新增图书入库"
        />

        <div v-else class="card" style="margin-top: 16px; padding: 0">
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="padding-left: 20px">图书</th>
                        <th class="num">ISBN</th>
                        <th>分类</th>
                        <th class="num">可借 / 总数</th>
                        <th class="num" style="padding-right: 20px">操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="book in books" :key="book.id">
                        <td style="padding-left: 20px">
                            <div class="book-cell">
                                <BookCover :title="book.title" :size="34" :seed="book.id" />
                                <div class="book-info">
                                    <span class="cell-main">{{ book.title }}</span>
                                    <div class="cell-sub">{{ book.author }}</div>
                                </div>
                            </div>
                        </td>
                        <td class="num cell-sub">{{ book.isbn }}</td>
                        <td>
                            <span class="pill neutral">{{ categoryName(book.category_id) }}</span>
                        </td>
                        <td class="num">
                            <span
                                :class="book.available_copies > 0 ? 'avail' : 'avail-empty'"
                            >
                                {{ book.available_copies }}
                            </span>
                            <span class="cell-sub"> / {{ book.total_copies }}</span>
                        </td>
                        <td class="num" style="padding-right: 20px">
                            <div class="row-actions">
                                <button class="btn btn-text" @click="openCopies(book)">副本</button>
                                <button class="btn btn-text" @click="openEdit(book)">编辑</button>
                                <button class="btn btn-danger-text" @click="handleDelete(book)">删除</button>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <!-- 新增 / 编辑对话框 -->
        <el-dialog
            v-model="dialogOpen"
            :title="dialogMode === 'create' ? '新增图书' : '编辑图书'"
            width="520px"
        >
            <div class="dialog-form">
                <div class="field" v-if="dialogMode === 'create'">
                    <label class="field-label" for="isbn">ISBN *</label>
                    <input id="isbn" v-model="form.isbn" class="text-input" placeholder="唯一编号" />
                </div>
                <div class="field-row">
                    <div class="field">
                        <label class="field-label" for="title">书名 *</label>
                        <input id="title" v-model="form.title" class="text-input" />
                    </div>
                    <div class="field">
                        <label class="field-label" for="author">作者 *</label>
                        <input id="author" v-model="form.author" class="text-input" />
                    </div>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label class="field-label" for="publisher">出版社</label>
                        <input id="publisher" v-model="form.publisher" class="text-input" />
                    </div>
                    <div class="field">
                        <label class="field-label" for="category">分类</label>
                        <select v-model="form.category_id" class="text-input" style="padding-top: 0; padding-bottom: 0">
                            <option :value="null">未分类</option>
                            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                        </select>
                    </div>
                </div>
                <div class="field" v-if="dialogMode === 'create'">
                    <label class="field-label" for="copy_count">入库副本数</label>
                    <input id="copy_count" v-model="form.copy_count" type="number" min="1" max="50" class="text-input" />
                    <div class="field-tip">入库时一次性生成的实体副本数量（1–50）</div>
                </div>
                <div class="field">
                    <label class="field-label" for="description">内容简介</label>
                    <textarea
                        id="description"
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

        <!-- 副本明细对话框 -->
        <el-dialog v-model="copiesOpen" :title="`副本明细 · ${copiesBook?.title || ''}`" width="480px">
            <div v-if="copiesLoading" class="skel" style="height: 120px" />
            <table v-else class="data-table">
                <thead>
                    <tr><th>条码</th><th>状态</th></tr>
                </thead>
                <tbody>
                    <tr v-for="copy in copies" :key="copy.id">
                        <td class="num">{{ copy.barcode }}</td>
                        <td><StatusPill kind="copy" :value="copy.status" /></td>
                    </tr>
                </tbody>
            </table>
        </el-dialog>
    </div>
</template>

<style scoped>
.toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 4px;
}

.search-box {
    position: relative;
    width: 316px;
    max-width: 100%;
}

.search-icon {
    position: absolute;
    left: 12px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--faint);
    pointer-events: none;
}

.search-input {
    width: 100%;
    height: 36px;
    padding: 0 12px 0 36px;
    border: 1px solid var(--control);
    border-radius: var(--radius-control);
    font-family: inherit;
    font-size: var(--fs-body);
    background: var(--surface);
    color: var(--text);
}

.search-input:focus {
    outline: none;
    border-color: var(--accent);
}

.count {
    font-size: var(--fs-small);
    color: var(--muted);
}

.skel-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.book-cell {
    display: flex;
    align-items: center;
    gap: 12px;
}

.book-info {
    min-width: 0;
}

.avail {
    font-weight: 600;
    color: var(--positive);
}

.avail-empty {
    font-weight: 600;
    color: var(--faint);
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
