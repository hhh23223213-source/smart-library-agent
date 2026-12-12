<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { getAllBorrows, returnBorrow } from '../../api/borrows'
import { errMsg } from '../../api/http'
import { borrowState, dueText, fmtDate, fmtDateTime } from '../../utils/format'
import StatusPill from '../../components/StatusPill.vue'
import EmptyState from '../../components/EmptyState.vue'

const tab = ref('all') // all | active | overdue | returned
const records = ref([])
const loading = ref(true)
const loadError = ref('')

const filtered = computed(() => {
    if (tab.value === 'active') return records.value.filter((r) => r.status !== 'returned')
    if (tab.value === 'overdue')
        return records.value.filter((r) => borrowState(r) === 'overdue')
    if (tab.value === 'returned') return records.value.filter((r) => r.status === 'returned')
    return records.value
})

const counts = computed(() => ({
    all: records.value.length,
    active: records.value.filter((r) => r.status !== 'returned').length,
    overdue: records.value.filter((r) => borrowState(r) === 'overdue').length,
    returned: records.value.filter((r) => r.status === 'returned').length,
}))

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        records.value = await getAllBorrows()
    } catch (e) {
        loadError.value = errMsg(e)
    } finally {
        loading.value = false
    }
}

async function handleReturn(record) {
    try {
        await ElMessageBox.confirm(
            `代读者归还《${record.book_title}》？归还将释放馆藏副本。`,
            '归还确认',
            { confirmButtonText: '确认归还', cancelButtonText: '取消', type: 'warning' },
        )
    } catch {
        return
    }
    try {
        await returnBorrow(record.id)
        ElMessage.success('归还成功')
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
                <h1 class="page-title">借阅管理</h1>
                <p class="page-sub">全部借阅记录与逾期催还</p>
            </div>
        </header>

        <div class="tabs" role="tablist">
            <button
                v-for="t in [
                    { key: 'all', label: `全部 ${counts.all}` },
                    { key: 'active', label: `在借 ${counts.active}` },
                    { key: 'overdue', label: `逾期 ${counts.overdue}` },
                    { key: 'returned', label: `已归还 ${counts.returned}` },
                ]"
                :key="t.key"
                class="tab"
                :class="{ active: tab === t.key }"
                role="tab"
                @click="tab = t.key"
            >
                {{ t.label }}
            </button>
        </div>

        <div v-if="loadError" class="error-block" style="margin-top: var(--gap)">
            <span>{{ loadError }}</span>
            <button class="btn btn-outline" @click="load">重试</button>
        </div>

        <div v-if="loading" class="skel-list" style="margin-top: var(--gap)">
            <div v-for="i in 5" :key="i" class="skel" style="height: 56px" />
        </div>

        <EmptyState
            v-else-if="filtered.length === 0"
            icon="borrow"
            title="没有匹配的借阅记录"
        />

        <div v-else class="card" style="margin-top: var(--gap); padding: 0">
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="padding-left: 20px">图书</th>
                        <th>读者</th>
                        <th class="num">借出</th>
                        <th class="num">应还</th>
                        <th>状态</th>
                        <th class="num" style="padding-right: 20px">操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="r in filtered" :key="r.id">
                        <td style="padding-left: 20px">
                            <span class="cell-main">{{ r.book_title || '—' }}</span>
                            <div class="cell-sub num">{{ r.barcode || '' }}</div>
                        </td>
                        <td>
                            <span class="cell-main">{{ r.username || `用户 #${r.user_id}` }}</span>
                        </td>
                        <td class="num cell-sub">{{ fmtDate(r.borrow_date) }}</td>
                        <td class="num">
                            {{ fmtDate(r.due_date) }}
                            <div
                                v-if="r.status !== 'returned'"
                                class="cell-sub"
                                :class="{ 'due-over': borrowState(r) === 'overdue' }"
                            >
                                {{ dueText(r.due_date) }}
                            </div>
                        </td>
                        <td><StatusPill kind="borrow" :value="borrowState(r)" /></td>
                        <td class="num" style="padding-right: 20px">
                            <div class="row-actions">
                                <button
                                    v-if="r.status !== 'returned'"
                                    class="btn btn-text"
                                    @click="handleReturn(r)"
                                >
                                    归还
                                </button>
                                <span v-else class="cell-sub">{{ fmtDateTime(r.return_date) }}</span>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<style scoped>
.tabs {
    display: flex;
    gap: 24px;
    border-bottom: 1px solid var(--border);
}

.tab {
    padding: 0 2px 10px;
    border: none;
    background: none;
    font-size: var(--fs-body);
    font-weight: 500;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 2px solid transparent;
    margin-bottom: -1px;
}

.tab.active {
    color: var(--text);
    border-bottom-color: var(--accent);
}

.skel-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.due-over {
    color: var(--negative);
    font-weight: 500;
}

.row-actions {
    display: flex;
    justify-content: flex-end;
    gap: 4px;
}
</style>
