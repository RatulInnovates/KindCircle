import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import { useAuth } from './AuthContext.jsx'

export default function LoginPage() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const from = useLocation().state?.from ?? '/'
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      await signIn('login', Object.fromEntries(new FormData(event.target)))
      navigate(from, { replace: true })
    } catch (failure) {
      setError(failure.message)
      setBusy(false)
    }
  }

  return (
    <form className="card stack" onSubmit={submit}>
      <h1>Welcome back</h1>
      {error && (
        <p className="alert" role="alert">
          ⚠ {error}
        </p>
      )}
      <label>
        Email
        <input name="email" type="email" autoComplete="email" required />
      </label>
      <label>
        Password
        <input name="password" type="password" autoComplete="current-password" required />
      </label>
      <button disabled={busy}>{busy ? 'Logging in…' : 'Log in'}</button>
      <Link to="/register">Create an account</Link>
    </form>
  )
}
