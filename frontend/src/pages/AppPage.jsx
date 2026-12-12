import { useEffect, useState, useRef, useCallback } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'
import '../styles/eventora-theme.css'

// ---------------------------------------------------------------------------
// Interactive analog clock time-picker (draggable hands)
// ---------------------------------------------------------------------------
export function ClockTimePicker({ value, onChange }) {
  // value: "HH:MM", onChange: (newValue: "HH:MM") => void
  const svgRef = useRef()
  const [dragging, setDragging] = useState(null) // 'hour' | 'minute'

  const parse = (v) => {
    if (!v) return { h: 12, m: 0 }
    const [hh, mm] = v.split(':').map(Number)
    return { h: hh % 12 || 12, m: mm }
  }

  const { h, m } = parse(value)

  const getAngleFromPointer = useCallback((e, ref) => {
    const rect = ref.current.getBoundingClientRect()
    const cx = rect.left + rect.width / 2
    const cy = rect.top + rect.height / 2
    const clientX = e.touches ? e.touches[0].clientX : e.clientX
    const clientY = e.touches ? e.touches[0].clientY : e.clientY
    const angle = Math.atan2(clientY - cy, clientX - cx) * (180 / Math.PI) + 90
    return (angle + 360) % 360
  }, [])

  const handlePointerMove = useCallback((e) => {
    if (!dragging) return
    const angle = getAngleFromPointer(e, svgRef)
    if (dragging === 'hour') {
      const newH = Math.round(angle / 30) % 12 || 12
      const hh24 = value && parseInt(value.split(':')[0]) >= 12 ? (newH === 12 ? 12 : newH + 12) : (newH === 12 ? 0 : newH)
      const mm = value ? value.split(':')[1] : '00'
      onChange(`${String(hh24).padStart(2, '0')}:${mm}`)
    } else {
      const newM = Math.round(angle / 6) % 60
      const hh = value ? value.split(':')[0] : '12'
      onChange(`${hh}:${String(newM).padStart(2, '0')}`)
    }
  }, [dragging, getAngleFromPointer, onChange, value])

  useEffect(() => {
    const up = () => setDragging(null)
    window.addEventListener('mouseup', up)
    window.addEventListener('touchend', up)
    window.addEventListener('mousemove', handlePointerMove)
    window.addEventListener('touchmove', handlePointerMove, { passive: false })
    return () => {
      window.removeEventListener('mouseup', up)
      window.removeEventListener('touchend', up)
      window.removeEventListener('mousemove', handlePointerMove)
      window.removeEventListener('touchmove', handlePointerMove)
    }
  }, [handlePointerMove])

  const hourAngle = (h % 12) * 30 + m * 0.5
  const minuteAngle = m * 6

  const polar = (angle, r) => ({
    x: 50 + r * Math.sin((angle * Math.PI) / 180),
    y: 50 - r * Math.cos((angle * Math.PI) / 180),
  })

  const hourTip = polar(hourAngle, 26)
  const minuteTip = polar(minuteAngle, 36)

  const displayH = String(value ? parseInt(value.split(':')[0]) : 0).padStart(2, '0')
  const displayM = value ? value.split(':')[1] : '00'

  return (
    <div className="ev-clock-picker">
      <svg
        ref={svgRef}
        className="ev-clock-picker-face"
        viewBox="0 0 100 100"
        style={{ touchAction: 'none', userSelect: 'none' }}
      >
        {/* Face */}
        <circle cx="50" cy="50" r="48" fill="#f1f6ff" stroke="#c7d8f5" strokeWidth="1.5" />

        {/* Hour marks */}
        {Array.from({ length: 12 }, (_, i) => {
          const a = i * 30
          const inner = polar(a, 38)
          const outer = polar(a, 44)
          return <line key={i} x1={inner.x} y1={inner.y} x2={outer.x} y2={outer.y} stroke="#94a3b8" strokeWidth={i % 3 === 0 ? 2 : 1} strokeLinecap="round" />
        })}

        {/* Hour numbers */}
        {[12,1,2,3,4,5,6,7,8,9,10,11].map((n, i) => {
          const p = polar(i * 30, 32)
          return <text key={n} x={p.x} y={p.y} textAnchor="middle" dominantBaseline="central" fontSize="6" fill="#475569" fontWeight="600">{n}</text>
        })}

        {/* Minute hand */}
        <line
          x1="50" y1="50"
          x2={minuteTip.x} y2={minuteTip.y}
          stroke="#2563eb" strokeWidth="2" strokeLinecap="round"
          style={{ cursor: 'grab' }}
          onMouseDown={() => setDragging('minute')}
          onTouchStart={() => setDragging('minute')}
        />
        <circle
          cx={minuteTip.x} cy={minuteTip.y} r="4"
          fill="#2563eb" style={{ cursor: 'grab' }}
          onMouseDown={(e) => { e.stopPropagation(); setDragging('minute') }}
          onTouchStart={(e) => { e.stopPropagation(); setDragging('minute') }}
        />

        {/* Hour hand */}
        <line
          x1="50" y1="50"
          x2={hourTip.x} y2={hourTip.y}
          stroke="#1e3a8a" strokeWidth="3" strokeLinecap="round"
          style={{ cursor: 'grab' }}
          onMouseDown={() => setDragging('hour')}
          onTouchStart={() => setDragging('hour')}
        />
        <circle
          cx={hourTip.x} cy={hourTip.y} r="5"
          fill="#1e3a8a" style={{ cursor: 'grab' }}
          onMouseDown={(e) => { e.stopPropagation(); setDragging('hour') }}
          onTouchStart={(e) => { e.stopPropagation(); setDragging('hour') }}
        />

        {/* Centre pin */}
        <circle cx="50" cy="50" r="3" fill="#1e3a8a" />
      </svg>

      {/* Digital readout + AM/PM toggle */}
      <div className="ev-clock-picker-readout">
        <span className="ev-clock-picker-time">{displayH}:{displayM}</span>
        <div className="ev-clock-picker-ampm">
          {['AM','PM'].map((period) => {
            const isAm = period === 'AM'
            const currentH = value ? parseInt(value.split(':')[0]) : 0
            const active = isAm ? currentH < 12 : currentH >= 12
            return (
              <button
                key={period}
                type="button"
                className={`ev-ampm-btn${active ? ' ev-ampm-btn--active' : ''}`}
                onClick={() => {
                  if (!value) return
                  const [hStr, mStr] = value.split(':')
                  let hh = parseInt(hStr)
                  if (isAm && hh >= 12) hh -= 12
                  if (!isAm && hh < 12) hh += 12
                  onChange(`${String(hh).padStart(2,'0')}:${mStr}`)
                }}
              >
                {period}
              </button>
            )
          })}
        </div>
      </div>
      <p className="ev-clock-picker-hint">Drag the hands to set the time</p>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Shared UI pieces
// ---------------------------------------------------------------------------
export function Notice({ type = 'error', children, onClose }) {
  return (
    <div className={`ev-notice ev-notice--${type}`} role={type === 'error' ? 'alert' : 'status'}>
      <span className="ev-notice-icon" aria-hidden="true">{type === 'error' ? '!' : '✓'}</span>
      <p className="ev-notice-text">{children}</p>
      {onClose && <button type="button" className="ev-notice-close" onClick={onClose} aria-label="Dismiss">×</button>}
    </div>
  )
}

export function ConfirmDialog({ open, title, message, confirmLabel = 'Confirm', cancelLabel = 'Keep it', busy = false, onConfirm, onCancel }) {
  useEffect(() => {
    if (!open) return
    const fn = (e) => { if (e.key === 'Escape') onCancel() }
    window.addEventListener('keydown', fn)
    return () => window.removeEventListener('keydown', fn)
  }, [open, onCancel])
  if (!open) return null
  return (
    <div className="ev-modal-backdrop" onClick={onCancel}>
      <div className="ev-modal" role="alertdialog" aria-modal="true" aria-labelledby="ev-modal-title" onClick={(e) => e.stopPropagation()}>
        <div className="ev-modal-icon" aria-hidden="true">!</div>
        <h2 id="ev-modal-title">{title}</h2>
        <p>{message}</p>
        <div className="ev-modal-actions">
          <button type="button" className="ev-btn ev-btn--neutral" onClick={onCancel} disabled={busy}>{cancelLabel}</button>
          <button type="button" className="ev-btn ev-btn--danger" onClick={onConfirm} disabled={busy}>{confirmLabel}</button>
        </div>
      </div>
    </div>
  )
}

export function ToastDialog({ type = 'success', title, message, onClose }) {
  useEffect(() => {
    const fn = (e) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', fn)
    const t = type === 'success' ? setTimeout(onClose, 4000) : null
    return () => { window.removeEventListener('keydown', fn); clearTimeout(t) }
  }, [])
  const icons = { success: '✓', error: '✕', info: 'ℹ' }
  return (
    <div className="ev-modal-backdrop ev-toast-backdrop" onClick={onClose}>
      <div className={`ev-modal ev-toast ev-toast--${type}`} onClick={(e) => e.stopPropagation()}>
        <div className={`ev-toast-icon ev-toast-icon--${type}`} aria-hidden="true">{icons[type] || '•'}</div>
        <h2>{title}</h2>
        {message && <p>{message}</p>}
        <button type="button" className="ev-btn ev-btn--neutral" onClick={onClose} style={{ marginTop: '1.25rem' }}>OK</button>
      </div>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Profile dropdown
// ---------------------------------------------------------------------------
function ProfileDropdown({ fullName, onLogout }) {
  const [open, setOpen] = useState(false)
  const ref = useRef()
  const navigate = useNavigate()

  useEffect(() => {
    const fn = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', fn)
    return () => document.removeEventListener('mousedown', fn)
  }, [])

  const initials = (fullName || 'U').split(' ').map((w) => w[0]).join('').slice(0, 2).toUpperCase()

  return (
    <div className="ev-profile-dropdown" ref={ref}>
      <button type="button" className="ev-profile-btn" onClick={() => setOpen((o) => !o)}>
        <span className="ev-profile-initials">{initials}</span>
        <span className="ev-profile-name-pill">{fullName}</span>
        <span className="ev-chevron">{open ? '▲' : '▼'}</span>
      </button>
      {open && (
        <div className="ev-dropdown-menu">
          <button type="button" className="ev-dropdown-item" onClick={() => { setOpen(false); navigate('/profile') }}>
            <span>👤</span> My Profile
          </button>
          <button type="button" className="ev-dropdown-item" onClick={() => { setOpen(false); navigate('/messages') }}>
            <span>💬</span> Messages
          </button>
          <div className="ev-dropdown-divider" />
          <button type="button" className="ev-dropdown-item ev-dropdown-item--danger" onClick={() => { setOpen(false); onLogout() }}>
            <span>🚪</span> Logout
          </button>
        </div>
      )}
    </div>
  )
}

function UnreadBadge() {
  const [count, setCount] = useState(0)
  useEffect(() => {
    const fetch = () => {
      api.get('/api/chat/unread-count').then((r) => setCount(r.data.unread_count)).catch(() => {})
    }
    fetch()
    const t = setInterval(fetch, 20000)
    return () => clearInterval(t)
  }, [])
  if (!count) return null
  return <span className="ev-unread-badge">{count > 9 ? '9+' : count}</span>
}

// ---------------------------------------------------------------------------
// AppPage layout
// ---------------------------------------------------------------------------
const perks = [
  { title: 'Find the right event', text: 'Search by name, venue, date and price.' },
  { title: 'Book in a few clicks', text: 'Pick your tickets and you are done.' },
  { title: 'Stay in control', text: 'Review or cancel your bookings anytime.' },
]

function AppPage({ title, description, children, auth = false }) {
  const { role, fullName, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => { logout(); navigate('/login') }
  const navClass = ({ isActive }) => `ev-nav-link${isActive ? ' is-active' : ''}`

  return (
    <main className={`eventora-page${auth ? ' eventora-page--auth' : ''}`}>
      <div className="eventora-container">
        <header className="eventora-banner">
          <div className="eventora-topbar">
            <div className="eventora-brand">
              <div className="eventora-mark" aria-hidden="true">E</div>
              <div>
                <p className="eventora-name">Eventora</p>
                <p className="eventora-tagline">Find your next unforgettable event.</p>
              </div>
            </div>

            {role && (
              <nav className="eventora-actions" aria-label="Main">
                {role === 'customer' && (
                  <>
                    <NavLink to="/events" className={navClass}>Browse Events</NavLink>
                    <NavLink to="/my-bookings" className={navClass}>My Bookings</NavLink>
                    <NavLink to="/messages" className={navClass}>
                      Messages <UnreadBadge />
                    </NavLink>
                  </>
                )}
                {role === 'admin' && (
                  <>
                    <NavLink to="/admin" end className={navClass}>Manage Events</NavLink>
                    <NavLink to="/admin/create" className={navClass}>Add Event</NavLink>
                    <NavLink to="/admin/coupons" className={navClass}>Coupons</NavLink>
                    <NavLink to="/messages" className={navClass}>
                      Messages <UnreadBadge />
                    </NavLink>
                  </>
                )}
                <ProfileDropdown fullName={fullName || 'Account'} onLogout={handleLogout} />
              </nav>
            )}
          </div>

          {/* Banner heading only — clock removed */}
          <div className="eventora-hero eventora-hero--no-clock">
            <div className="eventora-page-heading">
              <h1>{title}</h1>
              <p>{description}</p>
            </div>
          </div>
        </header>

        <section className="eventora-content">
          {auth ? (
            <div className="ev-auth">
              <aside className="ev-auth-aside">
                <h2>Your next great night out starts here.</h2>
                <p>One account for discovering events and managing every ticket you book.</p>
                <ul className="ev-perks">
                  {perks.map((perk) => (
                    <li key={perk.title} className="ev-perk">
                      <span className="ev-perk-dot" aria-hidden="true" />
                      <div><strong>{perk.title}</strong><span>{perk.text}</span></div>
                    </li>
                  ))}
                </ul>
              </aside>
              <div className="ev-card ev-auth-card">{children}</div>
            </div>
          ) : children}
        </section>
      </div>
    </main>
  )
}

export default AppPage
