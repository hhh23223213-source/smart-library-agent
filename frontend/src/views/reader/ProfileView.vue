<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { storeToRefs } from 'pinia'

import { useAuthStore } from '../../stores/auth'
import { getFaceSamples, enrollFace, deleteFaceSample } from '../../api/face'
import { getMyBorrows } from '../../api/borrows'
import { errMsg, isEndpointMissing } from '../../api/http'
import { fmtDate } from '../../utils/format'
import AppIcon from '../../components/AppIcon.vue'
import FaceCaptureDialog from '../../components/FaceCaptureDialog.vue'
import OfflineState from '../../components/OfflineState.vue'

/**
 * 个人中心：账号资料 + 人脸样本管理（采集授权、删除撤回）。
 */
const auth = useAuthStore()
const { user } = storeToRefs(auth)

const samples = ref([])
const faceLoading = ref(true)
const faceOffline = ref(false)
const captureOpen = ref(false)
const enrolling = ref(false)
const borrowCount = ref(null)

const avatarText = computed(() =>
    (user.value?.real_name || user.value?.username || '访').trim().charAt(0).toUpperCase(),
)

async function loadSamples() {
    faceLoading.value = true
    try {
        samples.value = await getFaceSamples()
    } catch (e) {
        if (isEndpointMissing(e)) faceOffline.value = true
    } finally {
        faceLoading.value = false
    }
}

async function onCaptured(blob) {
    enrolling.value = true
    try {
        await enrollFace(blob)
        ElMessage.success('人脸样本已登记')
        captureOpen.value = false
        await loadSamples()
    } catch (e) {
        if (isEndpointMissing(e)) {
            ElMessage.warning('人脸注册接口尚未上线')
            captureOpen.value = false
        } else {
            ElMessage.error(errMsg(e, '采集失败'))
        }
    } finally {
        enrolling.value = false
    }
}

async function handleDelete(sample) {
    try {
        await ElMessageBox.confirm(
            '删除后将无法使用人脸登录，确定撤回该人脸样本吗？',
            '删除样本',
            { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' },
        )
    } catch {
        return
    }
    try {
        await deleteFaceSample(sample.id)
        ElMessage.success('已删除')
        await loadSamples()
    } catch (e) {
        ElMessage.error(errMsg(e))
    }
}

onMounted(async () => {
    loadSamples()
    try {
        const list = await getMyBorrows()
        borrowCount.value = list.length
    } catch {
        borrowCount.value = null
    }
})
</script>

<template>
    <div>
        <header class="page-head">
            <div>
                <h1 class="page-title">个人中心</h1>
                <p class="page-sub">账号资料与人脸身份管理</p>
            </div>
        </header>

        <div class="profile-grid">
            <!-- 账号资料 -->
            <section class="card">
                <div class="card-head"><h2 class="card-title">账号资料</h2></div>
                <div class="account">
                    <span class="avatar">{{ avatarText }}</span>
                    <div class="account-meta">
                        <span class="account-name">{{ user?.real_name }}</span>
                        <span class="account-user">@{{ user?.username }}</span>
                    </div>
                    <span class="pill" :class="user?.role === 'admin' ? 'accent' : 'neutral'">
                        {{ user?.role === 'admin' ? '管理员' : '读者' }}
                    </span>
                </div>

                <dl class="meta-list">
                    <div class="meta-row">
                        <dt>邮箱</dt>
                        <dd>{{ user?.email || '—' }}</dd>
                    </div>
                    <div class="meta-row">
                        <dt>手机号</dt>
                        <dd>{{ user?.phone || '—' }}</dd>
                    </div>
                    <div class="meta-row">
                        <dt>注册时间</dt>
                        <dd class="num">{{ fmtDate(user?.created_at) }}</dd>
                    </div>
                    <div class="meta-row">
                        <dt>累计借阅</dt>
                        <dd class="num">{{ borrowCount === null ? '—' : `${borrowCount} 本` }}</dd>
                    </div>
                </dl>
            </section>

            <!-- 人脸样本管理 -->
            <section class="card">
                <div class="card-head">
                    <h2 class="card-title">人脸样本</h2>
                    <button class="btn btn-primary" :disabled="faceOffline" @click="captureOpen = true">
                        <AppIcon name="camera" :size="15" />
                        采集样本
                    </button>
                </div>

                <OfflineState
                    v-if="faceOffline"
                    icon="face"
                    title="人脸识别模块建设中"
                    tip="后端人脸注册接口（POST /api/v1/face/enroll）尚未上线。上线后此处可采集 5–10 张不同角度的授权样本，用于人脸登录与借还核验。"
                    endpoint="GET /api/v1/face/samples"
                    style="margin-bottom: 12px"
                />

                <div v-if="faceLoading" class="skel" style="height: 56px" />

                <template v-else-if="!faceOffline">
                    <p v-if="samples.length === 0" class="sample-empty">
                        尚未登记人脸样本。登记后可使用人脸登录与借还核验。
                    </p>
                    <ul v-else class="sample-list">
                        <li v-for="s in samples" :key="s.id" class="sample-item">
                            <AppIcon name="face" :size="16" style="color: var(--accent)" />
                            <span class="sample-time num">{{ fmtDate(s.created_at || s.collected_at) }}</span>
                            <span class="sample-id num">{{ s.id }}</span>
                            <button class="btn btn-danger-text" @click="handleDelete(s)">删除</button>
                        </li>
                    </ul>
                    <p class="field-tip">
                        样本仅用于教学原型身份核验，不会上传公开仓库；可随时撤回删除。
                    </p>
                </template>
            </section>
        </div>

        <FaceCaptureDialog
            v-model="captureOpen"
            title="采集人脸样本"
            tip="请正对摄像头；建议在不同角度、光照下多次采集，覆盖姿态变化"
            :busy="enrolling"
            @capture="onCaptured"
        />
    </div>
</template>

<style scoped>
.profile-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--gap);
    align-items: start;
}

.account {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 20px;
}

.avatar {
    width: 52px;
    height: 52px;
    border-radius: 50%;
    background: var(--accent-track);
    color: var(--accent-ink);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    font-weight: 600;
    flex: none;
}

.account-meta {
    display: flex;
    flex-direction: column;
    flex: 1;
}

.account-name {
    font-size: 17px;
    font-weight: 600;
}

.account-user {
    font-size: var(--fs-small);
    color: var(--muted);
}

.meta-list {
    display: flex;
    flex-direction: column;
    border-top: 1px solid var(--rule);
}

.meta-row {
    display: flex;
    padding: 12px 0;
    border-bottom: 1px solid var(--rule);
    font-size: var(--fs-body);
}

.meta-row dt {
    width: 96px;
    color: var(--muted);
    flex: none;
}

.meta-row dd {
    margin: 0;
}

.sample-empty {
    font-size: var(--fs-body);
    color: var(--muted);
    padding: 12px 0;
}

.sample-list {
    list-style: none;
    margin: 0 0 8px;
    padding: 0;
}

.sample-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 0;
    border-top: 1px solid var(--rule);
    font-size: var(--fs-body);
}

.sample-time {
    flex: 1;
    color: var(--text);
}

.sample-id {
    color: var(--faint);
}

@media (max-width: 860px) {
    .profile-grid {
        grid-template-columns: 1fr;
    }
}
</style>
