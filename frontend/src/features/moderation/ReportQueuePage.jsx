import { useEffect, useState } from 'react'

import { api } from '../../api/client.js'
import { useAuth } from '../auth/AuthContext.jsx'

const URL = '/api/v1/moderation/reports'

export default function ReportQueuePage() {
  const { user, loading } = useAuth()
  const [queue, setQueue] = useState(null)
  const [error, setError] = useState('')
  const allowed = user?.roles.some((role) => role === 'moderator' || role === 'admin')

  async function load() {
    const { data } = await api.get(URL, { params: { page_size: 50 } })
    setQueue(data)
  }

  useEffect(() => {
    if (allowed) load().catch((failure) => setError(failure.message))
  }, [allowed])

  async function decide(report, action) {
    if (action === 'remove' && !window.confirm('Remove this content?')) return
    setError('')
    try {
      await api.patch(`${URL}/${report.id}`, { action })
    } catch (failure) {
      setError(failure.message)
    }
    await load().catch(() => {})
  }

  if (loading) return <p role="status">Loading…</p>
  if (!allowed) return <p className="card">You don&apos;t have access to this page.</p>

  return (
    <div className="stack">
      <h1>Reported content</h1>
      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}
      {queue === null && <p role="status">Loading…</p>}
      {queue?.items.length === 0 && <p className="card">Nothing needs attention.</p>}
      {queue?.items.map((report) => (
        <article key={report.id} className="card stack">
          <div className="row">
            <span className="badge">{report.reason}</span>
            <span className="muted">
              {report.target_type} · reported by {report.reporter.full_name} ·{' '}
              {new Date(report.created_at).toLocaleString()}
            </span>
          </div>
          <p className="body">{report.target_preview}</p>
          {report.details && <p className="muted">“{report.details}”</p>}
          <div className="row">
            {report.target_type !== 'user' && (
              <button type="button" className="danger" onClick={() => decide(report, 'remove')}>
                Remove content
              </button>
            )}
            <button type="button" className="secondary" onClick={() => decide(report, 'dismiss')}>
              Dismiss
            </button>
          </div>
        </article>
      ))}
    </div>
  )
}
