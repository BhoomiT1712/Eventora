import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import AppPage, { ToastDialog } from './AppPage'
import '../styles/eventora-theme.css'

// ─── Booking receipt modal ───────────────────────────────────────────────────
const getImageUrl = (imageUrl) => {
  if (!imageUrl) return ''

  const backendUrl = api.defaults.baseURL.replace(/\/$/, '')

  if (imageUrl.startsWith('http://127.0.0.1:8000')) {
    return imageUrl.replace('http://127.0.0.1:8000', backendUrl)
  }

  if (imageUrl.startsWith('http://localhost:8000')) {
    return imageUrl.replace('http://localhost:8000', backendUrl)
  }

  if (imageUrl.startsWith('/')) {
    return `${backendUrl}${imageUrl}`
  }

  return imageUrl
}
function BookingReceiptModal({ event, onClose, onConfirm }) {
  const [tickets, setTickets] = useState(1)
  const [coupon, setCoupon] = useState('')
  const [preview, setPreview] = useState(null)
  const [couponChecking, setCouponChecking] = useState(false)
  const [couponError, setCouponError] = useState('')
  const [booking, setBooking] = useState(false)

  const fetchPreview = async (t, c) => {
    if (!t || Number(t) < 1) return
    setCouponChecking(true)
    setCouponError('')
    try {
      const res = await api.post(`/api/events/${event.id}/price-preview`, {
        tickets: Number(t),
        coupon_code: c || null,
      })
      setPreview(res.data)
      if (c && !res.data.coupon_valid) setCouponError(res.data.coupon_error || 'Invalid coupon')
    } catch { /* ignore */ }
    finally { setCouponChecking(false) }
  }

  useEffect(() => { fetchPreview(tickets, coupon) }, [tickets])

  const handleApplyCoupon = () => fetchPreview(tickets, coupon)

  const handleConfirm = async () => {
    setBooking(true)
    try { await onConfirm(Number(tickets), coupon || null) }
    finally { setBooking(false) }
  }

  const fp = (n) => `₹${Number(n).toFixed(2)}`

  return (
    <div className="ev-modal-backdrop" onClick={onClose}>
      <div className="ev-modal ev-receipt-modal" onClick={(e) => e.stopPropagation()}>
        <div className="ev-receipt-header">
          <div className="ev-receipt-icon">🎟</div>
          <h2>Booking Receipt</h2>
          <p>{event.event_name}</p>
        </div>

        <div className="ev-receipt-body">
          <div className="ev-field">
            <label className="ev-label">Number of Tickets</label>
            <input
              type="number" min="1" max={event.available_seats} step="1"
              value={tickets}
              onChange={(e) => { setTickets(e.target.value); setPreview(null) }}
              onBlur={() => fetchPreview(tickets, coupon)}
              className="ev-input"
            />
          </div>

          <div className="ev-field">
            <label className="ev-label">Coupon Code (optional)</label>
            <div className="ev-coupon-row">
              <input
                type="text" placeholder="Enter code"
                value={coupon}
                onChange={(e) => { setCoupon(e.target.value.toUpperCase()); setCouponError(''); setPreview(null) }}
                className="ev-input"
              />
              <button type="button" onClick={handleApplyCoupon} disabled={couponChecking} className="ev-btn ev-btn--neutral ev-btn--sm">
                {couponChecking ? '…' : 'Apply'}
              </button>
            </div>
            {couponError && <p className="ev-field-error">{couponError}</p>}
            {preview?.coupon_valid && <p className="ev-field-success">✓ Coupon applied — saving {fp(preview.discount_amount)}</p>}
          </div>

          {!preview && (
            <button type="button" onClick={() => fetchPreview(tickets, coupon)} className="ev-btn ev-btn--neutral ev-btn--sm">
              Calculate Price
            </button>
          )}

          {preview && (
            <div className="ev-price-breakdown">
              <div className="ev-pb-row"><span>Base price ({tickets} × {fp(event.ticket_price)})</span><span>{fp(preview.base_price)}</span></div>
              {preview.discount_amount > 0 && (
                <div className="ev-pb-row ev-pb-row--discount"><span>Coupon discount</span><span>− {fp(preview.discount_amount)}</span></div>
              )}
              <div className="ev-pb-row"><span>GST (18%)</span><span>{fp(preview.gst_18_percent)}</span></div>
              <div className="ev-pb-row"><span>Platform fee (2%)</span><span>{fp(preview.platform_fee_2_percent)}</span></div>
              <div className="ev-pb-row ev-pb-row--total"><span>Total Amount</span><span>{fp(preview.total_amount)}</span></div>
            </div>
          )}
        </div>

        <div className="ev-modal-actions">
          <button type="button" className="ev-btn ev-btn--neutral" onClick={onClose}>Cancel</button>
          <button type="button" className="ev-btn ev-btn--success" onClick={handleConfirm} disabled={booking || !preview}>
            {booking ? 'Confirming…' : 'Confirm Booking'}
          </button>
        </div>
      </div>
    </div>
  )
}

