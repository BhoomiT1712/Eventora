import AppPage, { Notice } from './AppPage'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { registerUser } from '../services/authService'

const emailPattern = /^\S+@\S+\.\S+$/

function passwordStrength(pw) {
  const checks = {
    length:    pw.length >= 8,
    uppercase: /[A-Z]/.test(pw),
    lowercase: /[a-z]/.test(pw),
    number:    /[0-9]/.test(pw),
    symbol:    /[^A-Za-z0-9]/.test(pw),
  }
  const passed = Object.values(checks).filter(Boolean).length
  return { checks, passed, valid: passed === 5 }
}

const ruleLabels = {
  length:    'At least 8 characters',
  uppercase: 'One uppercase letter (A–Z)',
  lowercase: 'One lowercase letter (a–z)',
  number:    'One number (0–9)',
  symbol:    'One symbol (e.g. @, #, !)',
}

function PasswordStrengthBar({ password }) {
  if (!password) return null
  const { checks, passed } = passwordStrength(password)
  const colors = ['#ef4444', '#f97316', '#eab308', '#22c55e', '#16a34a']
  const color = colors[passed - 1] || '#e5e7eb'
  return (
    <div className="ev-pw-strength">
      <div className="ev-pw-bar">
        {[0,1,2,3,4].map(i => (
          <div key={i} className="ev-pw-bar-seg" style={{ background: i < passed ? color : '#e5e7eb' }} />
        ))}
      </div>
      <ul className="ev-pw-rules">
        {Object.entries(checks).map(([key, ok]) => (
          <li key={key} className={ok ? 'ev-pw-rule--ok' : 'ev-pw-rule--fail'}>
            <span>{ok ? '✓' : '○'}</span> {ruleLabels[key]}
          </li>
        ))}
      </ul>
    </div>
  )
}

function Register() {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({ full_name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!formData.full_name.trim() || !formData.email.trim() || !formData.password) {
      setError('Fill in your name, email address, and password.')
      return
    }
    if (!emailPattern.test(formData.email.trim())) {
      setError('Enter a valid email address, like name@example.com.')
      return
    }
    const { valid } = passwordStrength(formData.password)
    if (!valid) {
      setError('Password does not meet all requirements. Please check the checklist below.')
      return
    }

    setLoading(true)
    try {
      await registerUser(formData)
      navigate('/login')
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AppPage title="Create Account" description="Register to book your favourite events." auth>
      <h2 className="ev-card-title">Create your account</h2>

      {error && <Notice type="error" onClose={() => setError('')}>{error}</Notice>}

      <form onSubmit={handleSubmit} noValidate className="ev-auth-form">
        <div className="ev-field">
          <label htmlFor="full_name" className="ev-label">Full Name</label>
          <input id="full_name" type="text" name="full_name" placeholder="Your full name" value={formData.full_name} onChange={handleChange} autoComplete="name" required className="ev-input" />
        </div>

        <div className="ev-field">
          <label htmlFor="email" className="ev-label">Email Address</label>
          <input id="email" type="email" name="email" placeholder="name@example.com" value={formData.email} onChange={handleChange} autoComplete="email" required className="ev-input" />
        </div>

        <div className="ev-field">
          <label htmlFor="password" className="ev-label">Password</label>
          <input id="password" type="password" name="password" placeholder="Choose a strong password" value={formData.password} onChange={handleChange} autoComplete="new-password" required className="ev-input" />
          <PasswordStrengthBar password={formData.password} />
        </div>

        <button type="submit" disabled={loading} className="ev-btn ev-btn--primary ev-btn--block">
          {loading ? 'Creating Account…' : 'Register'}
        </button>
      </form>

      <p className="ev-auth-switch">
        Already have an account? <Link to="/login" className="ev-link">Login</Link>
      </p>
    </AppPage>
  )
}

export default Register
