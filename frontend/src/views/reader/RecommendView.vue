<script setup>
import { computed, onMounted, ref } from 'vue'

import { getRecommendations } from '../../api/recommend'
import { errMsg, isEndpointMissing } from '../../api/http'
import BookCover from '../../components/BookCover.vue'
import EmptyState from '../../components/EmptyState.vue'
import OfflineState from '../../components/OfflineState.vue'
import AppIcon from '../../components/AppIcon.vue'

/**
 * 双路个性化推荐：内容通道 + 行为通道融合重排（设计文档第 8 章）。
 * 后端未上线时展示算法原理占位，避免误以为接口可用。
 */
const loading = ref(true)
const offline = ref(false)
const loadError = ref('')
const items = ref([])

// 归一化到 0-100 的分数，用于进度条展示
const norm = (v) => {
    const n = Number(v)
    if (Number.isNaN(n)) return 0
    return Math.max(0, Math.min(100, Math.round(n * 100)))
}

const list = computed(() =>
    items.value.map((it) => {
        const book = it.book || it
        return {
            ...it,
            book,
            content: norm(it.content_score),
            behavior: norm(it.behavior_score),
            final: norm(it.final_score),
        }
    }),
)

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        items.value = await getRecommendations()
    } catch (e) {
        if (isEndpointMissing(e)) {
            offline.value = true
        } else {
            loadError.value = errMsg(e)
        }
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
                <h1 class="page-title">为你推荐</h1>
                <p class="page-sub">内容相似 + 行为画像，双路融合后为你排序</p>
            </div>
        </header>

        <div v-if="loading" class="rec-grid">
            <div v-for="i in 6" :key="i" class="skel" style="height: 220px" />
        </div>

        <div v-else-if="offline" class="offline-wrap">
            <OfflineState
                icon="spark"
                title="推荐算法模块建设中"
                tip="双路推荐后端尚未上线。上线后将展示：内容通道（jieba 分词 + TF-IDF + 余弦相似度）与行为通道（分类/标签/借阅历史/馆藏热度加权），归一化后按 alpha=0.5 融合重排，并为每本书给出可核验的推荐理由。"
                endpoint="GET /api/v1/recommendations"
            />
        </div>

        <div v-else-if="loadError" class="error-block">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <EmptyState
            v-else-if="list.length === 0"
            icon="spark"
            title="暂无推荐结果"
            tip="先借阅或浏览一些图书，积累兴趣画像后，推荐会更精准"
        />

        <div v-else class="rec-grid">
            <article v-for="item in list" :key="item.book.id" class="rec-card">
                <div class="rec-head">
                    <BookCover :title="item.book.title" :size="52" :seed="item.book.id" />
                    <div class="rec-meta">
                        <RouterLink :to="`/books/${item.book.id}`" class="rec-title">
                            {{ item.book.title }}
                        </RouterLink>
                        <span class="rec-author">{{ item.book.author }}</span>
                    </div>
                    <span class="num rec-score">{{ (item.final / 100).toFixed(2) }}</span>
                </div>

                <div class="score-row">
                    <span class="score-label">内容相似</span>
                    <div class="score-track">
                        <div class="score-fill" :style="{ width: item.content + '%' }" />
                    </div>
                    <span class="num score-val">{{ item.content }}%</span>
                </div>
                <div class="score-row">
                    <span class="score-label">行为匹配</span>
                    <div class="score-track">
                        <div class="score-fill soft" :style="{ width: item.behavior + '%' }" />
                    </div>
                    <span class="num score-val">{{ item.behavior }}%</span>
                </div>

                <p class="rec-reason">
                    <AppIcon name="info" :size="13" style="color: var(--faint); flex: none" />
                    {{ item.reason || '暂无推荐理由' }}
                </p>
            </article>
        </div>
    </div>
</template>

<style scoped>
.offline-wrap {
    max-width: 720px;
}

.rec-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 16px;
}

.rec-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-card);
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.rec-head {
    display: flex;
    align-items: flex-start;
    gap: 14px;
}

.rec-meta {
    flex: 1;
    min-width: 0;
}

.rec-title {
    font-weight: 600;
    color: var(--text);
    display: block;
    line-height: 1.35;
}

.rec-title:hover {
    color: var(--accent-deep);
}

.rec-author {
    font-size: var(--fs-small);
    color: var(--muted);
}

.rec-score {
    font-size: 20px;
    font-weight: 600;
    color: var(--accent);
    flex: none;
}

.score-row {
    display: flex;
    align-items: center;
    gap: 10px;
}

.score-label {
    width: 64px;
    flex: none;
    font-size: var(--fs-small);
    color: var(--muted);
}

.score-track {
    flex: 1;
    height: 6px;
    background: var(--raised);
    border-radius: 999px;
    overflow: hidden;
}

.score-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 999px;
}

.score-fill.soft {
    background: var(--chart-3);
}

.score-val {
    width: 40px;
    flex: none;
    text-align: right;
    font-size: var(--fs-small);
    color: var(--muted);
}

.rec-reason {
    display: flex;
    gap: 6px;
    align-items: flex-start;
    font-size: var(--fs-small);
    color: var(--muted);
    line-height: 1.5;
    margin-top: 2px;
}
</style>
