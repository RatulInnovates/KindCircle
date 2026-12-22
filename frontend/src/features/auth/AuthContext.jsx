import { createContext, useContext, useEffect, useState } from 'react'

import { api, tokens } from '../../api/client.js'

const AuthContext = createContext(null)
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(() => Boolean(tokens.get()))

  async function loadMe() {
    const { data } = await api.get('/api/v1/auth/me')
    setUser(data)
  }

  useEffect(() => {
    const forget = () => setUser(null)
    window.addEventListener('kindcircle:logout', forget)
    if (tokens.get()) {
      loadMe()
        .catch(forget)
        .finally(() => setLoading(false))
    }
    return () => window.removeEventListener('kindcircle:logout', forget)
  }, [])

  async function signIn(path, body) {
    const { data } = await api.post(`/api/v1/auth/${path}`, body)
    tokens.set(data)
    await loadMe()
  }

  async function logout() {
    const refresh_token = tokens.get()?.refresh_token
    await api.post('/api/v1/auth/logout', { refresh_token }).catch(() => {})
    tokens.clear()
    setUser(null)
  }

  const value = { user, setUser, loading, signIn, logout }
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
