import { createContext, useContext, useState, useEffect } from 'react'
import { setAuthToken } from '../services/api'

const AuthContext = createContext()

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    sessionStorage.getItem('access_token')
  )

  const [role, setRole] = useState(
    sessionStorage.getItem('user_role')
  )

  useEffect(() => {
    setAuthToken(token)
  }, [token])

  const login = (accessToken, userRole) => {
    sessionStorage.setItem('access_token', accessToken)
    sessionStorage.setItem('user_role', userRole)

    setToken(accessToken)
    setRole(userRole)
  }

  const logout = () => {
    sessionStorage.removeItem('access_token')
    sessionStorage.removeItem('user_role')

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