<script setup>
import { computed, onMounted, ref } from 'vue'

import { getAllBorrows } from '../../api/borrows'
import { getBooks } from '../../api/books'
import { getCategories } from '../../api/categories'
import { errMsg } from '../../api/http'
import { fmtDate, borrowState } from '../../utils/format'
import AppIcon from '../../components/AppIcon.vue'
import EChart from '../../components/EChart.vue'
import EmptyState from '../../components/EmptyState.vue'

/**
 * 数据总览回答一个问题：「馆藏的借阅运行得怎么样？」
 * 数据全部来自现有真实接口（借阅记录 / 书目 / 分类），并如实标注来源。
 */
const loading = ref(true)
const loadError = ref('')
const borrows = ref([])
const books = ref([])
const categories = ref([])

const active = computed(() => borrows.value.filter((b) => b.status !== 'returned'))
const overdue = computed(() => active.value.filter((b) => borrowState(b) === 'overdue'))
const monthBorrows = computed(() => {
    const now = new Date()
    return borrows.value.filter((b) => {
        const d = new Date(b.borrow_date)
        return d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth()
    })
})

// 近 6 个月借阅趋势（按借出时间分桶）
const trend = computed(() => {
    const months = []
    const now = new Date()
    for (let i = 5; i >= 0; i--) {
        const d = new Date(now.getFullYear(), now.getMonth() - i, 1)
        months.push({ key: `${d.getFullYear()}-${d.getMonth() + 1}`, label: `${d.getMonth() + 1}月`, count: 0 })
    }
    borrows.value.forEach((b) => {
        const d = new Date(b.borrow_date)
        const key = `${d.getFullYear()}-${d.getMonth() + 1}`
        const hit = months.find((m) => m.key === key)
        if (hit) hit.count++
    })
    return months
})

const trendOption = computed(() => ({
    tooltip: { trigger: 'axis' },
    xAxis: {
        type: 'category',
        data: trend.value.map((m) => m.label),
        axisLine: { lineStyle: { color: '#e2e8f0' } },
        axisTick: { show: false },
        axisLabel: { color: '#64748b', fontSize: 12 },
    },
    yAxis: {
        type: 'value',
        minInterval: 1,
        splitLine: { lineStyle: { color: '#eef2f7' } },
        axisLabel: { color: '#64748b', fontSize: 12 },
    },
    series: [
        {
            type: 'bar',
            data: trend.value.map((m) => m.count),
            itemStyle: { color: '#2563eb', borderRadius: [4, 4, 0, 0] },
            barMaxWidth: 36,
        },
    ],
}))

// 分类书目分布（基于已加载的前 100 册书目）
const categoryDist = computed(() => {
    const nameMap = Object.fromEntries(categories.value.map((c) => [c.id, c.name]))
    const counts = {}
    books.value.forEach((b) => {
        const name = nameMap[b.category_id] || '未分类'
        counts[name] = (counts[name] || 0) + 1
    })
    return Object.entries(counts)
        .map(([name, count]) => ({ name, count }))
        .sort((a, b) => b.count - a.count)
        .slice(0, 5)
})

const recent = computed(() =>
    [...borrows.value]
        .sort((a, b) => new Date(b.borrow_date) - new Date(a.borrow_date))
        .slice(0, 6),
)

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        const [b, bk, cat] = await Promise.all([
            getAllBorrows(),
            getBooks({ limit: 100 }),
            getCategories(),
        ])
        borrows.value = b
        books.value = bk
        categories.value = cat
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

onMounted(load)
</script>

