import AppPage, { Notice } from './AppPage'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { loginUser } from '../services/authService'
import { useAuth } from '../context/AuthContext'

const emailPattern = /^\S+@\S+\.\S+$/

function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()

  const [formData, setFormData] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!formData.email.trim() || !formData.password) {
      setError('Enter your email address and password to log in.')
      return
    }
    if (!emailPattern.test(formData.email.trim())) {
      setError('Enter a valid email address.')
      return
    }
    setLoading(true)
    try {
      const response = await loginUser(formData)
      login(response.access_token, response.role, response.full_name, response.user_id)
      navigate(response.role === 'admin' ? '/admin' : '/events')
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AppPage title="Welcome Back" description="Login to explore and book upcoming events." auth>
      <h2 className="ev-card-title">Log in to your account</h2>
      {error && <Notice type="error" onClose={() => setError('')}>{error}</Notice>}
      <form onSubmit={handleSubmit} noValidate className="ev-auth-form">
        <div className="ev-field">
          <label htmlFor="email" className="ev-label">Email Address</label>
          <input id="email" type="email" name="email" placeholder="name@example.com" value={formData.email} onChange={handleChange} autoComplete="email" required className="ev-input" />
        </div>
        <div className="ev-field">
          <label htmlFor="password" className="ev-label">Password</label>
          <input id="password" type="password" name="password" placeholder="Enter your password" value={formData.password} onChange={handleChange} autoComplete="current-password" required className="ev-input" />
        </div>
        <button type="submit" disabled={loading} className="ev-btn ev-btn--primary ev-btn--block">
          {loading ? 'Logging in…' : 'Login'}
        </button>
      </form>
      <p className="ev-auth-switch">
        Don't have an account? <Link to="/register" className="ev-link">Register</Link>
      </p>
    </AppPage>
  )
}

export default Login
