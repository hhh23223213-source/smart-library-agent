<script setup>
import { getHealth } from '../api/health'
import { onMounted, ref } from 'vue'

const healthData=ref(null)
const isLoading = ref(false)
const errorMessage = ref('')

async function checkBackend() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    healthData.value = await getHealth()
    console.log('后端返回的数据:', healthData.value)
  }
  catch (error) {
    healthData.value = null

    if (error.response) {
      errorMessage.value='后端返回错误：HTTP${error.response.status}'
    }

    else if (error.code == 'ECONNABORTED') {
      errorMessage.value='请求超时，请检查后端服务'
    }

    else {
      errorMessage.value='无法连接后端：${error.message}'
    }
  console.error('请求失败:', error) 
  }

  finally {
    isLoading.value=false
  } 
}

onMounted(() => { checkBackend() })
</script>


<template>
  <main class ="page-container">
    <header class="page-header">
      <div class="brand">
        SMART LIBRARY AGENT
      </div>
      <h1>智能图书馆管理系统</h1>
      <p>
        基于 Agent 的智能图书推荐与管理系统
      </p>
    </header>

    <el-card class="health-card" shadow="hover">

      <template #header>
        <div class="card-header">
          <span>后端服务状态</span>

          <el-tag v-if="healthData" type="success">
            已连接
          </el-tag>
          
          <el-tag v-else-if="errorMessage" type="danger">
            连接失败
          </el-tag>

          <el-tag v-else type="info"> 
            检测中
          </el-tag>
          
        </div>
      </template>

      <div v-if="isLoading" class="loading">
          正在请求 FastAPI 后端服务...
      </div>

      <div v-else-if="healthData" class="success-content">
        <el-result 
        icon="success" 
        title="前后端通信成功"
        sub-title="Vue 已成功获取 FastAPI 返回的数据"/>

        <el-descriptions
        title="接口返回信息"
        :column="1"
        border>
        <el-descriptions-item label="运行状态">
          {{ healthData.status }}
        </el-descriptions-item>

        <el-descriptions-item label="服务名称">
          {{ healthData.service }}
        </el-descriptions-item>
        </el-descriptions>   
      </div>
      
      <el-alert 
      v-else-if="errorMessage"
      type="error"
      :title="errorMessage"
      :closable="false"
      show-icon
      />

      <div class="actions">
        <el-button
        type="primary"
        :loading="isLoading"
        @click="checkBackend"
        >
        重新检查后端
        </el-button>
      </div>

    </el-card>

    <footer class="page-footer">
      前端：Vue 3 + Vite + Element Plus
      <br>
      后端：Python + FastAPI
      <br>
      项目开发阶段：基础框架
    </footer>

  </main>
</template>


<style scoped>
/* 页面容器：控制整体布局和背景 */
.page-container {
  max-width: 1000px;    /* 页面最大宽度1000px，大屏不会拉太宽 */
  min-height: 100vh;    /* 最小高度占满整个浏览器窗口，撑满全屏 */
  margin: 0 auto;       /* 左右自动外边距，实现水平居中 */
  padding: 70px 24px;   /* 上下70px、左右24px内边距，内容不贴边 */
  box-sizing: border-box; /* 内边距算在总宽度内，不会超出1000px */
  background: #f5f7fa;  /* 浅灰背景，和白色卡片形成视觉对比 */
}

/* 页头：和下方卡片拉开距离 */
.page-header {
  margin-bottom: 32px;
}

/* 品牌标识：蓝色小字+字间距 */
.brand {
  color: #409eff;       /* Element Plus 主题蓝色 */
  font-size: 13px;
  font-weight: 700;     /* 加粗 */
  letter-spacing: 2px;  /* 字母间距，提升精致感 */
}

/* 主标题样式 */
.page-header h1 {
  margin: 15px 0 5px;
  font-size: 32px;
  color: #303133;       /* 深灰主文字色，比纯黑更柔和 */
}

/* 副标题：次要灰色文字 */
.page-header p {
  color: #909399;
}

/* 卡片：加大圆角 */
.health-card {
  border-radius: 12px;
}

/* 卡片头部：两端对齐布局 */
.card-header {
  display: flex;
  align-items: center;      /* 垂直居中 */
  justify-content: space-between; /* 左右两端对齐 */
  font-weight: 600;
}

/* 加载提示：居中灰色文字 */
.loading {
  padding: 30px 0;
  text-align: center;
  color: #909399;
}

/* 成功内容区：和下方按钮拉开距离 */
.success-content {
  margin-bottom: 20px;
}

/* 按钮区：顶部留白 */
.actions {
  margin-top: 24px;
}

/* 页脚：居中灰色小字 */
.page-footer {
  margin-top: 50px;
  text-align: center;
  line-height: 2;       /* 两倍行高，行与行更宽松 */
  color: #909399;
  font-size: 13px;
}
</style>