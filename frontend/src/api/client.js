import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
  timeout: 10000,
})

// Turn the API's { error: { code, message, details } } body into a normal Error.
api.interceptors.response.use(
  (response) => response,
  (failure) => {
    const body = failure.response?.data?.error
    const error = new Error(body?.message ?? "Can't reach the server. Try again.")
    error.code = body?.code ?? 'network_error'
    error.details = body?.details
    error.status = failure.response?.status
    return Promise.reject(error)
  },
)
