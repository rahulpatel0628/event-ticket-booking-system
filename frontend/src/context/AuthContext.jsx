import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api } from '../services/api'

const TOKEN_KEY = 'token'
const AuthContext = createContext(null)

function readToken() {
  try {
    return localStorage.getItem(TOKEN_KEY)
  } catch {
    return null
  }
}

function writeToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token)
    else localStorage.removeItem(TOKEN_KEY)
  } catch {
    // Storage can be unavailable (private mode); the session just won't persist.
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(readToken)
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(Boolean(token))

  useEffect(() => {
    const stored = readToken()
    if (!stored) return undefined

    let active = true
    api
      .get('/api/users/me', { token: stored })
      .then((me) => {
        if (active) setUser(me)
      })
      .catch(() => {
        writeToken(null)
        if (active) setToken(null)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  const login = useCallback(async (email, password) => {
    const { access_token: accessToken } = await api.post('/api/auth/login', {
      email,
      password,
    })
    const me = await api.get('/api/users/me', { token: accessToken })
    writeToken(accessToken)
    setToken(accessToken)
    setUser(me)
    return me
  }, [])

  const logout = useCallback(() => {
    writeToken(null)
    setToken(null)
    setUser(null)
  }, [])

  const value = {
    token,
    user,
    isAuthenticated: Boolean(token && user),
    isAdmin: user?.role === 'admin',
    loading,
    login,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const context = useContext(AuthContext)
  if (context === null) {
    throw new Error('useAuth must be used inside an AuthProvider')
  }
  return context
}