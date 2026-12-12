import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const routes = [
    {
        path: '/login',
        name: 'login',
        component: () => import('../views/auth/LoginView.vue'),
        meta: { public: true, title: '登录' },
    },
    {
        path: '/register',
        name: 'register',
        component: () => import('../views/auth/RegisterView.vue'),
        meta: { public: true, title: '注册' },
    },
    {
        path: '/',
        component: () => import('../layouts/ShellView.vue'),
        children: [
            {
                path: '',
                name: 'home',
                component: () => import('../views/reader/HomeView.vue'),
                meta: { title: '我的首页' },
            },
            {
                path: 'books',
                name: 'books',
                component: () => import('../views/reader/BooksView.vue'),
                meta: { title: '馆藏检索' },
            },
            {
                path: 'books/:id',
                name: 'book-detail',
                component: () => import('../views/reader/BookDetailView.vue'),
                meta: { title: '图书详情' },
            },
            {
                path: 'my-borrows',
                name: 'my-borrows',
                component: () => import('../views/reader/MyBorrowsView.vue'),
                meta: { title: '我的借阅' },
            },
            {
                path: 'recommend',
                name: 'recommend',
                component: () => import('../views/reader/RecommendView.vue'),
                meta: { title: '为你推荐' },
            },
            {
                path: 'agent',
                name: 'agent',
                component: () => import('../views/reader/AgentView.vue'),
                meta: { title: 'AI 助手' },
            },
            {
                path: 'profile',
                name: 'profile',
                component: () => import('../views/reader/ProfileView.vue'),
                meta: { title: '个人中心' },
            },
            {
                path: 'admin',
                name: 'admin-dashboard',
                component: () => import('../views/admin/DashboardView.vue'),
                meta: { title: '数据总览', requiresAdmin: true },
            },
            {
                path: 'admin/books',
                name: 'admin-books',
                component: () => import('../views/admin/AdminBooksView.vue'),
                meta: { title: '图书管理', requiresAdmin: true },
            },
            {
                path: 'admin/borrows',
                name: 'admin-borrows',
                component: () => import('../views/admin/AdminBorrowsView.vue'),
                meta: { title: '借阅管理', requiresAdmin: true },
            },
            {
                path: 'admin/categories',
                name: 'admin-categories',
                component: () => import('../views/admin/AdminCategoriesView.vue'),
                meta: { title: '分类管理', requiresAdmin: true },
            },
            {
                path: 'admin/users',
                name: 'admin-users',
                component: () => import('../views/admin/AdminUsersView.vue'),
                meta: { title: '用户管理', requiresAdmin: true },
            },
        ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes,
})

router.beforeEach(async (to) => {
    const auth = useAuthStore()

    if (to.meta.public) return true

    if (!auth.isLoggedIn) {
        return { name: 'login', query: { redirect: to.fullPath } }
    }

    // 刷新后 store 里没有 user，先用 token 换一次
    if (!auth.user) {
        await auth.loadUser()
        if (!auth.isLoggedIn) {
            return { name: 'login', query: { redirect: to.fullPath } }
        }
    }

    if (to.meta.requiresAdmin && !auth.isAdmin) {
        return { name: 'home' }
    }

    return true
})

router.afterEach((to) => {
    document.title = to.meta?.title ? `${to.meta.title} · 智阅图书馆` : '智阅图书馆'
})

export default router