<template>
    <div>
        <header class="page-head">
            <div>
                <h1 class="page-title">数据总览</h1>
                <p class="page-sub">
                    {{ active.length }} 本在借，{{ overdue.length }} 本已逾期
                    <span v-if="overdue.length" style="color: var(--negative)">· 需催还</span>
                </p>
            </div>
            <button class="btn btn-outline" @click="load">
                <AppIcon name="refresh" :size="15" />
                刷新
            </button>
        </header>

        <div v-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <template v-else>
            <section class="stat-strip" aria-label="借阅概览">
                <div class="stat-cell">
                    <div class="stat-label">在借图书</div>
                    <div v-if="loading" class="skel" style="width: 56px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num">{{ active.length }}</div>
                    <div class="stat-cap">当前未归还的借阅</div>
                </div>
                <div class="stat-cell">
                    <div class="stat-label">已逾期</div>
                    <div v-if="loading" class="skel" style="width: 56px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num" :style="overdue.length ? 'color: var(--negative)' : ''">
                        {{ overdue.length }}
                    </div>
                    <div class="stat-cap">超过应还日期</div>
                </div>
                <div class="stat-cell">
                    <div class="stat-label">本月借出</div>
                    <div v-if="loading" class="skel" style="width: 56px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num">{{ monthBorrows.length }}</div>
                    <div class="stat-cap">本自然月新增</div>
                </div>
                <div class="stat-cell">
                    <div class="stat-label">馆藏书目</div>
                    <div v-if="loading" class="skel" style="width: 56px; height: 28px; margin-top: 6px" />
                    <div v-else class="stat-value num">{{ books.length }}</div>
                    <div class="stat-cap">已加载书目（≤100）</div>
                </div>
            </section>

            <div class="dash-grid">
                <!-- 借阅趋势：最大块 -->
                <section class="card">
                    <div class="card-head">
                        <h2 class="card-title">借阅趋势</h2>
                        <span class="note">近 6 个月 · 按借出时间统计</span>
                    </div>
                    <EChart v-if="!loading" :option="trendOption" :height="240" />
                    <div v-else class="skel" style="height: 240px" />
                </section>

                <!-- 侧栏 -->
                <aside class="rail">
                    <section class="card">
                        <div class="card-head">
                            <h2 class="card-title">分类书目</h2>
                            <RouterLink to="/admin/categories" class="note link">管理分类</RouterLink>
                        </div>
                        <div v-if="loading" class="skel" style="height: 120px" />
                        <ul v-else class="cat-list">
                            <li v-for="c in categoryDist" :key="c.name" class="cat-row">
                                <span class="cat-name">{{ c.name }}</span>
                                <div class="cat-track">
                                    <div
                                        class="cat-fill"
                                        :style="{
                                            width:
                                                (c.count / Math.max(...categoryDist.map((x) => x.count), 1)) *
                                                    100 +
                                                '%',
                                        }"
                                    />
                                </div>
                                <span class="num cat-count">{{ c.count }}</span>
                            </li>
                        </ul>
                    </section>

                    <section class="card" style="margin-top: 16px">
                        <div class="card-head">
                            <h2 class="card-title">最近借阅</h2>
                            <RouterLink to="/admin/borrows" class="note link">查看全部</RouterLink>
                        </div>
                        <div v-if="loading" class="skel" style="height: 120px" />
                        <EmptyState
                            v-else-if="recent.length === 0"
                            icon="borrow"
                            title="暂无借阅记录"
                        />
                        <ul v-else class="recent-list">
                            <li v-for="r in recent" :key="r.id" class="recent-item">
                                <div class="recent-meta">
                                    <span class="recent-title">{{ r.book_title || '—' }}</span>
                                    <span class="recent-sub">{{ r.username || `用户 #${r.user_id}` }}</span>
                                </div>
                                <div class="recent-right">
                                    <span class="pill" :class="r.status === 'returned' ? 'neutral' : 'accent'">
                                        {{ r.status === 'returned' ? '已归还' : '在借' }}
                                    </span>
                                    <span class="num recent-date">{{ fmtDate(r.borrow_date) }}</span>
                                </div>
                            </li>
                        </ul>
                    </section>
                </aside>
            </div>
        </template>
    </div>
</template>

<style scoped>
.dash-grid {
    display: grid;
    grid-template-columns: 1fr 340px;
    gap: var(--gap);
    margin-top: var(--gap);
    align-items: start;
}

.link {
    color: var(--accent-deep);
}

.rail {
    display: flex;
    flex-direction: column;
}

.cat-list,
.recent-list {
    list-style: none;
    margin: 0;
    padding: 0;
}

.cat-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 0;
    border-top: 1px solid var(--rule);
}

.cat-row:first-child {
    border-top: none;
}

.cat-name {
    width: 88px;
    flex: none;
    font-size: var(--fs-body);
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.cat-track {
    flex: 1;
    height: 6px;
    background: var(--raised);
    border-radius: 999px;
    overflow: hidden;
}

.cat-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 999px;
}

.cat-count {
    width: 28px;
    text-align: right;
    font-size: var(--fs-small);
    color: var(--muted);
}

.recent-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 9px 0;
    border-top: 1px solid var(--rule);
}

.recent-item:first-child {
    border-top: none;
}

.recent-meta {
    flex: 1;
    min-width: 0;
}

.recent-title {
    font-weight: 500;
    display: block;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.recent-sub {
    font-size: var(--fs-small);
    color: var(--muted);
}

.recent-right {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 4px;
    flex: none;
}

.recent-date {
    font-size: var(--fs-small);
    color: var(--faint);
}

@media (max-width: 1000px) {
    .dash-grid {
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
