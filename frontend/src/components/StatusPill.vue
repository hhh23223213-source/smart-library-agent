<script setup>
import { computed } from 'vue'

/**
 * 全站统一的状态标记：一行一个状态，浅底深字同色系。
 * kind: borrow / copy / user / generic
 */
const props = defineProps({
    kind: { type: String, default: 'generic' },
    value: { type: String, required: true },
})

const MAPS = {
    // 借阅记录状态
    borrow: {
        borrowed: { text: '借出中', tone: 'accent' },
        returned: { text: '已归还', tone: 'neutral' },
        overdue: { text: '已逾期', tone: 'negative' },
    },
    // 馆藏副本状态
    copy: {
        available: { text: '在架可借', tone: 'positive' },
        borrowed: { text: '已借出', tone: 'accent' },
        maintenance: { text: '维护中', tone: 'warning' },
        lost: { text: '遗失', tone: 'negative' },
    },
    user: {
        active: { text: '正常', tone: 'positive' },
        disabled: { text: '已禁用', tone: 'negative' },
        admin: { text: '管理员', tone: 'accent' },
        reader: { text: '读者', tone: 'neutral' },
    },
    generic: {},
}

const info = computed(() => {
    const hit = MAPS[props.kind]?.[props.value]
    return hit || { text: props.value, tone: 'neutral' }
})
</script>

<template>
    <span class="pill" :class="info.tone">{{ info.text }}</span>
</template>
