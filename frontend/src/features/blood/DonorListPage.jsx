import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'
import './blood.css'

const GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']

const initials = (name) =>
  name
    .split(' ')
    .map((part) => part[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()

function lastDonated(date) {
  if (!date) return 'Has not donated yet'
  const months = Math.floor((Date.now() - new Date(date)) / (30 * 24 * 3600 * 1000))
  return months < 1 ? 'Donated this month' : `Last donated ${months} month${months > 1 ? 's' : ''} ago`
}

function Results({ filters }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let current = true
    const params = { ...filters, page_size: 50 }
    if (!params.district) delete params.district
    api
      .get('/api/v1/donors', { params })
      .then((response) => current && (setData(response.data), setError('')))
      .catch((failure) => current && setError(failure.message))
    return () => {
      current = false
    }
  }, [filters])

  if (error) return <p className="alert" role="alert">⚠ {error}</p>
  if (!data) return <p role="status">Searching…</p>
  return (
    <>
      <p className="muted" role="status">
        {data.total} {data.total === 1 ? 'donor matches' : 'donors match'}
      </p>
      {data.items.length === 0 && (
        <p className="card">
          No available donors right now. Try a nearby district, or turn on compatible groups.
        </p>
      )}
      {data.items.map((donor) => (
        <article key={donor.id} className="card donor">
          <div className="avatar" aria-hidden="true">{initials(donor.full_name)}</div>
          <div>
            <h3>{donor.full_name}</h3>
            <div className="muted">
              {donor.district ?? 'District not shared'} · {lastDonated(donor.last_donation_date)}
            </div>
            <span className="ok">✓ Available</span>
          </div>
          <div className="donor-actions">
            <span className="blood-badge">{donor.blood_group}</span>
            <button type="button" disabled title="Blood requests arrive in the next sprint">
              Request
            </button>
          </div>
        </article>
      ))}
      <p className="muted" style={{ textAlign: 'center' }}>
        Donors choose what to share. Exact locations stay private.
      </p>
    </>
  )
}

export default function DonorListPage() {
  const { user, setUser, loading } = useAuth()
  const [filters, setFilters] = useState(null)
  const [error, setError] = useState('')
  const allowed = user?.roles.some((role) => role === 'requester' || role === 'admin')

  useEffect(() => {
    if (user && !filters) {
      setFilters({ blood_group: user.profile.blood_group ?? 'O+', compatible: true, district: '' })
    }
  }, [user, filters])

  async function becomeRequester() {
    try {
      const { data } = await api.put('/api/v1/users/me/roles/requester')
      setUser(data)
    } catch (failure) {
      setError(failure.message)
    }
  }

  if (loading) return <p role="status">Loading…</p>
  if (!user) {
    return (
      <div className="card stack">
        <h1>Find donors</h1>
        <p>Log in to search for blood donors near you.</p>
        <Link to="/login" state={{ from: '/blood' }}>
          Log in
        </Link>
      </div>
    )
  }
  if (!allowed) {
    return (
      <div className="card stack">
        <h1>Find donors</h1>
        <p>To search for donors, switch on the requester role. You can turn it off any time.</p>
        {error && <p className="alert" role="alert">⚠ {error}</p>}
        <button type="button" onClick={becomeRequester}>
          Become a requester
        </button>
      </div>
    )
  }

  const set = (change) => setFilters((old) => ({ ...old, ...change }))
  return (
    <div className="stack">
      <h1>Find donors</h1>
      {filters && (
        <>
          <div className="chips">
            <label className="muted">
              <span className="sr-only">Blood group needed</span>
              <select value={filters.blood_group} onChange={(e) => set({ blood_group: e.target.value })}>
                {GROUPS.map((group) => (
                  <option key={group}>{group}</option>
                ))}
              </select>
            </label>
            <label>
              <span className="sr-only">District</span>
              <input
                placeholder="District, e.g. Dhaka"
                value={filters.district}
                onChange={(e) => set({ district: e.target.value })}
              />
            </label>
            <label className="chip-toggle">
              <input
                type="checkbox"
                checked={filters.compatible}
                onChange={(e) => set({ compatible: e.target.checked })}
              />
              Compatible groups
            </label>
          </div>
          <Results filters={filters} />
        </>
      )}
    </div>
  )
}
