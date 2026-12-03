import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { BellIcon } from '../../components/common/icons.jsx'
import {
  getNotifications,
  getUnreadCount,
  markAllRead,
  markNotificationRead,
  deleteReadNotifications,
  TYPE_LABEL,
} from './notificationService.js'
import './NotificationBell.css'

function NotificationBell({ className = 'dmrs-icon-btn' }) {
  const navigate = useNavigate()
  const rootRef = useRef(null)
  const [open, setOpen] = useState(false)
  const [items, setItems] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('all')

  const refreshUnread = async () => {
    try {
      setUnreadCount(await getUnreadCount())
    } catch {
      // Không làm gián đoạn trang nếu endpoint thông báo tạm thời lỗi.
    }
  }

  const loadPanel = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await getNotifications()
      setItems(data.items || [])
      setUnreadCount(data.unread_count || 0)
    } catch {
      setError('Không thể tải thông báo.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refreshUnread()
    const timer = window.setInterval(refreshUnread, 30000)
    return () => window.clearInterval(timer)
  }, [])

  useEffect(() => {
    if (!open) return
    loadPanel()
  }, [open])

  useEffect(() => {
    const onPointerDown = (event) => {
      if (rootRef.current && !rootRef.current.contains(event.target)) setOpen(false)
    }
    const onKeyDown = (event) => {
      if (event.key === 'Escape') setOpen(false)
    }
    document.addEventListener('pointerdown', onPointerDown)
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('pointerdown', onPointerDown)
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [])

  const openItem = async (item) => {
    if (!item.is_read) {
      setItems((current) => current.map((it) => it.id === item.id ? { ...it, is_read: true } : it))
      setUnreadCount((count) => Math.max(0, count - 1))
      try {
        await markNotificationRead(item.id)
      } catch {
        refreshUnread()
      }
    }
    setOpen(false)
    const actionUrl = resolveActionUrl(item.action_url)
    if (actionUrl) navigate(actionUrl)
  }

  const readAll = async () => {
    const previous = items
    setItems((current) => current.map((item) => ({ ...item, is_read: true })))
    setUnreadCount(0)
    try {
      await markAllRead()
    } catch {
      setItems(previous)
      refreshUnread()
    }
  }

  const clearRead = async () => {
    const previous = items
    setItems((current) => current.filter((item) => !item.is_read))
    try {
      await deleteReadNotifications()
    } catch {
      setItems(previous)
      loadPanel()
    }
  }

  const visibleItems = filter === 'unread'
    ? items.filter((item) => !item.is_read)
    : items

  const formatTime = (value) => {
    if (!value) return ''
    const date = new Date(value)
    if (Number.isNaN(date.getTime())) return ''
    const diff = Date.now() - date.getTime()
    const minutes = Math.floor(diff / 60000)
    if (minutes < 1) return 'vừa xong'
    if (minutes < 60) return `${minutes} phút trước`
    const hours = Math.floor(minutes / 60)
    if (hours < 24) return `${hours} giờ trước`
    const days = Math.floor(hours / 24)
    if (days < 7) return `${days} ngày trước`
    return date.toLocaleDateString('vi-VN')
  }

  const resolveActionUrl = (actionUrl) => {
    if (!actionUrl || typeof actionUrl !== 'string') return null
    if (actionUrl === '/student/documents') return '/student/library'
    if (actionUrl === '/lecturer/documents') return '/lecturer/documents'
    if (/^\/(student|lecturer|admin)\//.test(actionUrl)) return actionUrl
    return null
  }

  return (
    <div className="nb" ref={rootRef}>
      <button
        type="button"
        className={className}
        onClick={() => setOpen((current) => !current)}
        aria-label={`Thông báo${unreadCount ? `, ${unreadCount} chưa đọc` : ''}`}
        aria-expanded={open}
      >
        <BellIcon size={20} />
      </button>
      {unreadCount > 0 && (
        <span className="nb-dot" aria-label={`${unreadCount} thông báo chưa đọc`}>
          {unreadCount > 9 ? '9+' : unreadCount}
        </span>
      )}

      {open && (
        <>
          <button
            type="button"
            className="nb-backdrop"
            aria-label="Đóng thông báo"
            onClick={() => setOpen(false)}
          />
          <section className="nb-panel" role="dialog" aria-label="Thông báo">
            <header className="nb-head">
              <div className="nb-head-icon"><BellIcon size={18} /></div>
              <div>
                <strong>Thông báo</strong>
                <span>{unreadCount ? `${unreadCount} thông báo chưa đọc` : 'Bạn đã đọc tất cả'}</span>
              </div>
            </header>

            <div className="nb-filter" role="group" aria-label="Lọc thông báo">
              <button type="button" className={filter === 'all' ? 'is-active' : ''} onClick={() => setFilter('all')}>Tất cả</button>
              <button type="button" className={filter === 'unread' ? 'is-active' : ''} onClick={() => setFilter('unread')}>Chưa đọc</button>
            </div>

            <div className="nb-list">
              {loading && <p className="nb-empty">Đang tải thông báo...</p>}
              {!loading && error && <p className="nb-empty">{error}</p>}
              {!loading && !error && visibleItems.length === 0 && (
                <p className="nb-empty">Chưa có thông báo nào.</p>
              )}
              {!loading && !error && visibleItems.map((item) => (
                <button
                  type="button"
                  className={`nb-item${item.is_read ? ' is-read' : ''}`}
                  key={item.id}
                  onClick={() => openItem(item)}
                >
                  <span className="nb-item-icon"><BellIcon size={17} /></span>
                  <span className="nb-item-body">
                    <span className="nb-item-title">{item.title}</span>
                    {item.message && <span className="nb-item-message">{item.message}</span>}
                    <span className="nb-badge">{TYPE_LABEL[item.type] || 'Thông báo'}</span>
                    <span className="nb-time">{formatTime(item.created_at)}</span>
                  </span>
                </button>
              ))}
            </div>

            <footer className="nb-foot">
              <button type="button" className="nb-foot-btn" onClick={() => setOpen(false)}>Đóng</button>
              <button type="button" className="nb-foot-btn" onClick={clearRead}>Xóa đã đọc</button>
              <button
                type="button"
                className="nb-foot-btn nb-foot-btn--primary"
                onClick={readAll}
                disabled={unreadCount === 0}
              >
                Đánh dấu tất cả đã đọc
              </button>
            </footer>
          </section>
        </>
      )}
    </div>
  )
}

export default NotificationBell
