<script setup>
import { onBeforeUnmount, ref, watch } from 'vue'
import AppIcon from './AppIcon.vue'

/**
 * 人脸采集对话框：getUserMedia 采集一帧，转成 JPEG blob 交给调用方上传。
 * 设计文档 7.2：注册与识别使用相同采集参数；浏览器摄像头要求安全上下文。
 * 不做人脸检测逻辑（检测在后端 face_recognition 侧），只负责采集与预览。
 */
const props = defineProps({
    modelValue: { type: Boolean, default: false },
    title: { type: String, default: '人脸采集' },
    tip: { type: String, default: '请正对摄像头，保证光线充足、面部无遮挡' },
    busy: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'capture'])

const videoEl = ref(null)
const stream = ref(null)
const error = ref('')
const phase = ref('idle') // idle | streaming | error

async function openCamera() {
    error.value = ''

    if (!window.isSecureContext) {
        error.value = '摄像头需要在 localhost 或 HTTPS 环境下使用'
        phase.value = 'error'
        return
    }
    if (!navigator.mediaDevices?.getUserMedia) {
        error.value = '当前浏览器不支持摄像头采集'
        phase.value = 'error'
        return
    }

    try {
        stream.value = await navigator.mediaDevices.getUserMedia({
            video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' },
            audio: false,
        })
        phase.value = 'streaming'
        // 等 video 元素渲染出来再绑定
        requestAnimationFrame(() => {
            if (videoEl.value) {
                videoEl.value.srcObject = stream.value
            }
        })
    } catch (e) {
        error.value =
            e?.name === 'NotAllowedError'
                ? '摄像头权限被拒绝，请在浏览器地址栏允许访问后重试'
                : '未检测到可用摄像头，请检查设备连接'
        phase.value = 'error'
    }
}

function stopCamera() {
    stream.value?.getTracks().forEach((t) => t.stop())
    stream.value = null
    phase.value = 'idle'
}

function capture() {
    const video = videoEl.value
    if (!video || !video.videoWidth) return

    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    canvas.getContext('2d').drawImage(video, 0, 0)
    canvas.toBlob(
        (blob) => {
            if (blob) emit('capture', blob)
        },
        'image/jpeg',
        0.92,
    )
}

function close() {
    stopCamera()
    emit('update:modelValue', false)
}

watch(
    () => props.modelValue,
    (open) => {
        if (open) openCamera()
        else stopCamera()
    },
)

onBeforeUnmount(stopCamera)
</script>

<template>
    <el-dialog
        :model-value="modelValue"
        :title="title"
        width="440px"
        :close-on-click-modal="false"
        @update:model-value="close"
        @closed="stopCamera"
    >
        <div class="face-stage">
            <video
                v-show="phase === 'streaming'"
                ref="videoEl"
                autoplay
                playsinline
                muted
                class="face-video"
            />
            <div v-if="phase !== 'streaming'" class="face-placeholder">
                <AppIcon name="camera" :size="28" style="color: var(--control)" />
                <span>{{ error || '正在请求摄像头权限…' }}</span>
                <button v-if="phase === 'error'" class="btn btn-outline" @click="openCamera">
                    重新尝试
                </button>
            </div>
            <div v-if="phase === 'streaming'" class="face-frame" aria-hidden="true" />
        </div>

        <p class="face-tip">{{ tip }}</p>

        <template #footer>
            <button class="btn btn-outline" :disabled="busy" @click="close">取消</button>
            <button
                class="btn btn-primary"
                :disabled="phase !== 'streaming' || busy"
                @click="capture"
            >
                {{ busy ? '核验中…' : '采集并核验' }}
            </button>
        </template>
    </el-dialog>
</template>

<style scoped>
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

.face-frame {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    pointer-events: none;
}

.face-frame::before {
    content: '';
    width: 46%;
    aspect-ratio: 3 / 4;
    border: 2px solid rgba(255, 255, 255, 0.85);
    border-radius: 50%;
}

.face-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #94a3b8;
    font-size: var(--fs-body);
    padding: 24px;
    text-align: center;
}

.face-tip {
    margin-top: 12px;
    font-size: var(--fs-small);
    color: var(--muted);
    text-align: center;
}
</style>
