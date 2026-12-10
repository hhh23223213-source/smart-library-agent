import http from './http'

export async function getBooks(params = {}) {
    const { data } = await http.get('/api/v1/books', { params })
    return data
}

export async function createBook(payload) {
    const { data } = await http.post('/api/v1/books', payload)
    return data
}

export async function deleteBook(id) {
    await http.delete(`/api/v1/books/${id}`)
}