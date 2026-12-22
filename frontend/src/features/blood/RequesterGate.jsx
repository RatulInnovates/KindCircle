import { useState } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'

// Shows children only to requesters and admins; everyone else gets the right next step.
export default function RequesterGate({ title, from, children }) {
  const { user, setUser, loading } = useAuth()
  const [error, setError] = useState('')
  if (loading) return <p role="status">Loading…</p>

  if (!user) {
    return (
      <div className="card stack">
        <h1>{title}</h1>
        <p>Log in to continue.</p>
        <Link to="/login" state={{ from }}>
          Log in
        </Link>
      </div>
    )
  }
  if (!user.roles.some((role) => role === 'requester' || role === 'admin')) {
    const become = async () => {
      try {
        const { data } = await api.put('/api/v1/users/me/roles/requester')
        setUser(data)
      } catch (failure) {
        setError(failure.message)
      }
    }
    return (
      <div className="card stack">
        <h1>{title}</h1>
        <p>This needs the requester role. You can turn it off any time from your profile.</p>
        {error && (
          <p className="alert" role="alert">
            ⚠ {error}
          </p>
        )}
        <button type="button" onClick={become}>
          Become a requester
        </button>
      </div>
    )
  }
  return children
}
