import { createContext, useContext, useState } from 'react'
import { setAuthToken } from '../services/api'

const AuthContext = createContext()

export function AuthProvider({ children }) {
  const [token, setToken] = useState(null)
  const [role, setRole] = useState(null)
  const [fullName, setFullName] = useState(null)
  const [userId, setUserId] = useState(null)

  const login = (accessToken, userRole, name, id) => {
    setToken(accessToken)
    setRole(userRole)
    setFullName(name)
    setUserId(id)
    setAuthToken(accessToken)
  }

  const logout = () => {
    setToken(null)
    setRole(null)
    setFullName(null)
    setUserId(null)
    setAuthToken(null)
  }

  const updateName = (name) => setFullName(name)

  return (
    <AuthContext.Provider value={{ token, role, fullName, userId, login, logout, updateName }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
