<script setup>
import AppIcon from './AppIcon.vue'

defineProps({
    icon: { type: String, default: 'box' },
    title: { type: String, required: true },
    tip: { type: String, default: '' },
})
</script>

<template>
    <div class="empty-block">
        <AppIcon :name="icon" :size="22" style="color: var(--control)" />
        <div>{{ title }}</div>
        <div v-if="tip" class="empty-tip">{{ tip }}</div>
        <slot />
    </div>
</template>
