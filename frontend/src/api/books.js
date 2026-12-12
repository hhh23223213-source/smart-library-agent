import http from './http'

// 书目检索：keyword / category_id / only_available / skip / limit
export async function getBooks(params = {}) {
    const { data } = await http.get('/api/v1/books', { params })
    return data
}

export async function getBook(id) {
    const { data } = await http.get(`/api/v1/books/${id}`)
    return data
}

// 馆藏副本明细
export async function getBookCopies(id) {
    const { data } = await http.get(`/api/v1/books/${id}/copies`)
    return data
}

export async function createBook(payload) {
    const { data } = await http.post('/api/v1/books', payload)
    return data
}

export async function updateBook(id, payload) {
    const { data } = await http.patch(`/api/v1/books/${id}`, payload)
    return data
}

export async function deleteBook(id) {
    await http.delete(`/api/v1/books/${id}`)
}
