<script setup>
import AppIcon from './AppIcon.vue'

/**
 * 后端模块未上线时的统一占位：
 * 说明能力已在前端就绪、等待对应后端接口，给出接口契约方便联调。
 */
defineProps({
    icon: { type: String, default: 'agent' },
    title: { type: String, default: '该模块正在建设中' },
    tip: { type: String, default: '' },
    endpoint: { type: String, default: '' },
})
</script>

<template>
    <div class="offline-block">
        <AppIcon :name="icon" :size="26" style="color: var(--accent)" />
        <div class="offline-title">{{ title }}</div>
        <div v-if="tip" class="offline-tip">{{ tip }}</div>
        <div v-if="endpoint" class="offline-tip">联调接口：<code>{{ endpoint }}</code></div>
        <slot />
    </div>
</template>
