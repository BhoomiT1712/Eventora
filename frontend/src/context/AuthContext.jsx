import { createContext, useContext, useState, useEffect } from 'react'
import { setAuthToken } from '../services/api'

const AuthContext = createContext()

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    localStorage.getItem('access_token')
  )

  const [role, setRole] = useState(
    localStorage.getItem('user_role')
  )

  useEffect(() => {
    setAuthToken(token)
  }, [token])

  const login = (accessToken, userRole) => {
    localStorage.setItem('access_token', accessToken)
    localStorage.setItem('user_role', userRole)

    setToken(accessToken)
    setRole(userRole)
  }

  const logout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_role')

    setToken(null)
    setRole(null)
  }

  return (
    <AuthContext.Provider value={{ token, role, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}