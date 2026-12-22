import { useEffect, useState } from 'react'

import { api } from '../../api/client.js'
import './info.css'

const WAYS = [
  ['🩸', 'Give blood', 'Your donation is confirmed by the requester.'],
  ['🤝', 'Volunteer', 'Help at a community event.'],
  ['📣', 'Join a campaign', 'Take part in a health drive.'],
  ['🚩', 'Report problems', 'Report harmful posts to keep the community safe.'],
]

export default function ImpactPage() {
  const [stats, setStats] = useState(null)
  useEffect(() => {
    api.get('/api/v1/stats').then((response) => setStats(response.data)).catch(() => setStats(false))
  }, [])
  return (
    <div className="info">
      <h1>Our impact</h1>
      <p className="lead">Every kind act earns points on your profile. Here is the community so far.</p>
      <div className="stats-row">
        {[
          ['members', 'Members'],
          ['donors', 'Donors'],
          ['posts', 'Posts'],
        ].map(([key, label]) => (
          <div key={key} className="card stat">
            <strong>{stats ? stats[key] : '–'}</strong>
            <span className="muted">{label}</span>
          </div>
        ))}
      </div>
      {stats === false && <p className="muted">Live numbers are not available right now.</p>}
      <h2>How you earn points</h2>
      <div className="grid-2">
        {WAYS.map(([emoji, title, text]) => (
          <article key={title} className="card tile">
            <span className="emoji" aria-hidden="true">{emoji}</span>
            <h3>{title}</h3>
            <p>{text}</p>
          </article>
        ))}
      </div>
    </div>
  )
}
