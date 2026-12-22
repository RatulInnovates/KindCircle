import axios from 'axios'

// In dev the Vite proxy serves /api on the same address, so the site also works from another PC.
export const API_URL =
  import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? '' : 'http://localhost:8000')
export const api = axios.create({ baseURL: API_URL, timeout: 10000 })

// shortcut: tokens live in localStorage, move the refresh token to an httpOnly cookie before real users
const KEY = 'kindcircle.tokens'
export const tokens = {
  get: () => JSON.parse(localStorage.getItem(KEY) ?? 'null'),
  set: (value) => localStorage.setItem(KEY, JSON.stringify(value)),
  clear: () => localStorage.removeItem(KEY),
}

api.interceptors.request.use((config) => {
  const current = tokens.get()
  if (current) config.headers.Authorization = `Bearer ${current.access_token}`
  return config
})

// One refresh at a time: a refresh token only works once.
let refreshing = null
function refresh() {
  refreshing ??= axios
    .post(`${API_URL}/api/v1/auth/refresh`, { refresh_token: tokens.get()?.refresh_token })
    .then(({ data }) => tokens.set(data))
    .catch((failure) => {
      if (failure.response?.status === 401) {
        tokens.clear()
        window.dispatchEvent(new Event('kindcircle:logout'))
      }
      throw failure
    })
    .finally(() => (refreshing = null))
  return refreshing
}

// Refresh an expired access token once, then turn { error } bodies into normal Errors.
api.interceptors.response.use(
  (response) => response,
  async (failure) => {
    const { config, response } = failure
    if (response?.status === 401 && !config.retried && tokens.get()) {
      config.retried = true
      try {
        await refresh()
        return await api(config)
      } catch (again) {
        if (again.code && again.status) throw again
      }
    }
    const body = response?.data?.error
    const error = new Error(body?.message ?? "Can't reach the server. Try again.")
    error.code = body?.code ?? 'network_error'
    error.details = body?.details
    error.status = response?.status
    throw error
  },
)
