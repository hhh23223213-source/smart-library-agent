<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { getMyBorrows, renewBorrow } from '../../api/borrows'
import { getBooks } from '../../api/books'
import { errMsg } from '../../api/http'
import { borrowState, dueText, fmtDate } from '../../utils/format'
import AppIcon from '../../components/AppIcon.vue'
import BookCover from '../../components/BookCover.vue'
import StatusPill from '../../components/StatusPill.vue'
import EmptyState from '../../components/EmptyState.vue'

/**
 * 读者首页回答一个问题：「我借的书什么时候到期？」
 * 最大块给在借图书与到期提醒，其余块回答接下来做什么。
 */
const loading = ref(true)
const loadError = ref('')
const borrows = ref([])
const shelf = ref([])

const active = computed(() => borrows.value.filter((b) => b.status !== 'returned'))
const overdue = computed(() => active.value.filter((b) => borrowState(b) === 'overdue'))
const history = computed(() => borrows.value.filter((b) => b.status === 'returned'))

// 最紧急的一本排在最前，作为页面的一号发现
const sortedActive = computed(() =>
    [...active.value].sort((a, b) => new Date(a.due_date) - new Date(b.due_date)),
)

const finding = computed(() => {
    if (overdue.value.length > 0) return `${overdue.value.length} 本已逾期，请尽快归还`
    if (sortedActive.value.length > 0) {
        return `最近到期：《${sortedActive.value[0].book_title}》，${dueText(sortedActive.value[0].due_date)}`
    }
    return '当前没有在借图书，去馆藏检索挑一本吧'
})

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        const [my, latest] = await Promise.all([getMyBorrows(), getBooks({ limit: 6 })])
        borrows.value = my
        shelf.value = latest
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

async function handleRenew(record) {
    try {
        const updated = await renewBorrow(record.id)
        ElMessage.success(`续借成功，新到期日 ${fmtDate(updated.due_date)}`)
        await load()
    } catch (e) {
        ElMessage.error(errMsg(e))
    }
}

onMounted(load)
</script>

<template>
    <div class="home">
        <header class="page-head">
            <div>
                <h1 class="page-title">我的首页</h1>
                <p class="page-sub">{{ finding }}</p>
            </div>
            <RouterLink to="/books" class="btn btn-primary">
                <AppIcon name="search" :size="15" />
                去借书
            </RouterLink>
        </header>

        <div v-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <template v-else>
            <!-- KPI 分隔条 -->
            <section class="stat-strip" aria-label="借阅概览">
                <div class="stat-cell">
                    <div class="stat-label">在借图书</div>
                    <div v-if="loading" class="skel" style="width: 48px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num">{{ active.length }}</div>
                    <div class="stat-cap">最多同时借 5 本</div>
                </div>
                <div class="stat-cell">
                    <div class="stat-label">已逾期</div>
                    <div v-if="loading" class="skel" style="width: 48px; height: 28px; margin-top: 6px" />
                    <div
                        v-else
                        class="stat-value num"
                        :style="overdue.length ? 'color: var(--negative)' : ''"
                    >
                        {{ overdue.length }}
                    </div>
                    <div class="stat-cap">{{ overdue.length ? '请尽快归还' : '保持良好记录' }}</div>
                </div>
                <div class="stat-cell">
                    <div class="stat-label">累计借阅</div>
                    <div v-if="loading" class="skel" style="width: 48px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num">{{ borrows.length }}</div>
                    <div class="stat-cap">含已归还 {{ history.length }} 本</div>
                </div>
                <div class="stat-cell">
                    <div class="stat-label">还可借阅</div>
                    <div v-if="loading" class="skel" style="width: 48px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num">{{ Math.max(0, 5 - active.length) }}</div>
                    <div class="stat-cap">本</div>
                </div>
            </section>

            <div class="home-grid">
                <!-- 在借图书：页面最大块 -->
                <section class="card">
                    <div class="card-head">
                        <h2 class="card-title">在借图书</h2>
                        <RouterLink to="/my-borrows" class="note link">查看全部借阅记录</RouterLink>
                    </div>

                    <div v-if="loading" class="row-skel">
                        <div v-for="i in 3" :key="i" class="skel" style="height: 64px" />
                    </div>

                    <EmptyState
                        v-else-if="sortedActive.length === 0"
                        icon="stack"
                        title="当前没有在借图书"
                        tip="到馆藏检索找到喜欢的书，即可在线借阅"
                    />

                    <ul v-else class="borrow-list">
                        <li v-for="record in sortedActive" :key="record.id" class="borrow-item">
                            <BookCover :title="record.book_title || '书'" :size="40" :seed="record.id" />
                            <div class="borrow-meta">
                                <RouterLink :to="`/books/${record.book_copy_id}`" class="borrow-title">
                                    {{ record.book_title }}
                                </RouterLink>
                                <span class="borrow-sub">
                                    应还 {{ fmtDate(record.due_date) }} ·
                                    <span
                                        :class="{
                                            'due-over': borrowState(record) === 'overdue',
                                            'due-soon': borrowState(record) === 'borrowed',
                                        }"
                                    >
                                        {{ dueText(record.due_date) }}
                                    </span>
                                </span>
                            </div>
                            <StatusPill kind="borrow" :value="borrowState(record)" />
                            <button
                                class="btn btn-outline btn-sm"
                                :disabled="record.renew_count >= 2"
                                :title="record.renew_count >= 2 ? '已达续借上限' : '续借一次'"
                                @click="handleRenew(record)"
                            >
                                续借
                            </button>
                        </li>
                    </ul>
                </section>

                <!-- 侧栏：馆藏速览 -->
                <aside class="rail">
                    <h2 class="rail-title">馆藏速览</h2>
                    <div class="card rail-card">
                        <div v-if="loading" class="row-skel">
                            <div v-for="i in 4" :key="i" class="skel" style="height: 52px" />
                        </div>
                        <ul v-else class="shelf-list">
                            <li v-for="book in shelf" :key="book.id">
                                <RouterLink :to="`/books/${book.id}`" class="shelf-item">
                                    <BookCover :title="book.title" :size="34" :seed="book.id" />
                                    <div class="shelf-meta">
                                        <span class="shelf-title">{{ book.title }}</span>
                                        <span class="shelf-sub">{{ book.author }}</span>
                                    </div>
                                    <span
                                        class="num shelf-count"
                                        :class="{ empty: book.available_copies === 0 }"
                                    >
                                        {{ book.available_copies > 0 ? `可借 ${book.available_copies}` : '已借完' }}
                                    </span>
                                </RouterLink>
                            </li>
                        </ul>
                        <RouterLink to="/books" class="btn btn-outline btn-block" style="margin-top: 12px">
                            浏览全部馆藏
                        </RouterLink>
                    </div>

                    <h2 class="rail-title">智能服务</h2>
                    <div class="card rail-card service-card">
                        <RouterLink to="/recommend" class="service-item">
                            <AppIcon name="spark" :size="16" style="color: var(--accent)" />
                            <div>
                                <div class="service-name">为你推荐</div>
                                <div class="service-sub">双路算法：内容相似 + 行为画像</div>
                            </div>
                            <AppIcon name="chevronRight" :size="14" style="color: var(--control)" />
                        </RouterLink>
                        <RouterLink to="/agent" class="service-item">
                            <AppIcon name="agent" :size="16" style="color: var(--accent)" />
                            <div>
                                <div class="service-name">AI 助手</div>
                                <div class="service-sub">对话查书，一句话发起借还</div>
                            </div>
                            <AppIcon name="chevronRight" :size="14" style="color: var(--control)" />
                        </RouterLink>
                    </div>
                </aside>
            </div>
        </template>
    </div>
