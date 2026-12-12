<script setup>
import { computed } from 'vue'

/**
 * 书目封面块：项目没有封面图，用品牌蓝的色阶 + 书名首字
 * 组成一致的平面图形语言（单一色相，不做多色）。
 */
const props = defineProps({
    title: { type: String, required: true },
    size: { type: Number, default: 44 },
    seed: { type: [Number, String], default: 0 },
})

const TINTS = [
    { bg: '#eff5ff', ink: '#1e3a8a' },
    { bg: '#dbeafe', ink: '#1d4ed8' },
    { bg: '#e0ecff', ink: '#1e40af' },
    { bg: '#eaf1fe', ink: '#2563eb' },
]

const tone = computed(() => {
    const n = String(props.seed)
    let h = 0
    for (let i = 0; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) % 997
    return TINTS[h % TINTS.length]
})

const initial = computed(() => (props.title || '书').trim().charAt(0))
</script>

<template>
    <div
        class="book-cover"
        :style="{
            width: size + 'px',
            height: Math.round(size * 1.32) + 'px',
            background: tone.bg,
            color: tone.ink,
            fontSize: Math.round(size * 0.42) + 'px',
        }"
        aria-hidden="true"
    >
        {{ initial }}
    </div>
</template>

<style scoped>
.book-cover {
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 3px;
    font-weight: 600;
    flex: none;
    user-select: none;
}
</style>
