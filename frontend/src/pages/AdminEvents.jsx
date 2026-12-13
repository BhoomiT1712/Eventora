/**
 * Admin — Manage Events page (/admin)
 * Shows the events table with Edit / Delete / Add Seats.
 * "Add New Event" button navigates to /admin/create.
 */
import AppPage, { ConfirmDialog, ToastDialog } from './AppPage'
import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useLocation } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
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
function AdminEvents() {
  const { role } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState(location.state?.toast ?? null)  // show toast passed from create/edit page
  const [deleteTarget, setDeleteTarget] = useState(null)
  const [seatEventId, setSeatEventId] = useState(null)
  const [seatCount, setSeatCount] = useState('')

  const showToast = (type, title, message) => setToast({ type, title, message })

  const fetchEvents = async () => {
    try {
      const res = await api.get('/api/admin/events')
      setEvents(res.data)
    } catch (err) {
      showToast('error', 'Error', err.response?.data?.detail || 'Failed to load events.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (role === 'admin') fetchEvents()
  }, [role])

  if (role !== 'admin') return <Navigate to="/login" replace />

  const handleDelete = (event) => {
    if (event.has_bookings) {
      showToast('error', 'Cannot Delete', 'This event has existing bookings.')
      return
    }
    setDeleteTarget(event)
  }

  const handleConfirmDelete = async () => {
    const event = deleteTarget
    setDeleteTarget(null)
    try {
      await api.delete(`/api/events/${event.id}`)
      showToast('success', 'Event Deleted', `"${event.event_name}" has been removed.`)
      await fetchEvents()
    } catch (err) {
      showToast('error', 'Delete Failed', err.response?.data?.detail || 'Please try again.')
    }
  }

  const handleAddSeats = async (eventId) => {
    const seats = Number(seatCount)
    if (!Number.isInteger(seats) || seats < 1) {
      showToast('error', 'Invalid Input', 'Enter a whole number of seats (1 or more).')
      return
    }
    try {
      await api.post(`/api/events/${eventId}/add-seats`, { seats })
      showToast('success', 'Seats Added', `${seats} seat${seats > 1 ? 's' : ''} added.`)
      setSeatEventId(null)
      setSeatCount('')
      await fetchEvents()
    } catch (err) {
      showToast('error', 'Error', err.response?.data?.detail || 'Unable to add seats.')
    }
  }

  return (
    <AppPage title="Manage Events" description="View, edit, and manage all your events.">
      <div className="ev-admin-page-header">
        <h2 className="ev-admin-page-title">All Events</h2>
        <button
          type="button"
          onClick={() => navigate('/admin/create')}
          className="ev-btn ev-btn--primary"
        >
          + Add New Event
        </button>
      </div>

      {loading ? (
        <p className="ev-loading">Loading events…</p>
      ) : events.length === 0 ? (
        <div className="ev-card ev-empty">
          <p>No events yet.</p>
          <button type="button" onClick={() => navigate('/admin/create')} className="ev-btn ev-btn--primary">
            Create your first event
          </button>
        </div>
      ) : (
        <div className="ev-card">
          <div className="ev-table-wrap">
            <table className="ev-table">
              <thead>
                <tr>
                  <th>Image</th>
                  <th>Event</th>
                  <th>Location</th>
                  <th>Date &amp; Time</th>
                  <th>Price</th>
                  <th>Seats</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {events.map((event) => (
                  <tr key={event.id}>
                    <td>
                      {event.image_url
                        ?<img src={getImageUrl(event.image_url)} alt={event.event_name} className="ev-thumb" />
                        : <div className="ev-thumb-placeholder">🎪</div>}
                    </td>

                    <td className="ev-cell-strong">
                      <span className="ev-event-table-name">{event.event_name}</span>
                      <span className="ev-event-table-cat">{event.category}</span>
                      {event.description && (
                        <span className="ev-hint ev-description-hint">
                          {event.description.slice(0, 55)}{event.description.length > 55 ? '…' : ''}
                        </span>
                      )}
                      {event.has_bookings && <span className="ev-hint ev-hint--bookings">Has bookings</span>}
                    </td>

                    <td>
                      <span>{event.venue}</span>
                      {(event.city || event.state) && (
                        <span className="ev-hint">{[event.city, event.state].filter(Boolean).join(', ')}</span>
                      )}
                    </td>

                    <td>
                      <span>{new Date(event.event_date).toLocaleDateString('en-GB')}</span>
                      <span className="ev-hint">
                        {new Date(event.event_date).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </td>

                    <td className="ev-cell-price">₹{Number(event.ticket_price).toFixed(2)}</td>
                    <td className="ev-cell-seats">{event.available_seats}</td>

                    <td>
                      <div className="ev-action-btns">
                        <button
                          onClick={() => navigate('/admin/create', { state: { editEvent: event } })}
                          className="ev-action-btn ev-action-btn--edit"
                        >
                          ✏ Edit
                        </button>
                        <button
                          onClick={() => handleDelete(event)}
                          disabled={event.has_bookings}
                          title={event.has_bookings ? 'Has bookings — cannot delete' : ''}
                          className="ev-action-btn ev-action-btn--delete"
                        >
                          🗑 Delete
                        </button>
                        <button
                          onClick={() => { setSeatEventId(event.id); setSeatCount('') }}
                          className="ev-action-btn ev-action-btn--seats"
                        >
                          ➕ Seats
                        </button>
                      </div>

                      {seatEventId === event.id && (
                        <div className="ev-seat-inline">
                          <input
                            type="number" min="1" step="1" placeholder="# to add"
                            value={seatCount}
                            onChange={(e) => setSeatCount(e.target.value)}
                            className="ev-input ev-input--xs"
                          />
                          <button onClick={() => handleAddSeats(event.id)} className="ev-action-btn ev-action-btn--seats">Add</button>
                          <button onClick={() => setSeatEventId(null)} className="ev-action-btn ev-action-btn--cancel">✕</button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <ConfirmDialog
        open={deleteTarget !== null}
        title="Delete this event?"
        message={deleteTarget ? `"${deleteTarget.event_name}" will be removed permanently.` : ''}
        confirmLabel="Delete Event"
        cancelLabel="Keep Event"
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />

      {toast && (
        <ToastDialog type={toast.type} title={toast.title} message={toast.message} onClose={() => setToast(null)} />
      )}
    </AppPage>
  )
}

export default AdminEvents
