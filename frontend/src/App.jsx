import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import AdminEvents from './pages/AdminEvents'
import AdminCreateEvent from './pages/AdminCreateEvent'
import Admin from './pages/Admin'           // coupons
import Login from './pages/Login'
import Register from './pages/Register'
import Events from './pages/Events'
import EventDetail from './pages/EventDetail'
import MyBookings from './pages/MyBookings'
import Profile from './pages/Profile'
import Messages from './pages/Messages'
import { useAuth } from './context/AuthContext'
import { useEffect } from 'react'

function ProtectedRoute({ children, allowedRole }) {
  const { token, role } = useAuth()
  if (!token) return <Navigate to="/login" replace />
  if (allowedRole && role !== allowedRole) {
    return <Navigate to={role === 'admin' ? '/admin' : '/events'} replace />
  }
  return children
}

function App() {
  const { token, role } = useAuth()

  return (
    <Routes>
      <Route
        path="/"
        element={<Navigate to={!token ? '/login' : role === 'admin' ? '/admin' : '/events'} replace />}
      />

      <Route path="/login"    element={token ? <Navigate to={role === 'admin' ? '/admin' : '/events'} replace /> : <Login />} />
      <Route path="/register" element={token ? <Navigate to={role === 'admin' ? '/admin' : '/events'} replace /> : <Register />} />

      {/* Event detail — public, opens in new tab */}
      <Route path="/events/:id" element={<EventDetail />} />

      {/* Customer routes */}
      <Route path="/events"      element={<ProtectedRoute allowedRole="customer"><Events /></ProtectedRoute>} />
      <Route path="/my-bookings" element={<ProtectedRoute allowedRole="customer"><MyBookings /></ProtectedRoute>} />

      {/* Shared routes */}
      <Route path="/profile"  element={<ProtectedRoute><Profile /></ProtectedRoute>} />
      <Route path="/messages" element={<ProtectedRoute><Messages /></ProtectedRoute>} />

      {/* Admin routes */}
      <Route path="/admin"         element={<ProtectedRoute allowedRole="admin"><AdminEvents /></ProtectedRoute>} />
      <Route path="/admin/create"  element={<ProtectedRoute allowedRole="admin"><AdminCreateEvent /></ProtectedRoute>} />
      <Route path="/admin/coupons" element={<ProtectedRoute allowedRole="admin"><Admin /></ProtectedRoute>} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
