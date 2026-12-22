import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'
import './blood.css'
import { UrgencyBadge } from './shared.jsx'

const STEPS = [
  ['open', 'Open'],
  ['matched', 'Matched'],
  ['in_progress', 'In progress'],
  ['completed', 'Completed'],
]
const NEXT_LABEL = { matched: 'Mark as matched', in_progress: 'Donor is on the way', completed: 'Mark as completed' }
const FOLLOWING = { open: 'matched', matched: 'in_progress', in_progress: 'completed' }

export default function RequestDetailPage() {
  const { id } = useParams()
  const { user, loading } = useAuth()
  const [item, setItem] = useState(null)
  const [history, setHistory] = useState([])
  const [error, setError] = useState('')
  const url = `/api/v1/blood-requests/${id}`

  async function load() {
    const [one, log] = await Promise.all([api.get(url), api.get(`${url}/history`)])
    setItem(one.data)
    setHistory(log.data)
  }

  useEffect(() => {
    if (!loading) load().catch((failure) => setError(failure.message))
  }, [id, loading, user?.id])

  async function move(to_status) {
    if (to_status === 'cancelled' && !window.confirm('Cancel this request?')) return
    setError('')
    try {
      await api.post(`${url}/status`, { to_status })
      await load()
    } catch (failure) {
      setError(failure.message)
    }
  }

  if (!item) {
    return error ? (
      <p className="card">
        {error} <Link to="/blood">Back to requests</Link>
      </p>
    ) : (
      <p role="status">Loading…</p>
    )
  }

  const mine = user && (user.id === item.requester.id || user.roles.includes('admin'))
  const done = Object.fromEntries(history.map((row) => [row.to_status, row]))
  const next = FOLLOWING[item.status]
  const final = item.status === 'completed' || item.status === 'cancelled'

  return (
    <div className="stack">
      <Link to="/blood">← All requests</Link>
      <section className="card stack">
        <div className="row">
          <UrgencyBadge urgency={item.urgency} />
          <span className="muted">Posted {new Date(item.created_at).toLocaleString()}</span>
        </div>
        <div className="request-head">
          <span className="drop big">{item.blood_group}</span>
          <div>
            <h1>
              {item.units_needed} unit{item.units_needed > 1 ? 's' : ''} needed
            </h1>
            <div>{item.hospital_name}</div>
            <div className="muted">
              {item.address_text}, {item.district}
            </div>
            <div className="muted">Needed by {new Date(item.needed_by).toLocaleString()}</div>
          </div>
        </div>
        {item.contact_phone ? (
          <p>
            Contact: <a href={`tel:${item.contact_phone}`}>{item.contact_phone}</a>
          </p>
        ) : (
          <p className="muted">The contact number is shared with the donor you accept.</p>
        )}
      </section>

      <section>
        <h2>Status</h2>
        {item.status === 'cancelled' && <p className="alert">This request was cancelled.</p>}
        <ol className="timeline">
          {STEPS.map(([key, label]) => (
            <li key={key} className={done[key] ? 'done' : key === next ? 'current' : ''}>
              <strong>{label}</strong>
              <span className="muted">
                {done[key] ? new Date(done[key].created_at).toLocaleString() : 'Waiting'}
              </span>
            </li>
          ))}
        </ol>
      </section>

      <section className="card">
        <strong>
          {item.response_count} donor{item.response_count === 1 ? '' : 's'} responded
        </strong>
      </section>

      {error && (
        <p className="alert" role="alert">
          ⚠ {error}
        </p>
      )}
      {mine && !final && (
        <div className="stack">
          {next && (
            <button type="button" onClick={() => move(next)}>
              {NEXT_LABEL[next]}
            </button>
          )}
          <button type="button" className="secondary" onClick={() => move('cancelled')}>
            Cancel request
          </button>
        </div>
      )}
    </div>
  )
}
