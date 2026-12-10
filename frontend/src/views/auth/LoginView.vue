<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useAuthStore } from '../../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const formRef = ref()

const form = reactive({ username: '', password: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    const user = await auth.login(form.username, form.password)
    ElMessage.success(`欢迎回来，${user.real_name}`)
    router.push(route.query.redirect || '/')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '登录失败，请检查账号密码')
  }
}
</script>

<template>
  <div class="login-page">
    <el-card class="login-card" shadow="always">
      <h2>智能图书馆管理系统</h2>
      <p class="sub">请使用读者或管理员账号登录</p>

      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            show-password
            @keyup.enter="handleSubmit"
          />
        </el-form-item>

        <el-button type="primary" class="submit" :loading="auth.loading" @click="handleSubmit">
          登录
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  background: #f5f7fa;
}

.login-card {
  width: 380px;
  border-radius: 12px;
}

.login-card h2 {
  margin: 0 0 6px;
  font-size: 20px;
  color: #303133;
}

.sub {
  margin: 0 0 20px;
  color: #909399;
  font-size: 13px;
}

.submit {
  width: 100%;
  margin-top: 6px;
}
</style>