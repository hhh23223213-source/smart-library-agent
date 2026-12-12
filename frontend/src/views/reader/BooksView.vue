<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { getBooks } from '../../api/books'
import { getCategories } from '../../api/categories'
import { errMsg } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'
import BookCover from '../../components/BookCover.vue'
import EmptyState from '../../components/EmptyState.vue'

/**
 * 馆藏检索：搜索 + 分类筛选 + 可借过滤。
 * 后端列表接口不返回总数，翻页用「上一页/下一页」，
 * 当返回条数不足 limit 时判定为最后一页。
 */
const route = useRoute()
const router = useRouter()

const PAGE_SIZE = 12

const keyword = ref(typeof route.query.q === 'string' ? route.query.q : '')
const categoryId = ref(null)
const onlyAvailable = ref(false)
const page = ref(0)

const categories = ref([])
const books = ref([])
const loading = ref(true)
const loadError = ref('')
const hasMore = ref(false)

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        const params = {
            skip: page.value * PAGE_SIZE,
            limit: PAGE_SIZE,
        }
        if (keyword.value.trim()) params.keyword = keyword.value.trim()
        if (categoryId.value) params.category_id = categoryId.value
        if (onlyAvailable.value) params.only_available = true

        const list = await getBooks(params)
        books.value = list
        hasMore.value = list.length === PAGE_SIZE
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

function search() {
    page.value = 0
    router.replace({ query: keyword.value.trim() ? { q: keyword.value.trim() } : {} })
    load()
}

function resetFilters() {
    keyword.value = ''
    categoryId.value = null
    onlyAvailable.value = false
    search()
}

watch([categoryId, onlyAvailable], search)
watch(page, load)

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
                <h1 class="page-title">馆藏检索</h1>
                <p class="page-sub">按书名、作者或 ISBN 搜索，支持分类与可借状态筛选</p>
            </div>
        </header>

        <!-- 筛选栏 -->
        <div class="filter-bar">
            <div class="search-box">
                <AppIcon name="search" :size="15" class="search-icon" />
                <input
                    v-model="keyword"
                    class="search-input"
                    type="search"
                    placeholder="搜索书名、作者、ISBN…"
                    @keyup.enter="search"
                />
            </div>

            <select v-model="categoryId" class="select-input" aria-label="按分类筛选">
                <option :value="null">全部分类</option>
                <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
            </select>

            <label class="check">
                <input v-model="onlyAvailable" type="checkbox" />
                只看可借
            </label>

            <button class="btn btn-primary" @click="search">搜索</button>
            <button class="btn btn-text" @click="resetFilters">重置</button>
        </div>

        <div v-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <!-- 结果网格 -->
        <div v-if="loading" class="book-grid">
            <div v-for="i in 8" :key="i" class="skel" style="height: 196px" />
        </div>

        <EmptyState
            v-else-if="books.length === 0"
            icon="search"
            title="没有找到匹配的图书"
            tip="换个关键词试试，或清除筛选条件"
        >
            <button class="btn btn-outline" @click="resetFilters">清除筛选</button>
        </EmptyState>

        <div v-else class="book-grid">
            <RouterLink
                v-for="book in books"
                :key="book.id"
                :to="`/books/${book.id}`"
                class="book-card"
            >
                <div class="book-top">
                    <BookCover :title="book.title" :size="52" :seed="book.id" />
                    <span
                        class="pill"
                        :class="book.available_copies > 0 ? 'positive' : 'neutral'"
                    >
                        {{ book.available_copies > 0 ? `可借 ${book.available_copies}` : '已借完' }}
                    </span>
                </div>
                <div class="book-title">{{ book.title }}</div>
                <div class="book-author">{{ book.author }}</div>
                <div class="book-foot">
                    <span class="book-isbn num">ISBN {{ book.isbn }}</span>
                    <span v-if="book.publisher" class="book-pub">{{ book.publisher }}</span>
                </div>
            </RouterLink>
        </div>

        <!-- 翻页 -->
        <div v-if="!loading && (page > 0 || hasMore)" class="pager">
            <button class="btn btn-outline" :disabled="page === 0" @click="page--">上一页</button>
            <span class="page-indicator num">第 {{ page + 1 }} 页</span>
            <button class="btn btn-outline" :disabled="!hasMore" @click="page++">下一页</button>
        </div>
    </div>
</template>

<style scoped>
.filter-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: var(--gap);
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

.select-input {
    height: 36px;
    padding: 0 10px;
    border: 1px solid var(--control);
    border-radius: var(--radius-control);
    font-family: inherit;
    font-size: var(--fs-body);
    background: var(--surface);
    color: var(--text);
}

.check {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: var(--fs-body);
    color: var(--muted);
    cursor: pointer;
    user-select: none;
}

.book-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
}

.book-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-card);
    padding: 18px;
    color: var(--text);
    display: flex;
    flex-direction: column;
    gap: 8px;
    transition:
        border-color 0.12s ease,
        transform 0.12s ease;
}

.book-card:hover {
    border-color: var(--accent);
    transform: translateY(-2px);
}

.book-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
}

.book-title {
    font-size: 15px;
    font-weight: 600;
    line-height: 1.35;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    min-height: 2.7em;
}

.book-author {
    font-size: var(--fs-small);
    color: var(--muted);
}

.book-foot {
    margin-top: auto;
    display: flex;
    justify-content: space-between;
    gap: 8px;
    font-size: var(--fs-small);
    color: var(--faint);
}

.book-pub {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.pager {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    margin-top: 28px;
}

.page-indicator {
    font-size: var(--fs-body);
    color: var(--muted);
}

@media (max-width: 640px) {
    .search-box {
        width: 100%;
    }
}
</style>
