import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../../api/client.js'
import '../info/info.css'
import './blood.css'
import { GROUPS, UrgencyBadge, timeLeft } from './shared.jsx'

export default function BloodListPage() {
  const [filters, setFilters] = useState({ blood_group: '', urgency: '' })
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let current = true
    const params = Object.fromEntries(Object.entries(filters).filter(([, value]) => value))
    api
      .get('/api/v1/blood-requests', { params: { ...params, page_size: 50 } })
      .then((response) => current && (setData(response.data), setError('')))
      .catch((failure) => current && setError(failure.message))
    return () => {
      current = false
    }
  }, [filters])

  const set = (change) => setFilters((old) => ({ ...old, ...change }))
  return (
    <div className="stack">
      <h1>Blood requests</h1>
      <div className="row">
        <Link className="button-link" to="/blood/new">
          Request blood
        </Link>
        <Link className="button-link secondary" to="/blood/donors">
          Find donors
        </Link>
      </div>
      <div className="chips">
        <label>
          <span className="sr-only">Blood group</span>
          <select value={filters.blood_group} onChange={(e) => set({ blood_group: e.target.value })}>
            <option value="">Any group</option>
            {GROUPS.map((group) => (
              <option key={group}>{group}</option>
            ))}
          </select>
        </label>
        <label>
          <span className="sr-only">Urgency</span>
          <select value={filters.urgency} onChange={(e) => set({ urgency: e.target.value })}>
            <option value="">Any urgency</option>
            <option value="critical">Critical</option>
            <option value="urgent">Urgent</option>
            <option value="normal">Normal</option>
          </select>
        </label>
      </div>
      {error && (
        <p className="alert" role="alert">
          ⚠ {error}
        </p>
      )}
      {!data && !error && (
        <div role="status" aria-label="Loading requests" className="stack">
          <div className="skeleton" />
          <div className="skeleton" />
        </div>
      )}
      {data?.items.length === 0 && (
        <p className="card">No open requests match. That is good news.</p>
      )}
      {data?.items.map((item) => (
        <Link key={item.id} to={`/blood/${item.id}`} className="card request-card">
          <span className="drop" aria-label={`Blood group ${item.blood_group}`}>
            {item.blood_group}
          </span>
          <span>
            <UrgencyBadge urgency={item.urgency} />
            <strong>
              {item.units_needed} unit{item.units_needed > 1 ? 's' : ''} needed
            </strong>
            <span className="muted">
              {item.hospital_name}, {item.district}
            </span>
            <span className="muted">
              {timeLeft(item.needed_by)} · {item.response_count} response
              {item.response_count === 1 ? '' : 's'}
            </span>
          </span>
        </Link>
      ))}
    </div>
  )
}
