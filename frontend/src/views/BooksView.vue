<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { createBook, deleteBook, getBooks } from '../api/books'
import { getCategories } from '../api/categories'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()

const books = ref([])
const categories = ref([])
const loading = ref(false)
const keyword = ref('')

const dialogVisible = ref(false)
const form = reactive({
  isbn: '',
  title: '',
  author: '',
  publisher: '',
  category_id: null,
  description: '',
  copy_count: 1,
})

async function load() {
  loading.value = true
  try {
    books.value = await getBooks({ keyword: keyword.value || undefined })
  } finally {
    loading.value = false
  }
}

function openDialog() {
  Object.assign(form, {
    isbn: '', title: '', author: '', publisher: '',
    category_id: null, description: '', copy_count: 1,
  })
  dialogVisible.value = true
}

async function handleCreate() {
  if (!form.isbn || !form.title || !form.author) {
    ElMessage.warning('ISBN、书名、作者为必填')
    return
  }

  try {
    await createBook({ ...form, publisher: form.publisher || null })
    ElMessage.success('图书已入库')
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '入库失败')
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定删除《${row.title}》吗？`, '确认', { type: 'warning' })
  } catch {
    return
  }

  try {
    await deleteBook(row.id)
    ElMessage.success('已删除')
    await load()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '删除失败')
  }
}

onMounted(async () => {
  await load()
  categories.value = await getCategories()
})
</script>

<template>
  <div class="page">
    <div class="head">
      <h2>图书管理</h2>
      <div class="tools">
        <el-input v-model="keyword" placeholder="书名 / 作者 / ISBN" clearable class="search" @keyup.enter="load" />
        <el-button @click="load">搜索</el-button>
        <el-button v-if="auth.isAdmin" type="primary" @click="openDialog">新增图书</el-button>
      </div>
    </div>

    <el-table :data="books" v-loading="loading" border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="书名" />
      <el-table-column prop="author" label="作者" width="120" />
      <el-table-column prop="isbn" label="ISBN" width="150" />
      <el-table-column label="库存" width="110">
        <template #default="scope">
          <el-tag :type="scope.row.available_copies > 0 ? 'success' : 'info'">
            {{ scope.row.available_copies }} / {{ scope.row.total_copies }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column v-if="auth.isAdmin" label="操作" width="90">
        <template #default="scope">
          <el-button size="small" text type="danger" @click="handleDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增图书" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="ISBN">
          <el-input v-model="form.isbn" />
        </el-form-item>
        <el-form-item label="书名">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="作者">
          <el-input v-model="form.author" />
        </el-form-item>
        <el-form-item label="出版社">
          <el-input v-model="form.publisher" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category_id" clearable placeholder="可选">
            <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="副本数">
          <el-input-number v-model="form.copy_count" :min="1" :max="50" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page { padding: 24px; }
.head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
.head h2 { margin: 0; font-size: 20px; }
.tools { display: flex; gap: 10px; }
.search { width: 240px; }
</style>