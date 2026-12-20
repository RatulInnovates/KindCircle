import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { useAuth } from './AuthContext.jsx'

const RULE = 'Use at least 8 characters, with a letter and a number.'

export default function RegisterPage() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    const { confirm, ...body } = Object.fromEntries(new FormData(event.target))
    if (confirm !== body.password) return setError("Passwords don't match.")
    setBusy(true)
    setError('')
    try {
      await signIn('register', body)
      navigate('/me', { replace: true })
    } catch (failure) {
      setError(failure.details?.map((d) => d.message).join(' ') ?? failure.message)
      setBusy(false)
    }
  }

  return (
    <form className="card stack" onSubmit={submit}>
      <h1>Create account</h1>
      {error && (
        <p className="alert" role="alert">
          ⚠ {error}
        </p>
      )}
      <label>
        Full name
        <input name="full_name" autoComplete="name" minLength={2} maxLength={100} required />
      </label>
      <label>
        Email
        <input name="email" type="email" autoComplete="email" required />
      </label>
      <label>
        Password
        <input
          name="password"
          type="password"
          autoComplete="new-password"
          pattern="(?=.*[A-Za-z])(?=.*[0-9]).{8,}"
          title={RULE}
          maxLength={128}
          required
        />
        <small>{RULE}</small>
      </label>
      <label>
        Confirm password
        <input name="confirm" type="password" autoComplete="new-password" required />
      </label>
      <button disabled={busy}>{busy ? 'Creating…' : 'Create account'}</button>
      <Link to="/login">I already have an account</Link>
    </form>
  )
}
