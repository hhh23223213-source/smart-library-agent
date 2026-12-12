import http from './http'

// 借书：只传 book_id，副本由后端自动挑
export async function borrowBook(bookId) {
    const { data } = await http.post('/api/v1/borrow-records', { book_id: bookId })
    return data
}

export async function returnBorrow(borrowId) {
    const { data } = await http.post(`/api/v1/borrow-records/${borrowId}/return`)
    return data
}

export async function renewBorrow(borrowId) {
    const { data } = await http.post(`/api/v1/borrow-records/${borrowId}/renew`)
    return data
}

// 读者查看自己的借阅记录
export async function getMyBorrows() {
    const { data } = await http.get('/api/v1/borrow-records/me')
    return data
}

// 管理员查看全部借阅记录
export async function getAllBorrows() {
    const { data } = await http.get('/api/v1/borrow-records')
    return data
}
