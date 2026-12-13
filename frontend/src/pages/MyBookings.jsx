import AppPage, { ConfirmDialog, ToastDialog } from './AppPage'
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'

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
const FILTERS = [
  { key: 'all', label: 'All' },
  { key: 'upcoming', label: 'Upcoming' },
  { key: 'attended', label: 'Attended' },
  { key: 'cancelled', label: 'Cancelled' },
]

function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState(null)
  const [cancelTarget, setCancelTarget] = useState(null)
  const [cancellingId, setCancellingId] = useState(null)
  const [activeFilter, setActiveFilter] = useState('all')
  const navigate = useNavigate()

  const showToast = (type, title, message) => setToast({ type, title, message })

  const fetchBookings = async (filter = activeFilter) => {
    try {
      const res = await api.get('/api/bookings/me', { params: { filter } })
      setBookings(res.data)
    } catch (err) {
      showToast('error', 'Error', err.response?.data?.detail || 'Failed to load bookings.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchBookings() }, [])

  const handleFilterChange = (key) => {
    setActiveFilter(key)
    setLoading(true)
    fetchBookings(key)
  }

  const handleConfirmCancel = async () => {
    const bookingId = cancelTarget
    setCancelTarget(null)
    try {
      setCancellingId(bookingId)
      await api.post(`/api/bookings/${bookingId}/cancel`)
      showToast('success', 'Booking Cancelled', 'Your booking has been cancelled and seats released.')
      await fetchBookings(activeFilter)
    } catch (err) {
      showToast('error', 'Cancellation Failed', err.response?.data?.detail || 'Please try again.')
    } finally {
      setCancellingId(null)
    }
  }

  const emptyMessages = {
    all: "You haven't booked any events yet.",
    upcoming: 'No upcoming bookings.',
    attended: 'No attended events.',
    cancelled: 'No cancelled bookings.',
  }

  return (
    <AppPage title="My Bookings" description="View and manage your event bookings.">
      {/* Filter tabs */}
      <div className="ev-tabs ev-booking-tabs">
        {FILTERS.map(({ key, label }) => (
          <button key={key} type="button" className={`ev-tab${activeFilter === key ? ' ev-tab--active' : ''}`} onClick={() => handleFilterChange(key)}>
            {label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="ev-loading">Loading bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="ev-card ev-empty">
          <p>{emptyMessages[activeFilter]}</p>
          {activeFilter === 'all' && (
            <button onClick={() => navigate('/events')} className="ev-btn ev-btn--primary">Explore Events</button>
          )}
        </div>
      ) : (
        <div className="ev-grid">
          {bookings.map((booking) => {
            const eventStarted = new Date(booking.event_date) <= new Date()
            const cancelled = booking.status === 'cancelled'
            const hasDiscount = booking.discount_amount > 0

            return (
              <article key={booking.id} className="ev-card ev-event-card">
                {booking.image_url && (
                  <div className="ev-event-image ev-event-image--card">
                    <img src={getImageUrl(booking.image_url)} alt={booking.event_name} />
                  </div>
                )}

                <div className="ev-event-head">
                  <h3>{booking.event_name}</h3>
                  <span className={`ev-badge ${cancelled ? 'ev-badge--danger' : eventStarted ? 'ev-badge--muted' : 'ev-badge--success'}`}>
                    {cancelled ? 'Cancelled' : eventStarted ? 'Attended' : 'Upcoming'}
                  </span>
                </div>

                <dl className="ev-details">
                  <div className="ev-detail"><dt>Venue</dt><dd>{booking.venue}{booking.city ? `, ${booking.city}` : ''}</dd></div>
                  <div className="ev-detail"><dt>Category</dt><dd>{booking.category}</dd></div>
                  <div className="ev-detail"><dt>Event Date</dt><dd>{new Date(booking.event_date).toLocaleDateString('en-GB')}</dd></div>
                  <div className="ev-detail"><dt>Tickets</dt><dd>{booking.tickets}</dd></div>
                  <div className="ev-detail"><dt>Base Price</dt><dd>₹{Number(booking.base_price).toFixed(2)}</dd></div>
                  {hasDiscount && (
                    <div className="ev-detail ev-detail--discount">
                      <dt>Coupon{booking.coupon_code ? ` (${booking.coupon_code})` : ''}</dt>
                      <dd>− ₹{Number(booking.discount_amount).toFixed(2)}</dd>
                    </div>
                  )}
                  <div className="ev-detail"><dt>GST (18%)</dt><dd>₹{Number(booking.gst_amount).toFixed(2)}</dd></div>
                  <div className="ev-detail"><dt>Platform Fee (2%)</dt><dd>₹{Number(booking.platform_fee).toFixed(2)}</dd></div>
                  <div className="ev-detail ev-detail--total"><dt>Total Paid</dt><dd>₹{Number(booking.total_price).toFixed(2)}</dd></div>
                  <div className="ev-detail"><dt>Booked On</dt><dd>{new Date(booking.booking_date).toLocaleDateString('en-GB')}</dd></div>
                </dl>

                <div className="ev-card-footer">
                  {cancelled ? (
                    <p className="ev-hint ev-hint--danger">This booking has been cancelled.</p>
                  ) : eventStarted ? (
                    <p className="ev-hint">The event has already taken place.</p>
                  ) : (
                    <button onClick={() => setCancelTarget(booking.id)} disabled={cancellingId === booking.id} className="ev-btn ev-btn--danger ev-btn--block">
                      {cancellingId === booking.id ? 'Cancelling…' : 'Cancel Booking'}
                    </button>
                  )}
                </div>
              </article>
            )
          })}
        </div>
      )}

      <ConfirmDialog
        open={cancelTarget !== null}
        title="Cancel this booking?"
        message="Your tickets will be released and this cannot be undone."
        confirmLabel="Cancel Booking"
        cancelLabel="Keep Booking"
        onConfirm={handleConfirmCancel}
        onCancel={() => setCancelTarget(null)}
      />

      {toast && <ToastDialog type={toast.type} title={toast.title} message={toast.message} onClose={() => setToast(null)} />}
    </AppPage>
  )
}

export default MyBookings