</template>

<style scoped>
.home-grid {
    display: grid;
    grid-template-columns: 1fr 340px;
    gap: var(--gap);
    margin-top: var(--gap);
    align-items: start;
}

.link {
    color: var(--accent-deep);
}

.borrow-list {
    list-style: none;
    margin: 0;
    padding: 0;
}

.borrow-item {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px 0;
    border-top: 1px solid var(--rule);
}

.borrow-item:first-child {
    border-top: none;
    padding-top: 0;
}

.borrow-meta {
    flex: 1;
    min-width: 0;
}

.borrow-title {
    font-weight: 500;
    color: var(--text);
    display: block;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.borrow-title:hover {
    color: var(--accent-deep);
}

.borrow-sub {
    font-size: var(--fs-small);
    color: var(--muted);
}

.due-over {
    color: var(--negative);
    font-weight: 500;
}

.btn-sm {
    height: 30px;
    padding: 0 12px;
    font-size: 13px;
}

.row-skel {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.rail-title {
    font-size: var(--fs-section);
    font-weight: 600;
    margin: 0 0 8px;
}

.rail-card {
    margin-bottom: 24px;
}

.shelf-list {
    list-style: none;
    margin: 0;
    padding: 0;
}

.shelf-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 9px 0;
    border-top: 1px solid var(--rule);
    color: var(--text);
}

.shelf-list li:first-child .shelf-item {
    border-top: none;
}

.shelf-meta {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
}

.shelf-title {
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.shelf-sub {
    font-size: var(--fs-small);
    color: var(--muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.shelf-count {
    font-size: var(--fs-small);
    color: var(--positive);
    flex: none;
}

.shelf-count.empty {
    color: var(--faint);
}

.service-card {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.service-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 8px;
    border-radius: var(--radius-control);
    color: var(--text);
    transition: background 0.12s ease;
}

.service-item:hover {
    background: var(--accent-soft);
}

.service-item > div {
    flex: 1;
}

.service-name {
    font-weight: 500;
}

.service-sub {
    font-size: var(--fs-small);
    color: var(--muted);
}

@media (max-width: 1000px) {
    .home-grid {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 640px) {
    .stat-strip {
        grid-auto-flow: row;
        grid-template-columns: 1fr 1fr;
    }

    .stat-cell + .stat-cell {
        border-left: none;
    }

    .stat-cell:nth-child(even) {
        border-left: 1px solid var(--rule);
    }

    .stat-cell:nth-child(n + 3) {
        border-top: 1px solid var(--rule);
    }
}
</style>
