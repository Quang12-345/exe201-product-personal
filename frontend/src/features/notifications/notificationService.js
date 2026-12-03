import api from '../../services/api.js'

export async function getNotifications(limit = 30) {
  const { data } = await api.get('/api/v1/notifications', { params: { limit } })
  return data
}

export async function getUnreadCount() {
  const { data } = await api.get('/api/v1/notifications/unread-count')
  return data.unread_count
}

export async function markNotificationRead(id) {
  const { data } = await api.patch(`/api/v1/notifications/${encodeURIComponent(id)}/read`)
  return data
}

export async function markAllRead() {
  const { data } = await api.patch('/api/v1/notifications/read-all')
  return data
}

export async function deleteNotification(id) {
  const { data } = await api.delete(`/api/v1/notifications/${encodeURIComponent(id)}`)
  return data
}

export async function deleteReadNotifications() {
  const { data } = await api.delete('/api/v1/notifications/read')
  return data
}

export const TYPE_LABEL = {
  document_uploaded: 'Đã tải lên',
  document_processed: 'Đã xử lý',
  document_failed: 'Xử lý thất bại',
  classroom_joined: 'Tham gia lớp',
  exam_created: 'Bài thi mới',
  quiz_submitted: 'Đã nộp bài',
  payment_success: 'Thanh toán thành công',
  payment_failed: 'Thanh toán thất bại',
  quiz_submitted: 'Đã nộp bài',
  quiz_result: 'Kết quả bài kiểm tra',
  system: 'Hệ thống',
  uploaded: 'Đã tải lên',
  processed: 'Đã xử lý',
  shared: 'Đã chia sẻ',
}
