import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',  headers: {
    'Content-Type': 'application/json',
  },
})

// Token is set/cleared by setAuthToken() — called by AuthContext on login/logout.
// We also mirror it in sessionStorage so new tabs (EventDetail) can read it.
export function setAuthToken(token) {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
    sessionStorage.setItem('_ev_token', token)
  } else {
    delete api.defaults.headers.common['Authorization']
    sessionStorage.removeItem('_ev_token')
  }
}

// Called once at module load — restores token for new tabs that share sessionStorage
// (same-origin tabs opened via window.open share sessionStorage in most browsers).
const _stored = sessionStorage.getItem('_ev_token')
if (_stored) {
  api.defaults.headers.common['Authorization'] = `Bearer ${_stored}`
}

export function getStoredToken() {
  return sessionStorage.getItem('_ev_token')
}

export default api
