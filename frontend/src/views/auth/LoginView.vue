<script setup>
import { onBeforeUnmount, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useAuthStore } from '../../stores/auth'
import { errMsg, isEndpointMissing } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const mode = ref('account') // account | face

// ---------- 账号密码登录 ----------
const form = ref({ username: '', password: '' })
const error = ref('')

async function submitAccount() {
    error.value = ''
    if (!form.value.username.trim() || !form.value.password) {
        error.value = '请输入用户名和密码'
        return
    }
    try {
        const user = await auth.login(form.value.username.trim(), form.value.password)
        ElMessage.success(`欢迎回来，${user.real_name || user.username}`)
        const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
        router.push(redirect)
    } catch (e) {
        error.value = errMsg(e, '登录失败，请检查用户名和密码')
    }
}

// ---------- 人脸登录 ----------
const videoEl = ref(null)
const stream = ref(null)
const faceState = ref('idle') // idle | streaming | verifying | error
const faceError = ref('')
const faceOffline = ref(false)

async function openCamera() {
    faceError.value = ''
    if (!window.isSecureContext) {
        faceError.value = '摄像头需要在 localhost 或 HTTPS 环境下使用'
        faceState.value = 'error'
        return
    }
    try {
        stream.value = await navigator.mediaDevices.getUserMedia({
            video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' },
            audio: false,
        })
        faceState.value = 'streaming'
        requestAnimationFrame(() => {
            if (videoEl.value) videoEl.value.srcObject = stream.value
        })
    } catch (e) {
        faceError.value =
            e?.name === 'NotAllowedError' ? '摄像头权限被拒绝，请允许后重试' : '未检测到可用摄像头'
        faceState.value = 'error'
    }
}

function stopCamera() {
    stream.value?.getTracks().forEach((t) => t.stop())
    stream.value = null
    if (faceState.value === 'streaming') faceState.value = 'idle'
}

async function captureAndLogin() {
    const video = videoEl.value
    if (!video?.videoWidth) return

    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    canvas.getContext('2d').drawImage(video, 0, 0)

    faceState.value = 'verifying'
    canvas.toBlob(
        async (blob) => {
            try {
                const user = await auth.loginWithFace(blob)
                stopCamera()
                ElMessage.success(`人脸核验通过，欢迎 ${user.real_name || user.username}`)
                router.push('/')
            } catch (e) {
                faceState.value = 'streaming'
                if (isEndpointMissing(e)) {
                    faceOffline.value = true
                    stopCamera()
                } else {
                    faceError.value = errMsg(e, '人脸核验未通过，请重试或使用账号登录')
                }
            }
        },
        'image/jpeg',
        0.92,
    )
}

function switchMode(next) {
    if (mode.value === next) return
    stopCamera()
    mode.value = next
    if (next === 'face' && !faceOffline.value && faceState.value === 'idle') openCamera()
}

onBeforeUnmount(stopCamera)
</script>

<template>
    <div class="auth-page">
        <div class="auth-panel">
            <!-- 品牌区：一整块蓝色平地 -->
            <aside class="brand-side">
                <div class="brand-top">
                    <span class="brand-mark"><AppIcon name="stack" :size="20" /></span>
                    <span class="brand-name">智阅图书馆</span>
                </div>

                <ul class="brand-points">
                    <li>
                        <AppIcon name="spark" :size="15" />
                        <span>双路个性化推荐</span>
                    </li>
                    <li>
                        <AppIcon name="agent" :size="15" />
                        <span>AI 助手对话借还</span>
                    </li>
                    <li>
                        <AppIcon name="face" :size="15" />
                        <span>人脸识别身份核验</span>
                    </li>
                </ul>

                <div class="brand-bottom">
                    <h1 class="brand-title">基于 Agent 的<br />智能图书推荐与管理系统</h1>
                    <p class="brand-sub">检索 · 借还 · 推荐 · 核验 · 智能体对话</p>
                </div>
            </aside>

            <!-- 表单区 -->
            <main class="form-side">
                <div class="mode-tabs" role="tablist">
                    <button
                        class="mode-tab"
                        :class="{ active: mode === 'account' }"
                        role="tab"
                        @click="switchMode('account')"
                    >
                        账号登录
                    </button>
                    <button
                        class="mode-tab"
                        :class="{ active: mode === 'face' }"
                        role="tab"
                        @click="switchMode('face')"
                    >
                        人脸登录
                    </button>
                </div>

                <!-- 账号密码 -->
                <form v-if="mode === 'account'" class="auth-form" @submit.prevent="submitAccount">
                    <div>
                        <label class="field-label" for="username">用户名</label>
                        <input
                            id="username"
                            v-model="form.username"
                            class="text-input"
                            type="text"
                            autocomplete="username"
                            placeholder="请输入用户名"
                        />
                    </div>
                    <div>
                        <label class="field-label" for="password">密码</label>
                        <input
                            id="password"
                            v-model="form.password"
                            class="text-input"
                            type="password"
                            autocomplete="current-password"
                            placeholder="请输入密码"
                        />
                    </div>

                    <p v-if="error" class="form-error">{{ error }}</p>

                    <button class="btn btn-primary btn-lg btn-block" :disabled="auth.loading">
                        {{ auth.loading ? '登录中…' : '登录' }}
                    </button>

                    <p class="form-foot">
                        还没有账号？
                        <RouterLink to="/register">注册读者账号</RouterLink>
                    </p>
                </form>

                <!-- 人脸登录 -->
                <div v-else class="auth-form">
                    <div v-if="faceOffline" class="offline-block" style="padding: 32px 20px">
                        <AppIcon name="face" :size="26" style="color: var(--accent)" />
                        <div class="offline-title">人脸登录模块建设中</div>
                        <div class="offline-tip">
                            后端人脸识别接口（POST /api/v1/face/verify-login）尚未上线，
                            上线后此处可直接刷脸登录。请先使用账号密码登录。
                        </div>
                    </div>

                    <template v-else>
                        <div class="face-stage">
                            <video
                                v-show="faceState === 'streaming' || faceState === 'verifying'"
                                ref="videoEl"
                                autoplay
                                playsinline
                                muted
                                class="face-video"
                            />
                            <div
                                v-if="faceState === 'idle' || faceState === 'error'"
                                class="face-placeholder"
                            >
                                <AppIcon name="camera" :size="26" style="color: var(--control)" />
                                <span>{{ faceError || '点击开启摄像头' }}</span>
                            </div>
                            <div v-if="faceState === 'streaming'" class="face-frame" />
                            <div v-if="faceState === 'verifying'" class="face-verifying">
                                核验中…
                            </div>
                        </div>

                        <p v-if="faceError && faceState !== 'error'" class="form-error">
                            {{ faceError }}
                        </p>

                        <button
                            v-if="faceState === 'idle' || faceState === 'error'"
                            class="btn btn-outline btn-lg btn-block"
                            @click="openCamera"
                        >
                            开启摄像头
                        </button>
                        <button
                            v-else
                            class="btn btn-primary btn-lg btn-block"
                            :disabled="faceState !== 'streaming'"
                            @click="captureAndLogin"
                        >
                            {{ faceState === 'verifying' ? '核验中…' : '开始核验' }}
                        </button>

                        <p class="form-foot">仅采集单帧图像用于身份核验，不会保存视频</p>
                    </template>
                </div>
            </main>
        </div>
    </div>
