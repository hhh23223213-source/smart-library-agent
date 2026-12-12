<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { getMyBorrows, returnBorrow, renewBorrow } from '../../api/borrows'
import { errMsg } from '../../api/http'
import { borrowState, dueText, fmtDate, fmtDateTime } from '../../utils/format'
import StatusPill from '../../components/StatusPill.vue'
import EmptyState from '../../components/EmptyState.vue'

/**
 * 我的借阅：在借 / 已归还 / 全部 三个视角，续借与归还直接触发。
 */
const tab = ref('active') // active | returned | all
const records = ref([])
const loading = ref(true)
const loadError = ref('')

const filtered = computed(() => {
    if (tab.value === 'active') return records.value.filter((r) => r.status !== 'returned')
    if (tab.value === 'returned') return records.value.filter((r) => r.status === 'returned')
    return records.value
})

const counts = computed(() => ({
    active: records.value.filter((r) => r.status !== 'returned').length,
    returned: records.value.filter((r) => r.status === 'returned').length,
    all: records.value.length,
}))

async function load() {
    loading.value = true
    loadError.value = ''
    try {
        records.value = await getMyBorrows()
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

async function handleReturn(record) {
    try {
        await ElMessageBox.confirm(
            `确定归还《${record.book_title}》吗？归还将释放该馆藏副本。`,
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
                <h1 class="page-title">我的借阅</h1>
                <p class="page-sub">在借图书的到期时间、续借与归还都在这里</p>
            </div>
        </header>

        <div class="tabs" role="tablist">
            <button
                v-for="t in [
                    { key: 'active', label: `在借中 ${counts.active}` },
                    { key: 'returned', label: `已归还 ${counts.returned}` },
                    { key: 'all', label: `全部 ${counts.all}` },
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
            <div v-for="i in 4" :key="i" class="skel" style="height: 56px" />
        </div>

        <EmptyState
            v-else-if="filtered.length === 0"
            icon="borrow"
            title="这里还没有借阅记录"
            :tip="
                tab === 'active'
                    ? '到馆藏检索找到喜欢的书，即可在线借阅'
                    : '归还或借阅后，记录会显示在这里'
            "
        />

        <div v-else class="card" style="margin-top: var(--gap); padding: 0">
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="padding-left: 20px">图书</th>
                        <th>条码</th>
                        <th>借出时间</th>
                        <th>应还时间</th>
                        <th>状态</th>
                        <th class="num" style="padding-right: 20px">操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="record in filtered" :key="record.id">
                        <td style="padding-left: 20px">
                            <span class="cell-main">{{ record.book_title || '—' }}</span>
                            <div class="cell-sub">{{ record.barcode || '' }}</div>
                        </td>
                        <td class="num">{{ record.barcode || '—' }}</td>
                        <td class="num">{{ fmtDate(record.borrow_date) }}</td>
                        <td class="num">
                            {{ fmtDate(record.due_date) }}
                            <div
                                v-if="record.status !== 'returned'"
                                class="cell-sub"
                                :class="{ 'due-over': borrowState(record) === 'overdue' }"
                            >
                                {{ dueText(record.due_date) }}
                            </div>
                        </td>
                        <td><StatusPill kind="borrow" :value="borrowState(record)" /></td>
                        <td class="num" style="padding-right: 20px">
                            <div class="row-actions">
                                <button
                                    v-if="record.status !== 'returned'"
                                    class="btn btn-text"
                                    :disabled="record.renew_count >= 2"
                                    @click="handleRenew(record)"
                                >
                                    续借{{ record.renew_count ? `(${record.renew_count}/2)` : '' }}
                                </button>
                                <button
                                    v-if="record.status !== 'returned'"
                                    class="btn btn-text"
                                    @click="handleReturn(record)"
                                >
                                    归还
                                </button>
                                <span v-if="record.status === 'returned'" class="cell-sub">
                                    {{ fmtDateTime(record.return_date) }}
                                </span>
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
