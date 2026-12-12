<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'

import { useAuthStore } from '../stores/auth'
import AppIcon from '../components/AppIcon.vue'

/**
 * Open plane 外壳：侧边栏落在页面底色上，一条发丝线分隔，
 * 无顶栏；激活导航为品牌蓝浅底深字（accent-ladder 的核心动作）。
 */
const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const { user, isAdmin } = storeToRefs(auth)

const menuOpen = ref(false)

const readerNav = [
    { name: 'home', label: '我的首页', icon: 'home' },
    { name: 'books', label: '馆藏检索', icon: 'stack' },
    { name: 'my-borrows', label: '我的借阅', icon: 'borrow' },
    { name: 'recommend', label: '为你推荐', icon: 'spark' },
    { name: 'agent', label: 'AI 助手', icon: 'agent' },
    { name: 'profile', label: '个人中心', icon: 'user' },
]

const adminNav = [
    { name: 'admin-dashboard', label: '数据总览', icon: 'chart' },
    { name: 'admin-books', label: '图书管理', icon: 'stack' },
    { name: 'admin-borrows', label: '借阅管理', icon: 'borrow' },
    { name: 'admin-categories', label: '分类管理', icon: 'tag' },
    { name: 'admin-users', label: '用户管理', icon: 'users' },
]

const scope = computed(() => (isAdmin.value ? '管理端' : '读者端'))

const currentTitle = computed(() => route.meta?.title || '')

const avatarText = computed(() =>
    (user.value?.real_name || user.value?.username || '访').trim().charAt(0).toUpperCase(),
)

function go(name) {
    menuOpen.value = false
    router.push({ name })
}

function handleLogout() {
    auth.logout()
    router.push({ name: 'login' })
}
</script>

<template>
    <div class="shell">
        <!-- 手机端顶栏 -->
        <header class="mobile-bar">
            <button class="icon-btn" aria-label="打开菜单" @click="menuOpen = true">
                <AppIcon name="menu" :size="20" />
            </button>
            <span class="mobile-title">{{ currentTitle }}</span>
        </header>

        <!-- 遮罩（手机端抽屉） -->
        <div v-if="menuOpen" class="drawer-mask" @click="menuOpen = false" />

        <aside class="sidebar" :class="{ open: menuOpen }">
            <div class="brand">
                <span class="brand-mark" aria-hidden="true">
                    <AppIcon name="stack" :size="18" />
                </span>
                <div class="brand-text">
                    <span class="brand-name">智阅图书馆</span>
                    <span class="brand-scope">{{ scope }}</span>
                </div>
            </div>

            <nav class="nav">
                <template v-if="isAdmin">
                    <div class="nav-group">管理工作</div>
                    <button
                        v-for="item in adminNav"
                        :key="item.name"
                        class="nav-item"
                        :class="{ active: route.name === item.name }"
                        @click="go(item.name)"
                    >
                        <AppIcon :name="item.icon" :size="16" />
                        <span>{{ item.label }}</span>
                    </button>
                    <div class="nav-group">读者服务</div>
                </template>

                <button
                    v-for="item in readerNav"
                    :key="item.name"
                    class="nav-item"
                    :class="{ active: route.name === item.name }"
                    @click="go(item.name)"
                >
                    <AppIcon :name="item.icon" :size="16" />
                    <span>{{ item.label }}</span>
                </button>
            </nav>

            <div class="user-row">
                <span class="avatar" aria-hidden="true">{{ avatarText }}</span>
                <div class="user-meta">
                    <span class="user-name">{{ user?.real_name || user?.username }}</span>
                    <span class="user-role">{{ isAdmin ? '管理员' : '读者' }}</span>
                </div>
                <button class="icon-btn" title="退出登录" @click="handleLogout">
                    <AppIcon name="logout" :size="16" />
                </button>
            </div>
        </aside>

        <main class="canvas">
            <slot />
        </main>
    </div>
</template>

<style scoped>
.shell {
    display: flex;
    min-height: 100vh;
}

/* ---------- 侧边栏 ---------- */
.sidebar {
    width: var(--sidebar-width);
    flex: none;
    display: flex;
    flex-direction: column;
    border-right: 1px solid var(--border);
    background: var(--ground);
    position: sticky;
    top: 0;
    height: 100vh;
}

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 20px 18px 16px;
}

.brand-mark {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    background: var(--accent);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex: none;
}

.brand-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
}

.brand-name {
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.01em;
}

.brand-scope {
    font-size: var(--fs-small);
    color: var(--faint);
}

.nav {
    flex: 1;
    overflow-y: auto;
    padding: 8px 12px;
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.nav-group {
    font-size: var(--fs-small);
    color: var(--faint);
    padding: 22px 8px 6px;
}

.nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    height: var(--nav-row);
    padding: 0 10px;
    border: none;
    background: transparent;
    border-radius: 8px;
    color: var(--muted);
    font-size: var(--fs-body);
    cursor: pointer;
    text-align: left;
    transition:
        background 0.12s ease,
        color 0.12s ease;
}

.nav-item:hover {
    background: var(--active);
    color: var(--text);
}

.nav-item.active {
    background: var(--accent-soft);
    color: var(--accent-ink);
    font-weight: 500;
}

.nav-item.active :deep(svg) {
    color: var(--accent);
}

.user-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 14px 16px;
    border-top: 1px solid var(--border);
}

.avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: var(--accent-track);
    color: var(--accent-ink);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 600;
    flex: none;
}

.user-meta {
    display: flex;
    flex-direction: column;
    min-width: 0;
    flex: 1;
}

.user-name {
    font-size: var(--fs-body);
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.user-role {
    font-size: var(--fs-small);
    color: var(--faint);
}

.icon-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border: none;
    background: transparent;
    border-radius: var(--radius-control);
    color: var(--muted);
    cursor: pointer;
    transition:
        background 0.12s ease,
        color 0.12s ease;
}

.icon-btn:hover {
    background: var(--active);
    color: var(--text);
}

/* ---------- 内容画布 ---------- */
.canvas {
    flex: 1;
    min-width: 0;
    padding: 32px 28px 64px;
}

/* ---------- 手机端 ---------- */
.mobile-bar {
    display: none;
}

.drawer-mask {
    display: none;
}

@media (max-width: 768px) {
    .shell {
        flex-direction: column;
    }

    .mobile-bar {
        display: flex;
        align-items: center;
        gap: 12px;
        height: 48px;
        padding: 0 16px;
        background: var(--surface);
        border-bottom: 1px solid var(--border);
        position: sticky;
        top: 0;
        z-index: 30;
    }

    .mobile-title {
        font-size: 15px;
        font-weight: 600;
    }

    .sidebar {
        position: fixed;
        inset: 0 auto 0 0;
        z-index: 40;
        width: 264px;
        background: var(--surface);
        transform: translateX(-100%);
        transition: transform 0.18s ease;
    }

    .sidebar.open {
        transform: translateX(0);
    }

    .drawer-mask {
        display: block;
        position: fixed;
        inset: 0;
        z-index: 35;
        background: rgba(15, 23, 42, 0.35);
    }

    .canvas {
        padding: 20px 16px 48px;
    }
}
</style>
