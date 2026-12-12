import AppPage, { ToastDialog } from './AppPage'
import { useEffect, useState, useRef } from 'react'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'

function Profile() {
  const { updateName } = useAuth()
  const fileRef = useRef()

  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({ full_name: '', phone: '' })
  const [toast, setToast] = useState(null)

  const showToast = (type, title, message) => setToast({ type, title, message })

  const fetchProfile = async () => {
    try {
      const res = await api.get('/api/profile/me')
      setProfile(res.data)
      setForm({ full_name: res.data.full_name, phone: res.data.phone || '', bio: res.data.bio || '' })
    } catch {
      showToast('error', 'Error', 'Failed to load profile.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchProfile() }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    if (!form.full_name.trim()) { showToast('error', 'Validation', 'Name cannot be empty.'); return }
    setSaving(true)
    try {
      await api.put('/api/profile/me', form)
      updateName(form.full_name)
      await fetchProfile()
      setEditing(false)
      showToast('success', 'Profile Updated', 'Your profile has been saved.')
    } catch (err) {
      showToast('error', 'Save Failed', err.response?.data?.detail || 'Please try again.')
    } finally {
      setSaving(false)
    }
  }

  const handleAvatarChange = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    const fd = new FormData()
    fd.append('file', file)
    try {
      await api.post('/api/profile/avatar', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
      await fetchProfile()
      showToast('success', 'Avatar Updated', 'Your profile picture has been changed.')
    } catch (err) {
      showToast('error', 'Upload Failed', err.response?.data?.detail || 'Please try again.')
    }
  }

  return (
    <AppPage title="My Profile" description="Manage your account details.">
      {loading ? (
        <p className="ev-loading">Loading profile…</p>
      ) : profile && (
        <div className="ev-profile-layout">
          {/* Avatar card */}
          <div className="ev-card ev-profile-avatar-card">
            <div className="ev-avatar-wrap">
              {profile.avatar_url
                ? <img src={`http://127.0.0.1:8000${profile.avatar_url}`} alt={profile.full_name} className="ev-avatar-img" />
                : <div className="ev-avatar-placeholder">{profile.full_name.charAt(0).toUpperCase()}</div>
              }
            </div>
            <h2 className="ev-profile-name">{profile.full_name}</h2>
            <p className="ev-profile-email">{profile.email}</p>
            <p className="ev-profile-role-badge">{profile.role}</p>

            <input type="file" accept="image/jpeg,image/png,image/webp" ref={fileRef} onChange={handleAvatarChange} className="ev-hidden" />
            <button type="button" onClick={() => fileRef.current.click()} className="ev-btn ev-btn--neutral ev-btn--sm" style={{ marginTop: '1rem' }}>
              Change Photo
            </button>
          </div>

          {/* Details card */}
          <div className="ev-card ev-profile-details-card">
            <div className="ev-profile-card-header">
              <h2 className="ev-card-title" style={{ marginBottom: 0 }}>Account Details</h2>
              {!editing && (
                <button type="button" onClick={() => setEditing(true)} className="ev-btn ev-btn--warning ev-btn--sm">
                  Edit Profile
                </button>
              )}
            </div>

            {editing ? (
              <form onSubmit={handleSave} className="ev-auth-form" style={{ marginTop: '1.5rem' }}>
                <div className="ev-field">
                  <label className="ev-label">Full Name <span className="ev-required">*</span></label>
                  <input type="text" value={form.full_name} onChange={(e) => setForm((p) => ({ ...p, full_name: e.target.value }))} className="ev-input" required />
                </div>
                <div className="ev-field">
                  <label className="ev-label">Phone Number</label>
                  <input type="tel" value={form.phone} onChange={(e) => setForm((p) => ({ ...p, phone: e.target.value }))} placeholder="+91 00000 00000" className="ev-input" />
                </div>
                
                <div style={{ display: 'flex', gap: '0.75rem' }}>
                  <button type="submit" disabled={saving} className="ev-btn ev-btn--primary">{saving ? 'Saving…' : 'Save Changes'}</button>
                  <button type="button" onClick={() => setEditing(false)} className="ev-btn ev-btn--neutral">Cancel</button>
                </div>
              </form>
            ) : (
              <dl className="ev-details" style={{ marginTop: '1.25rem' }}>
                <div className="ev-detail"><dt>Full Name</dt><dd>{profile.full_name}</dd></div>
                <div className="ev-detail"><dt>Email</dt><dd>{profile.email}</dd></div>
                <div className="ev-detail"><dt>Phone</dt><dd>{profile.phone || '—'}</dd></div>
              </dl>
            )}
          </div>
        </div>
      )}

      {toast && <ToastDialog type={toast.type} title={toast.title} message={toast.message} onClose={() => setToast(null)} />}
    </AppPage>
  )
}

export default Profile