</template>

<style scoped>
.auth-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
}

.auth-panel {
    display: grid;
    grid-template-columns: 420px 400px;
    width: 100%;
    max-width: 880px;
    min-height: 540px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

/* 品牌区：浅蓝平地（accent-ladder：全浓度只留给小标记） */
.brand-side {
    background: var(--accent-soft);
    border-right: 1px solid var(--accent-track);
    color: var(--text);
    padding: 44px 40px;
    display: flex;
    flex-direction: column;
}

.brand-top {
    display: flex;
    align-items: center;
    gap: 10px;
}

.brand-mark {
    width: 34px;
    height: 34px;
    border-radius: 8px;
    background: var(--accent);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
}

.brand-name {
    font-size: 16px;
    font-weight: 700;
}

.brand-points {
    list-style: none;
    margin: 40px 0 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 18px;
}

.brand-points li {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 15px;
    color: var(--accent-ink);
    font-weight: 500;
}

.brand-points li svg {
    color: var(--accent);
    flex: none;
}

.brand-bottom {
    margin-top: auto;
}

.brand-title {
    font-size: 28px;
    font-weight: 700;
    line-height: 1.3;
    letter-spacing: -0.02em;
    color: var(--text);
}

.brand-sub {
    margin-top: 16px;
    font-size: var(--fs-body);
    color: var(--muted);
}

/* 表单区 */
.form-side {
    padding: 44px 40px;
    display: flex;
    flex-direction: column;
}

.mode-tabs {
    display: flex;
    gap: 24px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 28px;
}

.mode-tab {
    padding: 0 2px 10px;
    border: none;
    background: none;
    font-size: 15px;
    font-weight: 500;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 2px solid transparent;
    margin-bottom: -1px;
}

.mode-tab.active {
    color: var(--text);
    border-bottom-color: var(--accent);
}

.auth-form {
    display: flex;
    flex-direction: column;
    gap: 18px;
}

.text-input {
    width: 100%;
    height: 42px;
    padding: 0 12px;
    border: 1px solid var(--control);
    border-radius: var(--radius-control);
    font-family: inherit;
    font-size: var(--fs-body);
    color: var(--text);
    background: var(--surface);
    transition: border-color 0.12s ease;
}

.text-input:focus {
    outline: none;
    border-color: var(--accent);
}

.form-error {
    font-size: var(--fs-small);
    color: var(--negative);
}

.form-foot {
    font-size: var(--fs-small);
    color: var(--muted);
    text-align: center;
}

/* 人脸采集 */
.face-stage {
    position: relative;
    width: 100%;
    aspect-ratio: 4 / 3;
    background: #0f172a;
    border-radius: var(--radius-card);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
}

.face-video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform: scaleX(-1);
}

.face-frame::before {
    content: '';
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 44%;
    aspect-ratio: 3 / 4;
    border: 2px solid rgba(255, 255, 255, 0.85);
    border-radius: 50%;
}

.face-verifying {
    position: absolute;
    inset: auto 0 12px;
    text-align: center;
    color: #fff;
    font-size: var(--fs-small);
}

.face-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    color: #94a3b8;
    padding: 20px;
    text-align: center;
}

@media (max-width: 860px) {
    .auth-panel {
        grid-template-columns: 1fr;
        max-width: 440px;
    }

    .brand-side {
        padding: 28px 28px 32px;
    }

    .brand-points {
        margin-top: 24px;
        gap: 12px;
    }

    .brand-bottom {
        margin-top: 24px;
    }

    .brand-title {
        font-size: 22px;
    }

    .form-side {
        padding: 28px;
    }
}
</style>
