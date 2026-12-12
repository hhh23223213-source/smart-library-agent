<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { chatWithAgent, confirmAgentAction, cancelAgentAction } from '../../api/agent'
import { verifyAction } from '../../api/face'
import { errMsg, isEndpointMissing } from '../../api/http'
import AppIcon from '../../components/AppIcon.vue'
import FaceCaptureDialog from '../../components/FaceCaptureDialog.vue'
import StatusPill from '../../components/StatusPill.vue'

/**
 * AI 助手：主 Agent 工具调用执行循环的对话界面。
 * - 用户消息 → 后端 Agent → 回复 + 工具调用轨迹 + 待确认操作
 * - 借还操作走两阶段：展示确认卡片 → 人脸复核 → 一次性凭证 → 确认执行
 */
const messages = ref([])
const input = ref('')
const sending = ref(false)
const offline = ref(false)
const scroller = ref(null)

// 待确认操作 + 人脸核验
const pending = ref(null)
const faceOpen = ref(false)
const verifying = ref(false)

function pushMessage(msg) {
    messages.value.push(msg)
    nextTick(() => {
        scroller.value?.scrollTo({ top: scroller.value.scrollHeight, behavior: 'smooth' })
    })
}

async function send() {
    const text = input.value.trim()
    if (!text || sending.value) return
    input.value = ''

    pushMessage({ role: 'user', text })

    sending.value = true
    try {
        const history = messages.value
            .filter((m) => m.role !== 'system' && m.role !== 'tool')
            .slice(-10)
            .map((m) => ({ role: m.role, content: m.text }))

        const res = await chatWithAgent(text, history)

        if (res.tool_calls?.length) {
            res.tool_calls.forEach((tc) => {
                pushMessage({
                    role: 'tool',
                    name: tc.name || tc.tool,
                    args: tc.args || tc.arguments,
                    result: tc.result,
                })
            })
        }

        pushMessage({ role: 'assistant', text: res.reply || res.answer || '已处理你的请求。' })

        if (res.pending_action) {
            pending.value = res.pending_action
        }
    } catch (e) {
        if (isEndpointMissing(e)) {
            offline.value = true
        } else {
            pushMessage({ role: 'system', text: errMsg(e) })
        }
    } finally {
        sending.value = false
    }
}

// 人脸复核 → 确认执行
async function onFaceCaptured(blob) {
    verifying.value = true
    try {
        const verify = await verifyAction(pending.value.action_id, blob)
        const credential = verify.credential || verify.one_time_token
        await confirmAgentAction(pending.value.action_id, credential)
        ElMessage.success('操作已确认执行')
        pending.value = null
        faceOpen.value = false
    } catch (e) {
        if (isEndpointMissing(e)) {
            ElMessage.warning('人脸核验接口尚未上线，暂无法完成确认')
            faceOpen.value = false
        } else {
            ElMessage.error(errMsg(e, '核验或确认失败'))
        }
    } finally {
        verifying.value = false
    }
}

async function onCancel() {
    try {
        await cancelAgentAction(pending.value.action_id)
    } catch {
        /* 后端未上线时忽略 */
    }
    pending.value = null
}

onMounted(() => {
    pushMessage({
        role: 'assistant',
        text: '你好，我是图书馆智能助手。你可以让我推荐图书、查询馆藏，或直接发起借阅与归还。',
    })
})
</script>

<template>
    <div class="agent">
        <header class="page-head">
            <div>
                <h1 class="page-title">AI 助手</h1>
                <p class="page-sub">对话式查书、推荐与借还，操作前会先向你确认</p>
            </div>
        </header>

        <div class="chat-shell">
            <div ref="scroller" class="chat-scroll">
                <div class="chat-list">
                    <template v-for="(m, i) in messages" :key="i">
                        <div v-if="m.role === 'user'" class="msg msg-user">
                            <div class="bubble user">{{ m.text }}</div>
                        </div>

                        <div v-else-if="m.role === 'assistant'" class="msg msg-agent">
                            <div class="agent-mark"><AppIcon name="agent" :size="15" /></div>
                            <div class="bubble agent">{{ m.text }}</div>
                        </div>

                        <div v-else-if="m.role === 'tool'" class="msg msg-tool">
                            <div class="tool-trace">
                                <div class="tool-head">
                                    <AppIcon name="refresh" :size="13" style="color: var(--muted)" />
                                    <span class="tool-name">{{ m.name }}</span>
                                    <span class="tool-status">已调用</span>
                                </div>
                                <div v-if="m.args" class="tool-line num">入参：{{ JSON.stringify(m.args) }}</div>
                                <div v-if="m.result" class="tool-line">结果：{{ typeof m.result === 'string' ? m.result : JSON.stringify(m.result) }}</div>
                            </div>
                        </div>

                        <div v-else-if="m.role === 'system'" class="msg msg-system">
                            {{ m.text }}
                        </div>
                    </template>

                    <div v-if="sending" class="msg msg-agent">
                        <div class="agent-mark"><AppIcon name="agent" :size="15" /></div>
                        <div class="bubble agent typing">
                            <span class="dot" /><span class="dot" /><span class="dot" />
                        </div>
                    </div>
                </div>
            </div>

            <!-- 待确认操作卡片 -->
            <div v-if="pending" class="confirm-card">
                <div class="confirm-head">
                    <StatusPill kind="borrow" value="borrowed" />
                    <span class="confirm-title">
                        {{ pending.action === 'return' ? '归还' : '借阅' }}《{{ pending.book_title }}》
                    </span>
                </div>
                <div class="confirm-body">
                    <div class="confirm-row">
                        <span class="k">操作类型</span>
                        <span class="v">{{ pending.action === 'return' ? '归还图书' : '借阅图书' }}</span>
                    </div>
                    <div class="confirm-row" v-if="pending.barcode">
                        <span class="k">馆藏条码</span>
                        <span class="v num">{{ pending.barcode }}</span>
                    </div>
                    <div class="confirm-row" v-if="pending.rule_check">
                        <span class="k">规则检查</span>
                        <span class="v">{{ pending.rule_check }}</span>
                    </div>
                </div>
                <div class="confirm-actions">
                    <button class="btn btn-outline" :disabled="verifying" @click="onCancel">取消</button>
                    <button class="btn btn-primary" :disabled="verifying" @click="faceOpen = true">
                        <AppIcon name="face" :size="15" />
                        {{ verifying ? '核验中…' : '人脸复核并执行' }}
                    </button>
                </div>
            </div>

            <!-- 输入区 -->
            <div v-if="offline" class="chat-offline">
                <AppIcon name="info" :size="15" style="color: var(--accent)" />
                后端 Agent 服务（POST /api/v1/agent/chat）尚未上线，上线后即可对话。当前可先使用检索与借阅功能。
            </div>
            <div class="chat-input">
                <textarea
                    v-model="input"
                    class="input-area"
                    rows="2"
                    placeholder="例如：推荐几本适合我的 Python 书；帮我查《三体》是否可借"
                    @keydown.enter.exact.prevent="send"
                />
                <button
                    class="btn btn-primary send-btn"
                    :disabled="sending || !input.trim() || offline"
                    @click="send"
                >
                    <AppIcon name="send" :size="15" />
                    发送
                </button>
            </div>
        </div>

        <FaceCaptureDialog
            v-model="faceOpen"
            title="借还操作人脸复核"
            tip="为确认是本人操作，请正对摄像头采集一帧"
            :busy="verifying"
            @capture="onFaceCaptured"
        />
    </div>
