
<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getUsers, createUser } from '../api/users'

// 用户列表
const users = ref([])

// 加载状态
const loading = ref(false)

// 表单提交状态
const submitting = ref(false)

// 表单数据
const form = ref({
  username: '',
  password: '',
  real_name: '',
  email: '',
  phone: '',
  role: 'reader',
})

// 获取用户列表
async function loadUsers() {
  loading.value = true

  try {
    const response = await getUsers()
    users.value = response.data
  } catch (error) {
    ElMessage.error('获取用户列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 创建用户
async function handleCreateUser() {
  if (!form.value.username || !form.value.real_name|| !form.value.password) {
    ElMessage.warning('请填写用户名、真实姓名和初始密码')
    return
  }

  submitting.value = true

  try {
    await createUser(form.value)

    ElMessage.success('用户创建成功')

    form.value = {
      username: '',
      password: '',
      real_name: '',
      email: '',
      phone: '',
      role: 'reader'
    }

    await loadUsers()
  } catch (error) {
    ElMessage.error(
      error.response?.data?.detail || '创建用户失败'
    )
  } finally {
    submitting.value = false
  }
}

// 页面加载时获取数据
onMounted(() => {
  loadUsers()
})
</script>

<template>
  <div class="users-page">
    <h2>用户管理</h2>

    <el-card class="form-card">
      <template #header>
        <span>新增用户</span>
      </template>

      <el-form :model="form" label-width="90px">
        <el-form-item label="用户名">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名"
          />
        </el-form-item>

        <el-form-item label="初始密码">
          <el-input v-model="form.password" type="password" show-password placeholder="至少 6 位" />
        </el-form-item>

        <el-form-item label="真实姓名">
          <el-input
            v-model="form.real_name"
            placeholder="请输入真实姓名"
          />
        </el-form-item>

        <el-form-item label="邮箱">
          <el-input
            v-model="form.email"
            placeholder="请输入邮箱"
          />
        </el-form-item>

        <el-form-item label="联系电话">
          <el-input
            v-model="form.phone"
            placeholder="请输入联系电话"
          />
        </el-form-item>

        <el-form-item label="角色">
          <el-select v-model="form.role">
            <el-option label="普通读者" value="reader" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="submitting"
            @click="handleCreateUser"
          >
            创建用户
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <template #header>
        <div class="table-header">
          <span>用户列表</span>
          <el-button
            @click="loadUsers"
            :loading="loading"
          >
            刷新
          </el-button>
        </div>
      </template>

      <el-table
        :data="users"
        v-loading="loading"
        border
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="real_name" label="真实姓名" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="phone" label="联系电话" />
        <el-table-column prop="role" label="角色" />
        <el-table-column prop="is_active" label="状态">
          <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
              {{ scope.row.is_active ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.users-page {
  padding: 24px;
}

.form-card {
  margin-bottom: 20px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
