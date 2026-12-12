<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { getBook, getBookCopies } from '../../api/books'
import { getCategories } from '../../api/categories'
import { borrowBook } from '../../api/borrows'
import { errMsg } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'
import BookCover from '../../components/BookCover.vue'
import StatusPill from '../../components/StatusPill.vue'
import EmptyState from '../../components/EmptyState.vue'

const route = useRoute()
const router = useRouter()

const book = ref(null)
const copies = ref([])
const categories = ref([])
const loading = ref(true)
const loadError = ref('')
const borrowing = ref(false)

const categoryName = computed(() => {
    if (!book.value?.category_id) return '未分类'
    return categories.value.find((c) => c.id === book.value.category_id)?.name || '未分类'
})

const canBorrow = computed(() => book.value && book.value.available_copies > 0)

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        const id = Number(route.params.id)
        const [b, cs] = await Promise.all([getBook(id), getBookCopies(id)])
        book.value = b
        copies.value = cs
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

async function handleBorrow() {
    borrowing.value = true
    try {
        const record = await borrowBook(book.value.id)
        ElMessage.success(`借阅成功，请于 ${record.due_date.slice(0, 10)} 前归还`)
        await load()
    } catch (e) {
        ElMessage.error(errMsg(e))
    } finally {
        borrowing.value = false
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
        <nav class="crumbs" aria-label="面包屑">
            <RouterLink to="/books">馆藏检索</RouterLink>
            <AppIcon name="chevronRight" :size="14" style="color: var(--control)" />
            <span class="crumb-current">{{ book?.title || '图书详情' }}</span>
        </nav>

        <div v-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <template v-else-if="!loading && book">
            <div class="detail-grid">
                <!-- 主信息 -->
                <section class="card main-card">
                    <div class="main-top">
                        <BookCover :title="book.title" :size="120" :seed="book.id" />
                        <div class="main-meta">
                            <h1 class="book-title">{{ book.title }}</h1>
                            <p class="book-author">{{ book.author }}</p>
                            <div class="meta-tags">
                                <span class="pill accent">{{ categoryName }}</span>
                                <span
                                    class="pill"
                                    :class="canBorrow ? 'positive' : 'neutral'"
                                >
                                    {{ canBorrow ? `可借 ${book.available_copies}` : '已借完' }}
                                </span>
                                <span class="pill neutral">共 {{ book.total_copies }} 册</span>
                            </div>
                        </div>
                    </div>

                    <dl class="meta-list">
                        <div class="meta-row">
                            <dt>ISBN</dt>
                            <dd class="num">{{ book.isbn }}</dd>
                        </div>
                        <div class="meta-row">
                            <dt>出版社</dt>
                            <dd>{{ book.publisher || '—' }}</dd>
                        </div>
                        <div class="meta-row">
                            <dt>分类</dt>
                            <dd>{{ categoryName }}</dd>
                        </div>
                    </dl>

                    <div class="desc">
                        <h2 class="desc-title">内容简介</h2>
                        <p class="desc-text">{{ book.description || '暂无简介' }}</p>
                    </div>

                    <div class="actions">
                        <button class="btn btn-outline" @click="router.back()">返回</button>
                        <button
                            class="btn btn-primary"
                            :disabled="!canBorrow || borrowing"
                            @click="handleBorrow"
                        >
                            {{ borrowing ? '借阅中…' : canBorrow ? '立即借阅' : '暂无副本可借' }}
                        </button>
                    </div>
                </section>

                <!-- 副本明细 -->
                <section class="card">
                    <div class="card-head">
                        <h2 class="card-title">馆藏副本</h2>
                        <span class="note">{{ copies.length }} 册</span>
                    </div>

                    <EmptyState
                        v-if="copies.length === 0"
                        icon="stack"
                        title="暂无馆藏副本"
                        tip="管理员尚未为该书目录入实体副本"
                    />

                    <table v-else class="data-table">
                        <thead>
                            <tr>
                                <th>条码</th>
                                <th>状态</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="copy in copies" :key="copy.id">
                                <td>
                                    <span class="cell-main num">{{ copy.barcode }}</span>
                                </td>
                                <td><StatusPill kind="copy" :value="copy.status" /></td>
                            </tr>
                        </tbody>
                    </table>
                </section>
            </div>
        </template>

        <div v-else-if="loading" class="detail-skel">
            <div class="skel" style="height: 260px" />
            <div class="skel" style="height: 260px" />
        </div>
    </div>
</template>

<style scoped>
.crumbs {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: var(--fs-body);
    color: var(--muted);
    margin-bottom: 20px;
}

.crumb-current {
    color: var(--text);
    font-weight: 600;
}

.detail-grid {
    display: grid;
    grid-template-columns: 1fr 360px;
    gap: var(--gap);
    align-items: start;
}

.main-top {
    display: flex;
    gap: 24px;
}

.main-meta {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.book-title {
    font-size: 26px;
    font-weight: 700;
    letter-spacing: -0.01em;
    line-height: 1.25;
}

.book-author {
    font-size: 15px;
    color: var(--muted);
}

.meta-tags {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.meta-list {
    margin: 24px 0 0;
    display: flex;
    flex-direction: column;
    border-top: 1px solid var(--rule);
}

.meta-row {
    display: flex;
    padding: 10px 0;
    border-bottom: 1px solid var(--rule);
    font-size: var(--fs-body);
}

.meta-row dt {
    width: 120px;
    color: var(--muted);
    flex: none;
}

.meta-row dd {
    margin: 0;
    color: var(--text);
}

.desc {
    margin-top: 20px;
}

.desc-title {
    font-size: var(--fs-section);
    font-weight: 600;
    margin-bottom: 8px;
}

.desc-text {
    color: var(--text);
    line-height: 1.7;
}

.actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 24px;
}

.detail-skel {
    display: grid;
    grid-template-columns: 1fr 360px;
    gap: var(--gap);
}

@media (max-width: 900px) {
    .detail-grid,
    .detail-skel {
        grid-template-columns: 1fr;
    }

    .main-top {
        flex-direction: column;
    }
}
</style>