// ─── Message organiser modal ─────────────────────────────────────────────────
function MessageOrgModal({ event, onClose, onStarted }) {
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')

  const handleSend = async () => {
    if (!text.trim()) return
    setSending(true)
    setError('')
    try {
      const res = await api.post(`/api/chat/events/${event.id}/start`, { content: text.trim() })
      onStarted(res.data.conversation_id)
      onClose()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to send. Please try again.')
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="ev-modal-backdrop" onClick={onClose}>
      <div className="ev-modal ev-message-modal" onClick={(e) => e.stopPropagation()}>
        <div className="ev-msg-org-header">
          <span className="ev-msg-org-icon">💬</span>
          <div>
            <h2>Message the Organiser</h2>
            <p className="ev-message-modal-event">{event.event_name}</p>
          </div>
        </div>
        {error && <p className="ev-field-error" style={{ marginBottom: '0.75rem' }}>{error}</p>}
        <textarea
          rows={4}
          placeholder="Type your question or message…"
          value={text}
          onChange={(e) => setText(e.target.value)}
          className="ev-input ev-textarea"
          autoFocus
        />
        <p className="ev-msg-org-hint">After sending, you'll be taken to your chat to continue the conversation.</p>
        <div className="ev-modal-actions">
          <button type="button" className="ev-btn ev-btn--neutral" onClick={onClose}>Cancel</button>
          <button
            type="button"
            className="ev-btn ev-btn--primary"
            onClick={handleSend}
            disabled={!text.trim() || sending}
          >
            {sending ? 'Sending…' : 'Send & Open Chat'}
          </button>
        </div>
      </div>
    </div>
  )
}

// ─── Main EventDetail page ───────────────────────────────────────────────────
function EventDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { token } = useAuth()   // works because this is now same-tab navigation

  const [event, setEvent] = useState(null)
  const [loading, setLoading] = useState(true)
  const [showBooking, setShowBooking] = useState(false)
  const [showMessage, setShowMessage] = useState(false)
  const [toast, setToast] = useState(null)

  useEffect(() => {
    api.get(`/api/events/${id}`)
      .then((r) => setEvent(r.data))
      .catch(() => setEvent(null))
      .finally(() => setLoading(false))
  }, [id])

  const showToast = (type, title, message) => setToast({ type, title, message })

  const handleConfirmBooking = async (tickets, couponCode) => {
    try {
      const res = await api.post(`/api/events/${event.id}/book`, { tickets, coupon_code: couponCode })
      setShowBooking(false)
      const bd = res.data.price_breakdown
      showToast(
        'success',
        'Booking Confirmed! 🎉',
        `${tickets} ticket${tickets > 1 ? 's' : ''} booked. Total paid: ₹${bd.total_amount.toFixed(2)}` +
        (bd.discount_amount > 0 ? ` (saved ₹${bd.discount_amount.toFixed(2)})` : '')
      )
      const updated = await api.get(`/api/events/${event.id}`)
      setEvent(updated.data)
    } catch (err) {
      setShowBooking(false)
      showToast('error', 'Booking Failed', err.response?.data?.detail || 'Please try again.')
    }
  }

  // After conversation starts, navigate to Messages page
  const handleConversationStarted = (convId) => {
    navigate(`/messages?conv=${convId}`)
  }

  if (loading) {
    return (
      <AppPage title="Event Details" description="">
        <p className="ev-loading">Loading event…</p>
      </AppPage>
    )
  }

  if (!event) {
    return (
      <AppPage title="Event Not Found" description="">
        <div className="ev-card ev-empty">
          <p>This event could not be found.</p>
          <button type="button" onClick={() => navigate('/events')} className="ev-btn ev-btn--primary">
            Browse Events
          </button>
        </div>
      </AppPage>
    )
  }

  const soldOut = event.available_seats <= 0
  const started = new Date(event.event_date) <= new Date()
  const unavailable = soldOut || started

  const addressParts = [event.address_line, event.venue, event.city, event.state, event.pincode].filter(Boolean)
  const fullAddress = addressParts.join(', ')

  const eventDate = new Date(event.event_date)
  const dateStr = eventDate.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
  const timeStr = eventDate.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })

  return (
    <AppPage title="" description="">
      {/* Hero — full-bleed above the container, inside AppPage content */}
      <div className="ev-detail-hero">
        {event.image_url
          ? <img src={getImageUrl(event.image_url)} alt={event.event_name} className="ev-detail-hero-img" />
          : <div className="ev-detail-hero-placeholder"><span>🎪</span></div>
        }
        <div className="ev-detail-hero-overlay">
          <div className="ev-detail-hero-content">
            <span className="ev-detail-category">{event.category}</span>
            <h1 className="ev-detail-title">{event.event_name}</h1>
            {unavailable && (
              <span className="ev-badge ev-badge--danger ev-detail-badge">
                {soldOut ? 'Sold Out' : 'Event Started'}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Back link */}
      <button
        type="button"
        onClick={() => navigate(-1)}
        className="ev-btn ev-btn--neutral ev-btn--sm ev-detail-back"
      >
        ← Back
      </button>

      <div className="ev-detail-layout">

        {/* Main column */}
        <div className="ev-detail-main">
          <div className="ev-detail-facts">
            <div className="ev-fact">
              <span className="ev-fact-icon">📅</span>
              <div>
                <span className="ev-fact-label">Date</span>
                <span className="ev-fact-value">{dateStr}</span>
              </div>
            </div>
            <div className="ev-fact">
              <span className="ev-fact-icon">🕐</span>
              <div>
                <span className="ev-fact-label">Time</span>
                <span className="ev-fact-value">{timeStr}</span>
              </div>
            </div>
            <div className="ev-fact">
              <span className="ev-fact-icon">📍</span>
              <div>
                <span className="ev-fact-label">Venue</span>
                <span className="ev-fact-value">{event.venue}</span>
              </div>
            </div>
            <div className="ev-fact">
              <span className="ev-fact-icon">🎫</span>
              <div>
                <span className="ev-fact-label">Available Seats</span>
                <span className="ev-fact-value">{event.available_seats}</span>
              </div>
            </div>
          </div>

          {event.description && (
            <div className="ev-detail-section">
              <h2 className="ev-detail-section-title">About this Event</h2>
              <p className="ev-detail-description">{event.description}</p>
            </div>
          )}

          {fullAddress && (
            <div className="ev-detail-section">
              <h2 className="ev-detail-section-title">Location</h2>
              <div className="ev-detail-address">
                <span className="ev-address-pin">📍</span>
                <div>
                  {event.venue && <p className="ev-address-venue">{event.venue}</p>}
                  {event.address_line && <p>{event.address_line}</p>}
                  <p>
                    {[event.city, event.state].filter(Boolean).join(', ')}
                    {event.pincode ? ` — ${event.pincode}` : ''}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Booking sidebar */}
        <aside className="ev-detail-sidebar">
          <div className="ev-detail-ticket-card">
            <div className="ev-ticket-price-block">
              <span className="ev-ticket-label">Price per ticket</span>
              <span className="ev-ticket-price">₹{Number(event.ticket_price).toFixed(2)}</span>
              <span className="ev-ticket-note">+ 18% GST + 2% platform fee</span>
            </div>

            <dl className="ev-ticket-details">
              <div className="ev-ticket-row"><dt>Category</dt><dd>{event.category}</dd></div>
              <div className="ev-ticket-row"><dt>Available</dt><dd>{event.available_seats} seats</dd></div>
            </dl>

            {token ? (
              <div className="ev-sidebar-actions">
                <button
                  onClick={() => setShowBooking(true)}
                  disabled={unavailable}
                  className="ev-btn ev-btn--success ev-btn--block"
                >
                  {soldOut ? 'Sold Out' : started ? 'Event Started' : 'Book Tickets'}
                </button>

                <button
                  onClick={() => setShowMessage(true)}
                  className="ev-btn ev-btn--block ev-btn--msg-org"
                >
                  💬 Message the Organiser
                </button>
              </div>
            ) : (
              <div className="ev-sidebar-actions">
                <button
                  type="button"
                  onClick={() => navigate('/login')}
                  className="ev-btn ev-btn--success ev-btn--block"
                >
                  Log in to Book Tickets
                </button>
                <p className="ev-login-prompt-sub">
                  New here? <button type="button" onClick={() => navigate('/register')} className="ev-link-btn">Register</button>
                </p>
              </div>
            )}
          </div>
        </aside>
      </div>

      {/* Modals */}
      {showBooking && (
        <BookingReceiptModal
          event={event}
          onClose={() => setShowBooking(false)}
          onConfirm={handleConfirmBooking}
        />
      )}

      {showMessage && (
        <MessageOrgModal
          event={event}
          onClose={() => setShowMessage(false)}
          onStarted={handleConversationStarted}
        />
      )}

      {toast && (
        <ToastDialog
          type={toast.type}
          title={toast.title}
          message={toast.message}
          onClose={() => setToast(null)}
        />
      )}
    </AppPage>
  )
}

export default EventDetail
