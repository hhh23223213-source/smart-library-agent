import http from './http'

/**
 * 人脸识别模块（后端按设计文档第 7 章实现）。
 * 端点未上线时调用方用 isEndpointMissing 捕获并展示建设中占位。
 * 图片上传统一走 multipart/form-data。
 */

function imageFormData(blob, filename = 'capture.jpg') {
    const form = new FormData()
    form.append('image', blob, filename)
    return form
}

// 人脸注册：当前登录用户上传采集样本，与 user_id 绑定
export async function enrollFace(blob) {
    const { data } = await http.post('/api/v1/face/enroll', imageFormData(blob), {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
}

// 人脸登录：未登录状态下核验人脸并签发 JWT
export async function verifyFaceLogin(blob) {
    const { data } = await http.post('/api/v1/face/verify-login', imageFormData(blob), {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
}

// 借还核验：Agent 两阶段流程中的人脸复核，核验通过签发一次性凭证
export async function verifyAction(actionId, blob) {
    const form = imageFormData(blob)
    form.append('action_id', actionId)
    const { data } = await http.post('/api/v1/face/verify-action', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
}

// 查询当前用户已登记的人脸样本
export async function getFaceSamples() {
    const { data } = await http.get('/api/v1/face/samples')
    return data
}

// 删除人脸样本（用户撤回授权）
export async function deleteFaceSample(sampleId) {
    await http.delete(`/api/v1/face/samples/${sampleId}`)
}
