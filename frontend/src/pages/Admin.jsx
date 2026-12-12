/**
 * Admin — Coupon Codes page (/admin/coupons)
 * Events management was split to AdminEvents (/admin) and AdminCreateEvent (/admin/create).
 */
import AppPage, { ConfirmDialog, ToastDialog } from './AppPage'
import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'

function Admin() {
  const { role } = useAuth()

  const [coupons, setCoupons] = useState([])
  const [loading, setLoading] = useState(true)
  const [couponForm, setCouponForm] = useState({ code: '', discount_percent: '' })
  const [savingCoupon, setSavingCoupon] = useState(false)
  const [deleteCouponTarget, setDeleteCouponTarget] = useState(null)
  const [toast, setToast] = useState(null)

  const showToast = (type, title, message) => setToast({ type, title, message })

  const fetchCoupons = async () => {
    try {
      const res = await api.get('/api/coupons')
      setCoupons(res.data)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => {
    if (role === 'admin') fetchCoupons()
  }, [role])

  if (role !== 'admin') return <Navigate to="/login" replace />

  const handleCouponSubmit = async (e) => {
    e.preventDefault()
    if (!couponForm.code.trim() || !couponForm.discount_percent) {
      showToast('error', 'Missing Fields', 'Enter code and discount %.')
      return
    }
    const pct = parseFloat(couponForm.discount_percent)
    if (!isFinite(pct) || pct <= 0 || pct > 100) {
      showToast('error', 'Invalid Discount', 'Discount must be between 1 and 100.')
      return
    }
    try {
      setSavingCoupon(true)
      await api.post('/api/coupons', { code: couponForm.code, discount_percent: pct })
      showToast('success', 'Coupon Created', `"${couponForm.code.toUpperCase()}" is now active.`)
      setCouponForm({ code: '', discount_percent: '' })
      await fetchCoupons()
    } catch (err) {
      showToast('error', 'Error', err.response?.data?.detail || 'Unable to create coupon.')
    } finally {
      setSavingCoupon(false)
    }
  }

  const handleToggleCoupon = async (coupon) => {
    try {
      await api.patch(`/api/coupons/${coupon.id}/toggle`)
      await fetchCoupons()
    } catch (err) {
      showToast('error', 'Error', err.response?.data?.detail || 'Failed to toggle coupon.')
    }
  }

  const handleDeleteCoupon = async () => {
    const coupon = deleteCouponTarget
    setDeleteCouponTarget(null)
    try {
      await api.delete(`/api/coupons/${coupon.id}`)
      showToast('success', 'Coupon Deleted', `"${coupon.code}" removed.`)
      await fetchCoupons()
    } catch (err) {
      showToast('error', 'Error', err.response?.data?.detail || 'Unable to delete.')
    }
  }

  return (
    <AppPage title="Coupon Codes" description="Create and manage discount coupons for customers.">
      {/* Create coupon */}
      <div className="ev-card ev-section">
        <h2 className="ev-card-title">Create Coupon Code</h2>
        <form onSubmit={handleCouponSubmit} className="ev-coupon-form">
          <div className="ev-field">
            <label htmlFor="coupon_code" className="ev-label">Coupon Code <span className="ev-required">*</span></label>
            <input
              id="coupon_code" type="text" placeholder="e.g. SAVE20"
              value={couponForm.code}
              onChange={(e) => setCouponForm((p) => ({ ...p, code: e.target.value.toUpperCase() }))}
              className="ev-input"
            />
          </div>
          <div className="ev-field">
            <label htmlFor="discount_percent" className="ev-label">Discount % <span className="ev-required">*</span></label>
            <input
              id="discount_percent" type="number" placeholder="e.g. 15"
              min="1" max="100" step="0.01"
              value={couponForm.discount_percent}
              onChange={(e) => setCouponForm((p) => ({ ...p, discount_percent: e.target.value }))}
              className="ev-input"
            />
          </div>
          <div className="ev-form-actions">
            <button type="submit" disabled={savingCoupon} className="ev-btn ev-btn--primary">
              {savingCoupon ? 'Creating…' : 'Create Coupon'}
            </button>
          </div>
        </form>
      </div>

      {/* Coupon list */}
      <div className="ev-card">
        <h2 className="ev-card-title">All Coupon Codes</h2>
        {loading ? (
          <p className="ev-loading">Loading…</p>
        ) : coupons.length === 0 ? (
          <p className="ev-empty">No coupons yet.</p>
        ) : (
          <div className="ev-table-wrap">
            <table className="ev-table">
              <thead>
                <tr><th>Code</th><th>Discount</th><th>Status</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {coupons.map((c) => (
                  <tr key={c.id}>
                    <td className="ev-cell-strong ev-coupon-code">{c.code}</td>
                    <td>{c.discount_percent}%</td>
                    <td>
                      <span className={`ev-status ${c.is_active ? 'ev-status--active' : 'ev-status--cancelled'}`}>
                        {c.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td>
                      <div className="ev-action-btns">
                        <button
                          onClick={() => handleToggleCoupon(c)}
                          className={`ev-action-btn ${c.is_active ? 'ev-action-btn--edit' : 'ev-action-btn--seats'}`}
                        >
                          {c.is_active ? '⏸ Deactivate' : '▶ Activate'}
                        </button>
                        <button onClick={() => setDeleteCouponTarget(c)} className="ev-action-btn ev-action-btn--delete">
                          🗑 Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <ConfirmDialog
        open={deleteCouponTarget !== null}
        title="Delete this coupon?"
        message={deleteCouponTarget ? `Coupon "${deleteCouponTarget.code}" will be deleted.` : ''}
        confirmLabel="Delete"
        cancelLabel="Cancel"
        onConfirm={handleDeleteCoupon}
        onCancel={() => setDeleteCouponTarget(null)}
      />

      {toast && (
        <ToastDialog type={toast.type} title={toast.title} message={toast.message} onClose={() => setToast(null)} />
      )}
    </AppPage>
  )
}

export default Admin
