import AppPage from './AppPage'
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'

const emptyFilters = {
  event_name: '',
  venue: '',
  category: '',
  start_date: '',
  end_date: '',
  min_price: '',
  max_price: '',
}
const getImageUrl = (imageUrl) => {
  if (!imageUrl) return ''

  const backendUrl = api.defaults.baseURL.replace(/\/$/, '')

  // Handle old image URLs saved with localhost
  if (imageUrl.startsWith('http://127.0.0.1:8000')) {
    return imageUrl.replace('http://127.0.0.1:8000', backendUrl)
  }

  if (imageUrl.startsWith('http://localhost:8000')) {
    return imageUrl.replace('http://localhost:8000', backendUrl)
  }

  // Handle relative image paths
  if (imageUrl.startsWith('/')) {
    return `${backendUrl}${imageUrl}`
  }

  return imageUrl
}
function Events() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [filters, setFilters] = useState(emptyFilters)
  const navigate = useNavigate()

  const fetchEvents = async (currentFilters = filters) => {
    try {
      setError('')
      const params = {}
      Object.entries(currentFilters).forEach(([k, v]) => { if (v !== '') params[k] = v })
      if (params.start_date) params.start_date = `${params.start_date}T00:00:00`
      if (params.end_date) params.end_date = `${params.end_date}T23:59:59`
      const res = await api.get('/api/events/search', { params })
      setEvents(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load events.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchEvents() }, [])

  const handleFilterChange = (e) => setFilters((p) => ({ ...p, [e.target.name]: e.target.value }))
  const handleSearch = (e) => { e.preventDefault(); fetchEvents(filters) }
  const handleClear = () => { setFilters(emptyFilters); fetchEvents(emptyFilters) }

  const openDetail = (eventId) => {
    navigate(`/events/${eventId}`)
  }

  return (
    <AppPage title="Upcoming Events" description="Explore and book your favourite events.">
      {error && (
        <div className="ev-notice ev-notice--error" role="alert">
          <span className="ev-notice-icon" aria-hidden="true">!</span>
          <p className="ev-notice-text">{error}</p>
          <button type="button" className="ev-notice-close" onClick={() => setError('')}>×</button>
        </div>
      )}

      {loading ? (
        <p className="ev-loading">Loading events…</p>
      ) : (
        <div className="ev-events-layout">
          {/* Filters sidebar */}
          <aside className="ev-card ev-filters">
            <h2 className="ev-card-title">Search & Filter</h2>
            <form onSubmit={handleSearch} className="ev-filter-form">
              {[
                { name: 'event_name', label: 'Event Name', type: 'text', placeholder: 'Search name' },
                { name: 'venue',      label: 'Venue',      type: 'text', placeholder: 'Search venue' },
                { name: 'category',   label: 'Category',   type: 'text', placeholder: 'Category' },
              ].map(({ name, label, type, placeholder }) => (
                <div key={name} className="ev-field">
                  <label htmlFor={name} className="ev-label">{label}</label>
                  <input id={name} type={type} name={name} placeholder={placeholder} value={filters[name]} onChange={handleFilterChange} className="ev-input" />
                </div>
              ))}
              <div className="ev-field">
                <label htmlFor="start_date" className="ev-label">From Date</label>
                <input id="start_date" type="date" name="start_date" value={filters.start_date} onChange={handleFilterChange} className="ev-input" />
              </div>
              <div className="ev-field">
                <label htmlFor="end_date" className="ev-label">To Date</label>
                <input id="end_date" type="date" name="end_date" value={filters.end_date} onChange={handleFilterChange} min={filters.start_date || undefined} className="ev-input" />
              </div>
              <div className="ev-field">
                <label htmlFor="min_price" className="ev-label">Min Price (₹)</label>
                <input id="min_price" type="number" name="min_price" placeholder="Min" min="0" value={filters.min_price} onChange={handleFilterChange} className="ev-input" />
              </div>
              <div className="ev-field">
                <label htmlFor="max_price" className="ev-label">Max Price (₹)</label>
                <input id="max_price" type="number" name="max_price" placeholder="Max" min="0" value={filters.max_price} onChange={handleFilterChange} className="ev-input" />
              </div>
              <div className="ev-filter-actions">
                <button type="submit" className="ev-btn ev-btn--primary ev-btn--block">Search</button>
                <button type="button" onClick={handleClear} className="ev-btn ev-btn--neutral ev-btn--block">Clear Filters</button>
              </div>
            </form>
          </aside>

          {/* Event cards — image, name, date, price only */}
          <div>
            {events.length === 0 ? (
              <div className="ev-card ev-empty">
                <p>No upcoming events found matching your search.</p>
              </div>
            ) : (
              <div className="ev-grid">
                {events.map((event) => {
                  const soldOut = event.available_seats <= 0
                  const started = new Date(event.event_date) <= new Date()
                  const unavailable = soldOut || started

                  return (
                    <article key={event.id} className="ev-card ev-event-card ev-event-card--minimal">
                      <div className="ev-event-image ev-event-image--card" onClick={() => openDetail(event.id)}>
                        {event.image_url
                          ?<img src={getImageUrl(event.image_url)} alt={event.event_name} />
                          : <div className="ev-event-image-placeholder"><span>🎪</span></div>
                        }
                        {unavailable && (
                          <div className="ev-event-image-overlay">
                            <span className="ev-badge ev-badge--danger">{soldOut ? 'Sold Out' : 'Started'}</span>
                          </div>
                        )}
                      </div>

                      <div className="ev-event-card-body">
                        <h3 className="ev-event-card-name" onClick={() => openDetail(event.id)}>{event.event_name}</h3>
                        <div className="ev-event-card-meta">
                          <span className="ev-event-card-date">
                            📅 {new Date(event.event_date).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })}
                          </span>
                          <span className="ev-event-card-price">₹{Number(event.ticket_price).toFixed(2)}</span>
                        </div>
                        <p className="ev-event-card-venue">📍 {event.venue}{event.city ? `, ${event.city}` : ''}</p>
                      </div>

                      <div className="ev-card-footer">
                        <button
                          type="button"
                          onClick={() => openDetail(event.id)}
                          className={`ev-btn ev-btn--block ${unavailable ? 'ev-btn--neutral' : 'ev-btn--primary'}`}
                        >
                          {unavailable ? 'View Details' : 'View Details & Book'}
                        </button>
                      </div>
                    </article>
                  )
                })}
              </div>
            )}
          </div>
        </div>
      )}
    </AppPage>
  )
}

export default Events
