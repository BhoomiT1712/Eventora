import AppPage, { ToastDialog } from './AppPage'
import { useEffect, useState, useRef } from 'react'
import { useLocation } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'

// ─── Helpers ────────────────────────────────────────────────────────────────
function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(ts)
  const today = new Date()
  const isToday = d.toDateString() === today.toDateString()
  if (isToday) return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) +
    ' ' + d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
}

function getInitials(name) {
  return (name || '?').split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
}

// ─── Chat panel (shared between admin & customer) ────────────────────────────
function ChatPanel({ conv, currentUserId, currentRole, onBack, onNewMessage }) {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(true)
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const bottomRef = useRef()
  const inputRef = useRef()

  const fetchMessages = async () => {
    try {
      const res = await api.get(`/api/chat/conversations/${conv.id}/messages`)
      setMessages(res.data)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => {
    fetchMessages()
    // Poll every 5 s for new messages
    const t = setInterval(fetchMessages, 5000)
    return () => clearInterval(t)
  }, [conv.id])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || sending) return
    setSending(true)
    const text = input.trim()
    setInput('')
    try {
      const res = await api.post(`/api/chat/conversations/${conv.id}/messages`, { content: text })
      setMessages((p) => [...p, res.data])
      onNewMessage?.()
    } catch { setInput(text) }
    finally { setSending(false); inputRef.current?.focus() }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() }
  }

  const headerName = currentRole === 'admin' ? conv.customer_name : conv.event_name

  return (
    <div className="ev-chat-panel">
      {/* Chat header */}
      <div className="ev-chat-header">
        <button type="button" className="ev-chat-back" onClick={onBack}>←</button>
        <div className="ev-chat-header-avatar">{getInitials(headerName)}</div>
        <div className="ev-chat-header-info">
          <span className="ev-chat-header-name">{headerName}</span>
          {currentRole === 'admin' && <span className="ev-chat-header-sub">{conv.event_name}</span>}
          {currentRole === 'customer' && <span className="ev-chat-header-sub">Event organiser</span>}
        </div>
      </div>

      {/* Messages */}
      <div className="ev-chat-messages">
        {loading ? (
          <p className="ev-chat-loading">Loading…</p>
        ) : messages.length === 0 ? (
          <p className="ev-chat-empty">No messages yet. Say hello!</p>
        ) : (
          messages.map((m) => {
            const mine = m.sender_id === currentUserId
            return (
              <div key={m.id} className={`ev-chat-bubble-wrap ${mine ? 'ev-chat-bubble-wrap--mine' : 'ev-chat-bubble-wrap--theirs'}`}>
                <div className={`ev-chat-bubble ${mine ? 'ev-chat-bubble--mine' : 'ev-chat-bubble--theirs'}`}>
                  {!mine && <span className="ev-chat-bubble-name">{m.sender_name}</span>}
                  <p className="ev-chat-bubble-text">{m.content}</p>
                  <span className="ev-chat-bubble-time">{formatTime(m.sent_at)}</span>
                </div>
              </div>
            )
          })
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="ev-chat-input-bar">
        <textarea
          ref={inputRef}
          className="ev-chat-input"
          placeholder="Type a message…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKey}
          rows={1}
        />
        <button
          type="button"
          className={`ev-chat-send-btn${input.trim() ? ' ev-chat-send-btn--active' : ''}`}
          onClick={handleSend}
          disabled={!input.trim() || sending}
          aria-label="Send message"
        >
          ➤
        </button>
      </div>
    </div>
  )
}

// ─── Conversation list item ──────────────────────────────────────────────────
function ConvItem({ conv, currentRole, isSelected, onClick }) {
  const name = currentRole === 'admin' ? conv.customer_name : conv.event_name
  const unread = currentRole === 'admin' ? conv.unread_for_admin : conv.unread_for_customer

  return (
    <button
      type="button"
      className={`ev-conv-item${isSelected ? ' ev-conv-item--active' : ''}${unread ? ' ev-conv-item--unread' : ''}`}
      onClick={onClick}
    >
      <div className="ev-conv-avatar">{getInitials(name)}</div>
      <div className="ev-conv-info">
        <div className="ev-conv-top">
          <span className="ev-conv-name">{name}</span>
          <span className="ev-conv-time">{formatTime(conv.last_message_at)}</span>
        </div>
        <div className="ev-conv-bottom">
          <span className="ev-conv-preview">{conv.last_message || 'No messages yet'}</span>
          {unread && <span className="ev-conv-unread-dot" />}
        </div>
      </div>
    </button>
  )
}

// ─── Main Messages page ──────────────────────────────────────────────────────
function Messages() {
  const { role, userId } = useAuth()
  const location = useLocation()
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedConv, setSelectedConv] = useState(null)
  const [filter, setFilter] = useState('all')
  const [toast, setToast] = useState(null)

  const fetchConversations = async () => {
    try {
      const res = await api.get('/api/chat/conversations')
      setConversations(res.data)
      return res.data
    } catch {
      setToast({ type: 'error', title: 'Error', message: 'Failed to load conversations.' })
      return []
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // Load conversations, then auto-open one if ?conv= is in the URL
    fetchConversations().then((convs) => {
      const params = new URLSearchParams(location.search)
      const convId = params.get('conv')
      if (convId && convs.length > 0) {
        const target = convs.find((c) => String(c.id) === convId)
        if (target) {
          setSelectedConv(target)
          setConversations((prev) => prev.map((c) =>
            c.id === target.id ? { ...c, unread_for_admin: false, unread_for_customer: false } : c
          ))
        }
      }
    })
    const t = setInterval(fetchConversations, 15000)
    return () => clearInterval(t)
  }, [])

  const filtered = conversations.filter((c) => {
    if (filter === 'unread') {
      return role === 'admin' ? c.unread_for_admin : c.unread_for_customer
    }
    return true
  })

  const handleSelectConv = (conv) => {
    setSelectedConv(conv)
    // Optimistically clear unread dot
    setConversations((prev) => prev.map((c) =>
      c.id === conv.id
        ? { ...c, unread_for_admin: false, unread_for_customer: false }
        : c
    ))
  }

  return (
    <AppPage
      title={role === 'admin' ? 'Customer Chats' : 'My Chats'}
      description={role === 'admin' ? 'Reply to customer questions about your events.' : 'Chat with event organisers.'}
    >
      <div className="ev-chat-layout">
        {/* Sidebar: conversation list */}
        <div className={`ev-chat-sidebar${selectedConv ? ' ev-chat-sidebar--hidden-mobile' : ''}`}>
          <div className="ev-chat-sidebar-header">
            <h2 className="ev-chat-sidebar-title">
              {role === 'admin' ? 'Customers' : 'Chats'}
            </h2>
            <div className="ev-chat-filter-tabs">
              {['all','unread'].map((f) => (
                <button key={f} type="button" className={`ev-chat-filter-tab${filter === f ? ' ev-chat-filter-tab--active' : ''}`} onClick={() => setFilter(f)}>
                  {f === 'all' ? 'All' : 'Unread'}
                </button>
              ))}
            </div>
          </div>

          <div className="ev-conv-list">
            {loading ? (
              <p className="ev-chat-loading">Loading…</p>
            ) : filtered.length === 0 ? (
              <p className="ev-chat-empty-sidebar">
                {filter === 'unread' ? 'No unread chats.' : role === 'admin' ? 'No customer messages yet.' : 'No chats yet. Start a conversation from an event page.'}
              </p>
            ) : (
              filtered.map((conv) => (
                <ConvItem
                  key={conv.id}
                  conv={conv}
                  currentRole={role}
                  isSelected={selectedConv?.id === conv.id}
                  onClick={() => handleSelectConv(conv)}
                />
              ))
            )}
          </div>
        </div>

        {/* Chat area */}
        <div className={`ev-chat-area${!selectedConv ? ' ev-chat-area--empty' : ''}`}>
          {selectedConv ? (
            <ChatPanel
              conv={selectedConv}
              currentUserId={userId}
              currentRole={role}
              onBack={() => setSelectedConv(null)}
              onNewMessage={fetchConversations}
            />
          ) : (
            <div className="ev-chat-placeholder">
              <div className="ev-chat-placeholder-icon">💬</div>
              <h3>Select a chat to start messaging</h3>
              {role === 'customer' && (
                <p>Go to an event and click <strong>"Ask the Organiser"</strong> to start a new conversation.</p>
              )}
            </div>
          )}
        </div>
      </div>

      {toast && <ToastDialog type={toast.type} title={toast.title} message={toast.message} onClose={() => setToast(null)} />}
    </AppPage>
  )
}

export default Messages
