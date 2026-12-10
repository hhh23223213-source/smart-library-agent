<script setup>
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'

import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
const router = useRouter()
const { user, isLoggedIn, isAdmin } = storeToRefs(auth)

function handleLogout() {
  auth.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <header v-if="isLoggedIn" class="topbar">
    <RouterLink class="brand" to="/">智能图书馆</RouterLink>

    <nav>
      <RouterLink to="/books">图书</RouterLink>
      <RouterLink v-if="isAdmin" to="/categories">分类</RouterLink>
      <RouterLink v-if="isAdmin" to="/users">用户</RouterLink>
    </nav>

    <div class="right">
      <el-tag :type="isAdmin ? 'danger' : 'success'" size="small">
        {{ isAdmin ? '管理员' : '读者' }}
      </el-tag>
      <span class="name">{{ user?.real_name || user?.username }}</span>
      <el-button size="small" text @click="handleLogout">退出</el-button>
    </div>
  </header>

  <RouterView />
</template>

<style scoped>
.topbar {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 0 24px;
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
}

.brand {
  font-weight: 700;
  color: #409eff;
  text-decoration: none;
  letter-spacing: 1px;
}

nav {
  display: flex;
  gap: 18px;
}

nav a {
  color: #606266;
  text-decoration: none;
  font-size: 14px;
}

nav a.router-link-active {
  color: #409eff;
  font-weight: 600;
}

.right {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 10px;
}

.name {
  font-size: 13px;
  color: #606266;
}
</style>