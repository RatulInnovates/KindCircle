import { useState } from 'react'
import { Link, Navigate } from 'react-router-dom'

import { api } from '../../api/client.js'
import { useAuth } from './AuthContext.jsx'

const GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']

export default function ProfilePage() {
  const { user, setUser, loading, logout } = useAuth()
  const [message, setMessage] = useState('')

  if (loading) return <p role="status">Loading…</p>
  if (!user) return <Navigate to="/login" state={{ from: '/me' }} replace />
  const { profile, roles } = user

  async function change(request, done) {
    setMessage('')
    try {
      const { data } = await request
      setUser(data)
      setMessage(done)
    } catch (failure) {
      setMessage(`⚠ ${failure.message}`)
    }
  }

  function save(event) {
    event.preventDefault()
    const form = new FormData(event.target)
    const body = Object.fromEntries(
      ['full_name', 'phone', 'bio', 'district', 'blood_group'].map((key) => [
        key,
        form.get(key).trim() || null,
      ]),
    )
    body.show_phone = form.has('show_phone')
    change(api.patch('/api/v1/users/me/profile', body), 'Saved.')
  }

  const toggleRole = (role) =>
    change(
      api[roles.includes(role) ? 'delete' : 'put'](`/api/v1/users/me/roles/${role}`),
      'Updated.',
    )

  return (
    <div className="stack">
      <h1>{user.full_name}</h1>
      <p>
        {roles.map((role) => (
          <span key={role} className="badge">
            {role}
          </span>
        ))}{' '}
        · {profile.impact_score} impact points
      </p>
      {message && <p role="status">{message}</p>}
      {roles.some((role) => role === 'moderator' || role === 'admin') && (
        <Link to="/admin/reports">Review reported content</Link>
      )}

      <form className="card stack" onSubmit={save}>
        <label>
          Full name
          <input name="full_name" defaultValue={user.full_name} minLength={2} required />
        </label>
        <label>
          Phone
          <input name="phone" type="tel" defaultValue={user.phone ?? ''} placeholder="01XXXXXXXXX" />
        </label>
        <label className="row">
          <input name="show_phone" type="checkbox" defaultChecked={profile.show_phone} />
          Show my phone on my profile
        </label>
        <label>
          District
          <input name="district" defaultValue={profile.district ?? ''} placeholder="Dhaka" />
        </label>
        <label>
          Blood group
          <select name="blood_group" defaultValue={profile.blood_group ?? ''}>
            <option value="">Not set</option>
            {GROUPS.map((group) => (
              <option key={group}>{group}</option>
            ))}
          </select>
        </label>
        <label>
          Bio
          <textarea name="bio" rows={3} maxLength={500} defaultValue={profile.bio ?? ''} />
        </label>
        <button>Save profile</button>
      </form>

      <div className="card row">
        {['donor', 'requester'].map((role) => (
          <button key={role} type="button" className="secondary" onClick={() => toggleRole(role)}>
            {roles.includes(role) ? `Stop being a ${role}` : `Become a ${role}`}
          </button>
        ))}
        <button type="button" className="secondary" onClick={logout}>
          Log out
        </button>
      </div>
    </div>
  )
}
