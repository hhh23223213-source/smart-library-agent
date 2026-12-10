<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { createCategory, deleteCategory, getCategories } from '../api/categories'

const categories = ref([])
const loading = ref(false)
const form = reactive({ name: '', description: '' })

async function load() {
  loading.value = true
  try {
    categories.value = await getCategories()
  } finally {
    loading.value = false
  }
}

async function handleCreate() {
  if (!form.name.trim()) {
    ElMessage.warning('请填写分类名称')
    return
  }

  try {
    await createCategory({ name: form.name.trim(), description: form.description || null })
    ElMessage.success('分类已创建')
    form.name = ''
    form.description = ''
    await load()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定删除分类「${row.name}」吗？`, '确认', { type: 'warning' })
  } catch {
    return
  }

  try {
    await deleteCategory(row.id)
    ElMessage.success('已删除')
    await load()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '删除失败')
  }
}

onMounted(load)
</script>

<template>
  <div class="page">
    <h2>图书分类</h2>

    <el-card class="mb">
      <template #header>新增分类</template>
      <el-form inline>
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="如：文学" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="form.description" placeholder="可选" />
        </el-form-item>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </el-form>
    </el-card>

    <el-card>
      <template #header>分类列表</template>
      <el-table :data="categories" v-loading="loading" border>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="description" label="说明" />
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button size="small" text type="danger" @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.page { padding: 24px; }
.mb { margin-bottom: 18px; }
</style>