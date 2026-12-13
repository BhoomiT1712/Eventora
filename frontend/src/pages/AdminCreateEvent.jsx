/**
 * Admin — Add / Edit Event page (/admin/create)
 * Also handles the Edit flow: arrives with location.state.editEvent populated.
 */
import AppPage, { ToastDialog, ClockTimePicker } from './AppPage'
import { useEffect, useState, useRef } from 'react'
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
const initialForm = {
  event_name: '', description: '', venue: '',
  address_line: '', city: '', state: '', pincode: '',
  category: '', event_date: '', ticket_price: '', available_seats: '',
}

function AdminCreateEvent() {
  const { role } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const fileInputRef = useRef()

  // If arrived via Edit button, location.state.editEvent is populated
  const editEvent = location.state?.editEvent ?? null
  const editingId = editEvent?.id ?? null

  const [formData, setFormData] = useState(initialForm)
  const [eventDateOnly, setEventDateOnly] = useState('')
  const [eventTimeOnly, setEventTimeOnly] = useState('')
  const [imageFile, setImageFile] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [saving, setSaving] = useState(false)
  const [toast, setToast] = useState(null)

  const todayDate = new Date().toISOString().split('T')[0]
  const showToast = (type, title, message) => setToast({ type, title, message })

  // Pre-fill form when editing
  useEffect(() => {
    if (editEvent) {
      const dt = editEvent.event_date.slice(0, 16)
      const datePart = dt.split('T')[0]
      const timePart = dt.split('T')[1]
      setEventDateOnly(datePart)
      setEventTimeOnly(timePart)
      setFormData({
        event_name: editEvent.event_name,
        description: editEvent.description || '',
        venue: editEvent.venue,
        address_line: editEvent.address_line || '',
        city: editEvent.city || '',
        state: editEvent.state || '',
        pincode: editEvent.pincode || '',
        category: editEvent.category,
        event_date: dt,
        ticket_price: editEvent.ticket_price,
        available_seats: editEvent.available_seats,
      })
      setImagePreview(editEvent.image_url ? getImageUrl(editEvent.image_url) : null)
    }
  }, [])

  if (role !== 'admin') return <Navigate to="/login" replace />

  // ── Helpers ────────────────────────────────────────────────────────────────
  const syncDateTime = (date, time) => {
    setFormData((p) => ({ ...p, event_date: date && time ? `${date}T${time}` : '' }))
  }

  const handleDateChange = (e) => {
    setEventDateOnly(e.target.value)
    syncDateTime(e.target.value, eventTimeOnly)
  }

  const handleTimeChange = (t) => {
    setEventTimeOnly(t)
    syncDateTime(eventDateOnly, t)
  }

  const handleChange = (e) => setFormData((p) => ({ ...p, [e.target.name]: e.target.value }))

  const applyImage = (file) => {
    if (!file) return
    setImageFile(file)
    setImagePreview(URL.createObjectURL(file))
  }

  const handleImageChange = (e) => applyImage(e.target.files[0])

  const handleDrop = (e) => {
    e.preventDefault(); setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file && file.type.startsWith('image/')) applyImage(file)
  }

  const removeImage = () => {
    setImageFile(null); setImagePreview(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  // ── Submit ─────────────────────────────────────────────────────────────────
  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!formData.event_name.trim() || !formData.venue.trim() || !formData.category.trim() ||
        !formData.ticket_price || !formData.available_seats || !formData.event_date) {
      showToast('error', 'Missing Fields', 'Fill in all required fields including date and time.')
      return
    }

    const price = parseFloat(formData.ticket_price)
    const seats = Number(formData.available_seats)
    if (!isFinite(price) || price <= 0) { showToast('error', 'Invalid Price', 'Ticket price must be greater than zero.'); return }
    if (!Number.isInteger(seats) || seats < 0) { showToast('error', 'Invalid Seats', 'Available seats must be a whole number.'); return }
    if (new Date(formData.event_date) <= new Date()) { showToast('error', 'Invalid Date', 'Event date must be in the future.'); return }

    const eventData = {
      event_name: formData.event_name,
      description: formData.description || null,
      venue: formData.venue,
      address_line: formData.address_line || null,
      city: formData.city || null,
      state: formData.state || null,
      pincode: formData.pincode || null,
      category: formData.category,
      event_date: formData.event_date,
      ticket_price: price,
      available_seats: seats,
    }

    try {
      setSaving(true)
      let eventId = editingId

      if (editingId) {
        await api.put(`/api/events/${editingId}`, eventData)
      } else {
        const res = await api.post('/api/events', eventData)
        eventId = res.data.event_id
      }

      if (imageFile && eventId) {
        const fd = new FormData()
        fd.append('file', imageFile)
        await api.post(`/api/events/${eventId}/upload-image`, fd, {
          headers: { 'Content-Type': 'multipart/form-data' },
        })
      }

      // Navigate back to manage events with a success flag
      navigate('/admin', {
        state: {
          toast: {
            type: 'success',
            title: editingId ? 'Event Updated' : 'Event Created',
            message: editingId
              ? `"${formData.event_name}" has been updated.`
              : `"${formData.event_name}" has been created.`,
          },
        },
      })
    } catch (err) {
      showToast('error', 'Save Failed', err.response?.data?.detail || 'Please try again.')
    } finally {
      setSaving(false)
    }
  }

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <AppPage
      title={editingId ? 'Edit Event' : 'Add New Event'}
      description={editingId ? 'Update the details of this event.' : 'Fill in the details to create a new event.'}
    >
      {/* Back button */}
      <div className="ev-admin-page-header">
        <button type="button" onClick={() => navigate('/admin')} className="ev-btn ev-btn--neutral ev-btn--sm">
          ← Back to Manage Events
        </button>
      </div>

      <div className="ev-card">
        <form onSubmit={handleSubmit} noValidate className="ev-form-grid">

          <div className="ev-field">
            <label htmlFor="event_name" className="ev-label">Event Name <span className="ev-required">*</span></label>
            <input id="event_name" type="text" name="event_name" value={formData.event_name} onChange={handleChange} required className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="category" className="ev-label">Category <span className="ev-required">*</span></label>
            <input id="category" type="text" name="category" value={formData.category} onChange={handleChange} required className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="ticket_price" className="ev-label">Ticket Price (₹) <span className="ev-required">*</span></label>
            <input id="ticket_price" type="number" name="ticket_price" value={formData.ticket_price} onChange={handleChange} min="0.01" step="0.01" required className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="available_seats" className="ev-label">Available Seats <span className="ev-required">*</span></label>
            <input id="available_seats" type="number" name="available_seats" value={formData.available_seats} onChange={handleChange} min="0" step="1" required className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="venue" className="ev-label">Venue Name <span className="ev-required">*</span></label>
            <input id="venue" type="text" name="venue" value={formData.venue} onChange={handleChange} placeholder="Hall / Arena / Stadium" required className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="city" className="ev-label">City</label>
            <input id="city" type="text" name="city" value={formData.city} onChange={handleChange} className="ev-input" />
          </div>

          <div className="ev-field ev-field--full">
            <label htmlFor="address_line" className="ev-label">Street / Address Line</label>
            <input id="address_line" type="text" name="address_line" value={formData.address_line} onChange={handleChange} placeholder="Building no., Street name" className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="state" className="ev-label">State</label>
            <input id="state" type="text" name="state" value={formData.state} onChange={handleChange} className="ev-input" />
          </div>

          <div className="ev-field">
            <label htmlFor="pincode" className="ev-label">Pincode</label>
            <input id="pincode" type="text" name="pincode" value={formData.pincode} onChange={handleChange} placeholder="e.g. 400001" className="ev-input" />
          </div>

          {/* Date + interactive clock */}
          <div className="ev-field ev-field--full">
            <label className="ev-label">Event Date and Time <span className="ev-required">*</span></label>
            <div className="ev-datetime-picker">
              <div className="ev-datetime-date">
                <label htmlFor="event_date_only" className="ev-label ev-label--sub">Date</label>
                <input
                  id="event_date_only"
                  type="date"
                  min={todayDate}
                  value={eventDateOnly}
                  onChange={handleDateChange}
                  className="ev-input"
                />
              </div>
              <div className="ev-datetime-clock">
                <label className="ev-label ev-label--sub">Time — drag the hands</label>
                <ClockTimePicker value={eventTimeOnly} onChange={handleTimeChange} />
              </div>
            </div>
            {formData.event_date && (
              <p className="ev-datetime-preview">
                Selected: <strong>
                  {new Date(formData.event_date).toLocaleString('en-GB', {
                    weekday: 'short', day: 'numeric', month: 'short',
                    year: 'numeric', hour: '2-digit', minute: '2-digit',
                  })}
                </strong>
              </p>
            )}
          </div>

          {/* Description */}
          <div className="ev-field ev-field--full">
            <label htmlFor="description" className="ev-label">Event Description</label>
            <textarea
              id="description" name="description" value={formData.description}
              onChange={handleChange} rows={4}
              placeholder="Describe the event — lineup, schedule, what to expect…"
              className="ev-input ev-textarea"
            />
          </div>

          {/* Image upload */}
          <div className="ev-field ev-field--full">
            <label className="ev-label">Event Image</label>
            <div
              className={`ev-upload-zone${dragOver ? ' ev-upload-zone--drag' : ''}${imagePreview ? ' ev-upload-zone--has-image' : ''}`}
              onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
              onDragLeave={() => setDragOver(false)}
              onDrop={handleDrop}
              onClick={() => !imagePreview && fileInputRef.current.click()}
            >
              {imagePreview ? (
                <div className="ev-upload-preview">
                  <img src={imagePreview} alt="Preview" />
                  <div className="ev-upload-preview-actions">
                    <button type="button" className="ev-btn ev-btn--warning ev-btn--sm" onClick={(e) => { e.stopPropagation(); fileInputRef.current.click() }}>
                      Change Image
                    </button>
                    <button type="button" className="ev-btn ev-btn--danger ev-btn--sm" onClick={(e) => { e.stopPropagation(); removeImage() }}>
                      Remove
                    </button>
                  </div>
                </div>
              ) : (
                <div className="ev-upload-prompt">
                  <div className="ev-upload-icon">🖼</div>
                  <p className="ev-upload-title">Drag &amp; drop an image here</p>
                  <p className="ev-upload-sub">or</p>
                  <button type="button" className="ev-btn ev-btn--primary ev-btn--sm" onClick={(e) => { e.stopPropagation(); fileInputRef.current.click() }}>
                    Browse Files
                  </button>
                  <p className="ev-upload-formats">JPEG · PNG · GIF · WEBP</p>
                </div>
              )}
            </div>
            <input
              type="file" accept="image/jpeg,image/png,image/gif,image/webp"
              onChange={handleImageChange} ref={fileInputRef}
              className="ev-hidden"
            />
          </div>

          <div className="ev-form-actions">
            <button type="submit" disabled={saving} className="ev-btn ev-btn--primary">
              {saving ? 'Saving…' : editingId ? 'Update Event' : 'Create Event'}
            </button>
            <button type="button" onClick={() => navigate('/admin')} className="ev-btn ev-btn--neutral">
              Cancel
            </button>
          </div>
        </form>
      </div>

      {toast && (
        <ToastDialog type={toast.type} title={toast.title} message={toast.message} onClose={() => setToast(null)} />
      )}
    </AppPage>
  )
}

export default AdminCreateEvent