</template>

<style scoped>
.chat-shell {
    max-width: 820px;
    display: flex;
    flex-direction: column;
    height: calc(100vh - 180px);
    min-height: 480px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-card);
    overflow: hidden;
}

.chat-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
}

.chat-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.msg {
    display: flex;
    gap: 10px;
}

.msg-user {
    justify-content: flex-end;
}

.msg-agent,
.msg-tool {
    align-items: flex-start;
}

.bubble {
    max-width: 72%;
    padding: 10px 14px;
    border-radius: 10px;
    font-size: var(--fs-body);
    line-height: 1.55;
    white-space: pre-wrap;
    word-break: break-word;
}

.bubble.user {
    background: var(--accent);
    color: #fff;
    border-bottom-right-radius: 4px;
}

.bubble.agent {
    background: var(--ground);
    border: 1px solid var(--border);
    border-bottom-left-radius: 4px;
}

.agent-mark {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: var(--accent);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex: none;
    margin-top: 2px;
}

.typing {
    display: flex;
    gap: 5px;
    align-items: center;
    padding: 14px 16px;
}

.dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--control);
    animation: blink 1.2s ease-in-out infinite;
}

.dot:nth-child(2) {
    animation-delay: 0.2s;
}

.dot:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes blink {
    0%,
    80%,
    100% {
        opacity: 0.3;
    }
    40% {
        opacity: 1;
    }
}

.msg-system {
    align-self: center;
    font-size: var(--fs-small);
    color: var(--negative);
}

.tool-trace {
    flex: 1;
    max-width: 72%;
    border: 1px solid var(--rule);
    background: var(--raised);
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.tool-head {
    display: flex;
    align-items: center;
    gap: 6px;
}

.tool-name {
    font-weight: 600;
    font-size: var(--fs-small);
}

.tool-status {
    font-size: var(--fs-small);
    color: var(--faint);
}

.tool-line {
    font-size: var(--fs-small);
    color: var(--muted);
    word-break: break-all;
}

.confirm-card {
    border-top: 1px solid var(--border);
    background: var(--accent-soft);
    padding: 16px 20px;
}

.confirm-head {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
}

.confirm-title {
    font-weight: 600;
}

.confirm-body {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-bottom: 14px;
}

.confirm-row {
    display: flex;
    gap: 12px;
    font-size: var(--fs-body);
}

.confirm-row .k {
    width: 80px;
    color: var(--muted);
    flex: none;
}

.confirm-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
}

.chat-offline {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 20px;
    background: var(--pill-warning-bg);
    color: var(--pill-warning-ink);
    font-size: var(--fs-body);
}

.chat-input {
    display: flex;
    align-items: flex-end;
    gap: 12px;
    padding: 14px 20px;
    border-top: 1px solid var(--border);
}

.input-area {
    flex: 1;
    resize: none;
    border: 1px solid var(--control);
    border-radius: var(--radius-control);
    padding: 10px 12px;
    font-family: inherit;
    font-size: var(--fs-body);
    color: var(--text);
    background: var(--surface);
    line-height: 1.5;
}

.input-area:focus {
    outline: none;
    border-color: var(--accent);
}

.send-btn {
    height: 40px;
    padding: 0 18px;
}

@media (max-width: 640px) {
    .chat-shell {
        height: calc(100vh - 160px);
    }

    .bubble {
        max-width: 88%;
    }
}
</style>
