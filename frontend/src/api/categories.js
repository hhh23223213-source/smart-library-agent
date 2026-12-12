import http from './http'

export async function getCategories() {
    const { data } = await http.get('/api/v1/categories')
    return data
}

export async function createCategory(payload) {
    const { data } = await http.post('/api/v1/categories', payload)
    return data
}

export async function updateCategory(id, payload) {
    const { data } = await http.patch(`/api/v1/categories/${id}`, payload)
    return data
}

export async function deleteCategory(id) {
    await http.delete(`/api/v1/categories/${id}`)
}
